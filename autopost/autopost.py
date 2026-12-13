#!/usr/bin/env python3
"""Hidden Stone autopost: publish queued videos through each platform's official API.

Supports any number of accounts and brands (see accounts.json). Secrets never live in
the repo: they come from one JSON value in the AUTOPOST_SECRETS environment variable
(a GitHub Actions secret). See docs/AUTOPOST_SETUP.md.

Queue:   autopost/queue/<post-id>.json   what to post, where, and when
Status:  autopost/status/<post-id>.json  what happened per account (written by this script)

A target that is already "posted" is never posted again, so the script is safe to rerun.

Usage:
  python autopost/autopost.py            post everything that is due
  python autopost/autopost.py --dry-run  show what would be posted, call nothing
  python autopost/autopost.py --check    check every account's token and print expiry
"""
import argparse
import datetime as dt
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "queue"
STATUS = ROOT / "status"
GRAPH = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v27.0")
THREADS = "https://graph.threads.net/v1.0"
TIMEOUT = 60
WAIT_LIMIT = 15 * 60  # seconds to wait for a platform to finish processing a video


class PostError(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc)


def log(*a):
    print(*a, flush=True)


def load_json(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save_json(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def secrets():
    raw = os.environ.get("AUTOPOST_SECRETS", "").strip()
    try:
        sec = json.loads(raw) if raw else {}
    except json.JSONDecodeError as e:
        sys.exit(f"AUTOPOST_SECRETS is not valid JSON: {e}")
    sec.setdefault("tokens", {})
    # AUTOPOST_YOUTUBE: the youtube_setup.py file as is (for po-yt), or {"<account id>": {...}, ...}
    yt = os.environ.get("AUTOPOST_YOUTUBE", "").strip()
    if yt:
        try:
            y = json.loads(yt)
        except json.JSONDecodeError as e:
            sys.exit(f"AUTOPOST_YOUTUBE is not valid JSON: {e}")
        if "refresh_token" in y:
            y = {"po-yt": y}
        sec["tokens"].update(y)
    return sec


def check(r):
    """Raise a readable error for a failed API call; never print tokens."""
    if r.ok:
        return r.json() if r.content else {}
    try:
        err = r.json().get("error", r.json())
    except ValueError:
        err = r.text[:300]
    if isinstance(err, dict):
        err = err.get("message") or err.get("error_user_msg") or json.dumps(err)[:300]
    raise PostError(f"HTTP {r.status_code}: {err}")


def wait_until(fn, what, every=10):
    start = time.time()
    while time.time() - start < WAIT_LIMIT:
        state = fn()
        if state is True:
            return
        if isinstance(state, str):
            raise PostError(f"{what} failed: {state}")
        time.sleep(every)
    raise PostError(f"{what} did not finish in {WAIT_LIMIT // 60} minutes")


# ---------------------------------------------------------------- Instagram (Reels)
def post_instagram(acc, tok, post, t):
    ig = acc["ig_user_id"]
    r = check(requests.post(f"{GRAPH}/{ig}/media", timeout=TIMEOUT, data={
        "media_type": "REELS", "video_url": post["video_url"], "caption": t.get("caption", ""),
        "share_to_feed": "true", "access_token": tok,
        **({"cover_url": post["cover_url"]} if post.get("cover_url") else {})}))
    cid = r["id"]

    def ready():
        s = check(requests.get(f"{GRAPH}/{cid}", timeout=TIMEOUT, params={"fields": "status_code,status", "access_token": tok}))
        if s.get("status_code") == "FINISHED":
            return True
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            return s.get("status") or s["status_code"]
    wait_until(ready, "Instagram video processing")
    mid = check(requests.post(f"{GRAPH}/{ig}/media_publish", timeout=TIMEOUT, data={"creation_id": cid, "access_token": tok}))["id"]
    link = check(requests.get(f"{GRAPH}/{mid}", timeout=TIMEOUT, params={"fields": "permalink", "access_token": tok})).get("permalink")
    return mid, link


# ---------------------------------------------------------------- Facebook Page (Reels)
def post_facebook(acc, tok, post, t):
    page = acc["page_id"]
    start = check(requests.post(f"{GRAPH}/{page}/video_reels", timeout=TIMEOUT, data={"upload_phase": "start", "access_token": tok}))
    vid = start["video_id"]
    up = requests.post(start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH.rsplit('/', 1)[1]}/{vid}",
                       timeout=TIMEOUT, headers={"Authorization": f"OAuth {tok}", "file_url": post["video_url"]})
    check(up)
    check(requests.post(f"{GRAPH}/{page}/video_reels", timeout=TIMEOUT, data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": t.get("description", t.get("caption", "")), "access_token": tok}))

    def ready():
        s = check(requests.get(f"{GRAPH}/{vid}", timeout=TIMEOUT, params={"fields": "status", "access_token": tok})).get("status", {})
        if s.get("video_status") in ("ready", "published") or (s.get("publishing_phase") or {}).get("status") == "complete":
            return True
        if s.get("video_status") == "error":
            return json.dumps(s)[:200]
    wait_until(ready, "Facebook Reel processing", every=15)
    return vid, f"https://www.facebook.com/reel/{vid}"


# ---------------------------------------------------------------- Threads (video)
def post_threads(acc, tok, post, t):
    uid = acc["threads_user_id"]
    cid = check(requests.post(f"{THREADS}/{uid}/threads", timeout=TIMEOUT, data={
        "media_type": "VIDEO", "video_url": post["video_url"], "text": t.get("text", "")[:500], "access_token": tok}))["id"]

    def ready():
        s = check(requests.get(f"{THREADS}/{cid}", timeout=TIMEOUT, params={"fields": "status,error_message", "access_token": tok}))
        if s.get("status") == "FINISHED":
            return True
        if s.get("status") in ("ERROR", "EXPIRED"):
            return s.get("error_message") or s["status"]
    wait_until(ready, "Threads video processing")
    mid = check(requests.post(f"{THREADS}/{uid}/threads_publish", timeout=TIMEOUT, data={"creation_id": cid, "access_token": tok}))["id"]
    link = check(requests.get(f"{THREADS}/{mid}", timeout=TIMEOUT, params={"fields": "permalink", "access_token": tok})).get("permalink")
    return mid, link


# ---------------------------------------------------------------- YouTube (Shorts)
def yt_access_token(cred):
    r = check(requests.post("https://oauth2.googleapis.com/token", timeout=TIMEOUT, data={
        "client_id": cred["client_id"], "client_secret": cred["client_secret"],
        "refresh_token": cred["refresh_token"], "grant_type": "refresh_token"}))
    return r["access_token"]


def post_youtube(acc, cred, post, t):
    tok = yt_access_token(cred)
    meta = {
        "snippet": {"title": t["title"][:100], "description": t.get("description", "")[:5000],
                    "tags": t.get("tags", [])[:30], "categoryId": str(t.get("category_id", "27"))},
        "status": {"privacyStatus": t.get("privacy", "public"), "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": bool(t.get("ai_generated", True))},
    }
    with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
        with requests.get(post["video_url"], stream=True, timeout=TIMEOUT) as v:
            check(v) if not v.ok else None
            for chunk in v.iter_content(1 << 20):
                f.write(chunk)
        f.flush()
        size = os.path.getsize(f.name)
        init = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                             timeout=TIMEOUT, json=meta, headers={"Authorization": f"Bearer {tok}",
                             "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
        check(init)
        f.seek(0)
        res = check(requests.put(init.headers["Location"], data=f, timeout=600,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}))
    return res["id"], f"https://youtube.com/shorts/{res['id']}"


POSTERS = {"instagram": post_instagram, "facebook": post_facebook, "threads": post_threads, "youtube": post_youtube}


# ---------------------------------------------------------------- token checks
def check_tokens(accounts, sec):
    toks = sec.get("tokens", {})
    for acc in accounts:
        aid, p = acc["id"], acc["platform"]
        tok = toks.get(aid)
        if not tok:
            log(f"{aid:<14} {p:<10} no token in AUTOPOST_SECRETS")
            continue
        try:
            if p == "youtube":
                yt_access_token(tok)
                log(f"{aid:<14} {p:<10} ok (refresh token works)")
            elif p == "threads":
                me = check(requests.get(f"{THREADS}/me", timeout=TIMEOUT, params={"fields": "id,username", "access_token": tok}))
                log(f"{aid:<14} {p:<10} ok as @{me.get('username')} (long-lived tokens last 60 days: refresh monthly)")
            elif p == "facebook":
                me = check(requests.get(f"{GRAPH}/{acc['page_id']}", timeout=TIMEOUT, params={"fields": "id,name", "access_token": tok}))
                log(f"{aid:<14} {p:<10} ok as {me.get('name')} (Page key)")
            elif p == "instagram":
                me = check(requests.get(f"{GRAPH}/{acc['ig_user_id']}", timeout=TIMEOUT, params={"fields": "id,username", "access_token": tok}))
                log(f"{aid:<14} {p:<10} ok as @{me.get('username')}")
        except (PostError, requests.RequestException) as e:
            log(f"{aid:<14} {p:<10} FAILED: {e}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only", help="post only this queue id")
    ap.add_argument("--refresh-threads", metavar="OUT", help="refresh Threads tokens and write the new secrets JSON to OUT")
    args = ap.parse_args()

    accounts = load_json(ROOT / "accounts.json", {"accounts": []})["accounts"]
    by_id = {a["id"]: a for a in accounts}
    sec = secrets()
    if args.check:
        check_tokens(accounts, sec)
        return
    if args.refresh_threads:
        n = 0
        for acc in accounts:
            tok = sec.get("tokens", {}).get(acc["id"])
            if acc["platform"] != "threads" or not tok:
                continue
            try:
                r = check(requests.get(f"https://graph.threads.net/refresh_access_token", timeout=TIMEOUT,
                                       params={"grant_type": "th_refresh_token", "access_token": tok}))
                sec["tokens"][acc["id"]] = r["access_token"]
                n += 1
                log(f"refreshed {acc['id']} (valid {int(r.get('expires_in', 0)) // 86400} days)")
            except (PostError, requests.RequestException) as e:
                log(f"could not refresh {acc['id']}: {e}")
        Path(args.refresh_threads).write_text(json.dumps(sec), encoding="utf-8")
        log(f"{n} Threads token(s) refreshed")
        return
    toks = sec.get("tokens", {})
    changed = 0
    for qf in sorted(QUEUE.glob("*.json")):
        post = load_json(qf)
        pid = post.get("id") or qf.stem
        if args.only and pid != args.only:
            continue
        due = dt.datetime.fromisoformat(post["due"]) if post.get("due") else None
        if post.get("hold") or (due and due > now()):
            continue
        st = load_json(STATUS / f"{pid}.json", {"id": pid, "targets": {}})
        for aid, t in post.get("targets", {}).items():
            done = st["targets"].get(aid, {})
            if done.get("status") == "posted":
                continue
            acc = by_id.get(aid)
            if not acc or not acc.get("enabled", True):
                continue
            if done.get("tries", 0) >= 3:
                continue  # stop retrying after 3 failures; fix and reset in status to try again
            p = acc["platform"]
            if args.dry_run:
                log(f"[dry run] {pid} -> {aid} ({p}) {post['video_url']}")
                continue
            tok = toks.get(aid)
            rec = {"status": "failed", "at": now().isoformat(timespec="seconds"), "tries": done.get("tries", 0) + 1}
            try:
                if not tok:
                    raise PostError("no token for this account in AUTOPOST_SECRETS")
                mid, link = POSTERS[p](acc, tok, post, t)
                rec.update(status="posted", media_id=mid, url=link, tries=rec["tries"])
                log(f"posted {pid} -> {aid}: {link}")
            except (PostError, requests.RequestException, KeyError) as e:
                rec["error"] = str(e)[:400]
                log(f"FAILED {pid} -> {aid}: {rec['error']}")
            st["targets"][aid] = rec
            save_json(STATUS / f"{pid}.json", st)
            changed += 1
    log(f"done, {changed} target(s) updated")


if __name__ == "__main__":
    main()
