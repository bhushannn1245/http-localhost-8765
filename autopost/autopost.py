#!/usr/bin/env python3
"""Hidden Stone autopost: publish queued videos through each platform's official API.

Supports any number of accounts and brands (see accounts.json). Secrets never live in
the repo. Each account's key is its own GitHub secret named AP_<ACCOUNT ID> (for example
AP_PO_TH for po-th), passed in one account at a time as ACCOUNT_KEY; the older single AUTOPOST_SECRETS /
AUTOPOST_YOUTUBE secrets still work. Page, Instagram and Threads ids are looked up from
the key when accounts.json leaves them out. See docs/AUTOPOST_SETUP.md.

Queue:   autopost/queue/<post-id>.json   what to post, where, and when
Status:  autopost/status/<post-id>.json  what happened per account (written by this script)

A target that is already "posted" is never posted again, so the script is safe to rerun.

Usage:
  python autopost/autopost.py            post everything that is due ("due" per video; a target's own
                                         "due" lets each platform post at its own peak time)
  python autopost/autopost.py --dry-run  show what would be posted, call nothing
  python autopost/autopost.py --check    check every account's token and print expiry
"""
import argparse
import datetime as dt
import json
import os
import re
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


def secret_name(aid):
    """GitHub secret that holds one account's key: po-th -> AP_PO_TH."""
    return "AP_" + re.sub(r"[^A-Z0-9]", "_", aid.upper())


def secrets(accounts=()):
    raw = os.environ.get("AUTOPOST_SECRETS", "").strip()
    try:
        sec = json.loads(raw) if raw else {}
    except json.JSONDecodeError as e:
        sys.exit(f"AUTOPOST_SECRETS is not valid JSON: {e}")
    sec.setdefault("tokens", {})
    legacy = json.loads(json.dumps(sec))  # the old single secret as it was, for the Threads refresh
    src = {k: "legacy" for k in sec["tokens"]}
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
        src.update({k: "youtube" for k in y})
    # One secret per account (AP_<ID>). The workflow runs one job per account and passes
    # that account's secret alone as ACCOUNT_KEY (with ACCOUNT_ID).
    every = {}
    if os.environ.get("ACCOUNT_ID") and os.environ.get("ACCOUNT_KEY"):
        every[secret_name(os.environ["ACCOUNT_ID"])] = os.environ["ACCOUNT_KEY"]
    for acc in accounts:
        v = (every.get(secret_name(acc["id"])) or "").strip().strip('"')
        if not v:
            continue
        if v.startswith("{"):
            try:
                v = json.loads(v)
            except json.JSONDecodeError:
                continue
        sec["tokens"][acc["id"]] = v
        src[acc["id"]] = "own"
    sec["_legacy"], sec["_src"] = legacy, src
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


def fill_ids(acc, tok):
    """Look up the Page / Instagram / Threads id from the key when accounts.json leaves it out."""
    p = acc["platform"]
    if p == "facebook" and not acc.get("page_id"):
        acc["page_id"] = check(requests.get(f"{GRAPH}/me", timeout=TIMEOUT, params={"fields": "id", "access_token": tok}))["id"]
    elif p == "instagram" and not acc.get("ig_user_id"):
        me = check(requests.get(f"{GRAPH}/me", timeout=TIMEOUT, params={"fields": "instagram_business_account", "access_token": tok}))
        ig = (me.get("instagram_business_account") or {}).get("id")
        if not ig:
            raise PostError("this key is not a Page key with an Instagram professional account linked")
        acc["ig_user_id"] = ig
    elif p == "threads" and not acc.get("threads_user_id"):
        acc["threads_user_id"] = check(requests.get(f"{THREADS}/me", timeout=TIMEOUT, params={"fields": "id", "access_token": tok}))["id"]


POSTERS = {"instagram": post_instagram, "facebook": post_facebook, "threads": post_threads, "youtube": post_youtube}


# ---------------------------------------------------------------- token checks
def check_tokens(accounts, sec):
    """Test every account's key and save the result (no secrets) for the dashboard."""
    toks = sec.get("tokens", {})
    out = {"checked_at": now().isoformat(timespec="seconds"), "accounts": {}}
    for acc in accounts:
        aid, p = acc["id"], acc["platform"]
        rec = {"platform": p, "secret": secret_name(aid)}
        tok = toks.get(aid)
        try:
            if not tok:
                raise PostError(f"no key yet: add the GitHub secret {secret_name(aid)}")
            if p == "youtube":
                tk = yt_access_token(tok)
                ch = check(requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=TIMEOUT,
                                        params={"part": "snippet", "mine": "true"}, headers={"Authorization": f"Bearer {tk}"}))
                rec.update(ok=True, name=((ch.get("items") or [{}])[0].get("snippet") or {}).get("title"), note="refresh key, does not expire")
            else:
                fill_ids(acc, tok)
                if p == "threads":
                    me = check(requests.get(f"{THREADS}/me", timeout=TIMEOUT, params={"fields": "id,username", "access_token": tok}))
                    rec.update(ok=True, name="@" + str(me.get("username")), note="key lasts 60 days, renewed monthly")
                elif p == "facebook":
                    me = check(requests.get(f"{GRAPH}/{acc['page_id']}", timeout=TIMEOUT, params={"fields": "id,name", "access_token": tok}))
                    rec.update(ok=True, name=me.get("name"), note="Page key, does not expire")
                elif p == "instagram":
                    me = check(requests.get(f"{GRAPH}/{acc['ig_user_id']}", timeout=TIMEOUT, params={"fields": "id,username", "access_token": tok}))
                    rec.update(ok=True, name="@" + str(me.get("username")), note="Page key, does not expire")
                else:
                    raise PostError(f"platform {p} is not supported")
        except (PostError, requests.RequestException, KeyError) as e:
            rec.update(ok=False, error=str(e)[:300])
        out["accounts"][aid] = rec
        log(f"{aid:<14} {p:<10} " + (f"ok as {rec.get('name')} ({rec.get('note')})" if rec.get("ok") else f"FAILED: {rec['error']}"))
    old = load_json(STATUS / "_check.json", {}) or {}
    old.setdefault("accounts", {}).update(out["accounts"])
    old["checked_at"] = out["checked_at"]
    save_json(STATUS / "_check.json", old)



# ---------------------------------------------------------------- numbers (replaces Windsor)
METRICS = ROOT / "metrics"


def fetch_metrics(acc, tok):
    """Followers, views and top posts from the official API. Anything the key's permissions do
    not allow is listed under "missing" instead of failing the whole account."""
    p = acc["platform"]
    m = {"platform": p, "fetched_at": now().isoformat(timespec="seconds"), "missing": []}
    day = dt.timedelta(days=1)
    until = now().date()
    since = until - 30 * day

    def need(what, perm):
        m["missing"].append(f"{what} (needs the {perm} permission)")

    if p == "youtube":
        tk = yt_access_token(tok)
        H = {"Authorization": f"Bearer {tk}"}
        YT = "https://www.googleapis.com/youtube/v3"
        ch = check(requests.get(f"{YT}/channels", timeout=TIMEOUT, headers=H,
                                params={"part": "snippet,statistics,contentDetails", "mine": "true"}))["items"][0]
        st = ch.get("statistics", {})
        m.update(name=ch["snippet"]["title"], followers=int(st.get("subscriberCount", 0)),
                 views_total=int(st.get("viewCount", 0)), posts=int(st.get("videoCount", 0)))
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        items = check(requests.get(f"{YT}/playlistItems", timeout=TIMEOUT, headers=H,
                                   params={"part": "contentDetails", "playlistId": up, "maxResults": 50})).get("items", [])
        ids = [i["contentDetails"]["videoId"] for i in items]
        if ids:
            vids = check(requests.get(f"{YT}/videos", timeout=TIMEOUT, headers=H,
                                      params={"part": "snippet,statistics", "id": ",".join(ids)})).get("items", [])
            m["top"] = sorted(({"id": v["id"], "title": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0)),
                                "likes": int(v["statistics"].get("likeCount", 0)), "url": f"https://youtube.com/shorts/{v['id']}",
                                "date": v["snippet"]["publishedAt"][:10]} for v in vids), key=lambda x: -x["views"])[:20]
    elif p == "instagram":
        fill_ids(acc, tok)
        ig = acc["ig_user_id"]
        me = check(requests.get(f"{GRAPH}/{ig}", timeout=TIMEOUT, params={"fields": "username,followers_count,media_count", "access_token": tok}))
        m.update(name="@" + str(me.get("username")), followers=int(me.get("followers_count", 0)), posts=int(me.get("media_count", 0)))
        media = check(requests.get(f"{GRAPH}/{ig}/media", timeout=TIMEOUT, params={
            "fields": "id,caption,permalink,timestamp,like_count,comments_count", "limit": 30, "access_token": tok})).get("data", [])
        top, views_ok = [], True
        for x in media:
            v = None
            if views_ok:
                try:
                    ins = check(requests.get(f"{GRAPH}/{x['id']}/insights", timeout=TIMEOUT, params={"metric": "views", "access_token": tok}))
                    v = int(((ins.get("data") or [{}])[0].get("values") or [{}])[0].get("value", 0))
                except PostError:
                    views_ok = False
                    need("views", "instagram_manage_insights")
            top.append({"id": x["id"], "title": (x.get("caption") or "").split("\n")[0][:80], "views": v, "likes": x.get("like_count"),
                        "url": x.get("permalink"), "date": (x.get("timestamp") or "")[:10]})
        m["top"] = sorted(top, key=lambda t: -(t["views"] or 0))[:20]
        if views_ok:
            m["views_total"] = sum(t["views"] or 0 for t in top)
    elif p == "facebook":
        fill_ids(acc, tok)
        pg = acc["page_id"]
        me = check(requests.get(f"{GRAPH}/{pg}", timeout=TIMEOUT, params={"fields": "name,followers_count,fan_count", "access_token": tok}))
        m.update(name=me.get("name"), followers=int(me.get("followers_count") or me.get("fan_count") or 0))
        got = False
        for metric in ("page_media_view", "page_video_views"):
            try:
                ins = check(requests.get(f"{GRAPH}/{pg}/insights", timeout=TIMEOUT, params={
                    "metric": metric, "period": "day", "since": since.isoformat(), "until": until.isoformat(), "access_token": tok}))
                vals = ((ins.get("data") or [{}])[0].get("values")) or []
                if not vals:
                    continue
                m["daily"] = [{"date": v["end_time"][:10], "views": int(v.get("value") or 0)} for v in vals]
                m["views_total"] = sum(d["views"] for d in m["daily"])
                got = True
                break
            except PostError:
                continue
        if not got:
            need("views", "read_insights")
    elif p == "threads":
        fill_ids(acc, tok)
        me = check(requests.get(f"{THREADS}/me", timeout=TIMEOUT, params={"fields": "username", "access_token": tok}))
        m["name"] = "@" + str(me.get("username"))
        try:
            ins = check(requests.get(f"{THREADS}/me/threads_insights", timeout=TIMEOUT, params={
                "metric": "views,followers_count", "since": int(dt.datetime.combine(since, dt.time()).timestamp()),
                "until": int(dt.datetime.combine(until, dt.time()).timestamp()), "access_token": tok}))
            for d in ins.get("data", []):
                if d.get("name") == "followers_count":
                    m["followers"] = int((d.get("total_value") or {}).get("value", 0))
                elif d.get("name") == "views":
                    m["daily"] = [{"date": v["end_time"][:10], "views": int(v.get("value") or 0)} for v in d.get("values", [])]
                    m["views_total"] = sum(x["views"] for x in m["daily"])
        except PostError:
            need("followers and views", "threads_manage_insights")
        posts = check(requests.get(f"{THREADS}/me/threads", timeout=TIMEOUT, params={
            "fields": "text,permalink,timestamp", "limit": 25, "access_token": tok})).get("data", [])
        m["posts"] = len(posts)
        m["top"] = [{"title": (x.get("text") or "").split("\n")[0][:80], "url": x.get("permalink"), "date": (x.get("timestamp") or "")[:10]} for x in posts]
    return m


def save_metrics(accounts, sec):
    toks = sec.get("tokens", {})
    for acc in accounts:
        tok = toks.get(acc["id"])
        if not tok:
            continue
        try:
            m = fetch_metrics(acc, tok)
            log(f"{acc['id']:<14} numbers: followers {m.get('followers')} views {m.get('views_total')}" + (f"  missing: {'; '.join(m['missing'])}" if m["missing"] else ""))
        except (PostError, requests.RequestException, KeyError, IndexError) as e:
            m = {"platform": acc["platform"], "fetched_at": now().isoformat(timespec="seconds"), "error": str(e)[:300]}
            log(f"{acc['id']:<14} numbers FAILED: {m['error']}")
        save_json(METRICS / f"{acc['id']}.json", m)



# ---------------------------------------------------------------- SEO updates on live videos
SEO = ROOT / "seo"


def apply_seo(accounts, sec):
    """Apply the changes listed in autopost/seo/apply.json (written by the daily SEO check)
    and log every result to autopost/seo/log/<account>.json for the dashboard report.
    Each change has an id and is applied once. YouTube: title/description/tags. Facebook: description.
    Instagram and Threads cannot be edited after posting: those are logged as such."""
    changes = (load_json(SEO / "apply.json", {}) or {}).get("changes", [])
    toks = sec.get("tokens", {})
    by_id = {a["id"]: a for a in accounts}
    for acc_id in {c.get("account") for c in changes}:
        acc = by_id.get(acc_id)
        if not acc:
            continue
        logf = SEO / "log" / f"{acc_id}.json"
        log_ = load_json(logf, {"account": acc_id, "entries": []})
        done = {e["id"] for e in log_["entries"]}
        tok = toks.get(acc_id)
        for c in changes:
            if c.get("account") != acc_id or c.get("id") in done:
                continue
            e = {"id": c["id"], "at": now().isoformat(timespec="seconds"), "brand": acc.get("brand"), "account": acc_id,
                 "platform": acc["platform"], "video": c.get("video"), "media_id": c.get("media_id"),
                 "reason": c.get("reason"), "views": c.get("views"), "changed": []}
            try:
                if not tok and c.get("kind") != "next_posts":
                    raise PostError(f"no key: add the GitHub secret {secret_name(acc_id)}")
                p = acc["platform"]
                if c.get("kind") == "next_posts":
                    # platforms that cannot edit live posts: the better caption/hashtags go into upcoming posts
                    e.update(result="next posts", note=str(c.get("note", ""))[:300])
                    log(f"SEO {acc_id} {c.get('video')}: noted for next posts")
                    log_["entries"].append(e)
                    continue
                if p == "youtube":
                    tk = yt_access_token(tok)
                    H = {"Authorization": f"Bearer {tk}"}
                    YT = "https://www.googleapis.com/youtube/v3/videos"
                    v = check(requests.get(YT, timeout=TIMEOUT, headers=H, params={"part": "snippet", "id": c["media_id"]})).get("items", [])
                    if not v:
                        raise PostError("video not found on this channel")
                    sn = v[0]["snippet"]
                    new = {"title": sn["title"], "description": sn.get("description", ""), "tags": sn.get("tags", []),
                           "categoryId": sn.get("categoryId", "27")}
                    for k in ("title", "description", "tags"):
                        if c.get(k):
                            if k == "title":
                                e["old_title"] = sn["title"]
                            new[k] = c[k][:100] if k == "title" else c[k]
                            e["changed"].append(k)
                    if "defaultLanguage" in sn:
                        new["defaultLanguage"] = sn["defaultLanguage"]
                    check(requests.put(f"{YT}?part=snippet", timeout=TIMEOUT, headers=H, json={"id": c["media_id"], "snippet": new}))
                    e["new_title"] = new["title"]
                elif p == "facebook":
                    if not c.get("description"):
                        raise PostError("nothing to change: Facebook only allows the description")
                    check(requests.post(f"{GRAPH}/{c['media_id']}", timeout=TIMEOUT, data={"description": c["description"], "access_token": tok}))
                    e["changed"].append("description")
                else:
                    raise PostError(f"{p} does not allow editing after posting: improved captions go into the next posts")
                e["result"] = "updated"
                log(f"SEO {acc_id} {c.get('video')}: updated {', '.join(e['changed'])}")
            except (PostError, requests.RequestException, KeyError) as ex:
                msg = str(ex)[:300]
                if "insufficient" in msg.lower() or "scope" in msg.lower() or "403" in msg:
                    msg += " (the YouTube key needs the youtube.force-ssl permission: run add_account.py for this account again)" if acc["platform"] == "youtube" else ""
                e.update(result="skipped" if "does not allow" in msg else "failed", error=msg)
                log(f"SEO {acc_id} {c.get('video')}: {e['result']}: {msg}")
            log_["entries"].append(e)
        log_["entries"] = log_["entries"][-500:]
        save_json(logf, log_)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only", help="post only this queue id")
    ap.add_argument("--account", help="work on this account id only")
    ap.add_argument("--seo", action="store_true", help="apply autopost/seo/apply.json and log the results")
    ap.add_argument("--metrics", action="store_true", help="save followers/views from the official APIs to autopost/metrics")
    ap.add_argument("--refresh-threads", metavar="OUT", help="refresh Threads tokens and write the new secrets JSON to OUT")
    args = ap.parse_args()

    accounts = load_json(ROOT / "accounts.json", {"accounts": []})["accounts"]
    if args.account:
        accounts = [a for a in accounts if a["id"] == args.account]
    by_id = {a["id"]: a for a in accounts}
    sec = secrets(accounts)
    if args.check:
        check_tokens(accounts, sec)
        return
    if args.metrics:
        save_metrics(accounts, sec)
        return
    if args.seo:
        apply_seo(accounts, sec)
        return
    if args.refresh_threads:
        # Writes {secret name: new value} for every secret that changed; the workflow saves them.
        n, out, legacy, src = 0, {}, sec["_legacy"], sec["_src"]
        for acc in accounts:
            tok = sec.get("tokens", {}).get(acc["id"])
            if acc["platform"] != "threads" or not tok:
                continue
            try:
                r = check(requests.get("https://graph.threads.net/refresh_access_token", timeout=TIMEOUT,
                                       params={"grant_type": "th_refresh_token", "access_token": tok}))
                if src.get(acc["id"]) == "own":
                    out[secret_name(acc["id"])] = r["access_token"]
                else:
                    legacy["tokens"][acc["id"]] = r["access_token"]
                    out["AUTOPOST_SECRETS"] = json.dumps(legacy)
                n += 1
                log(f"refreshed {acc['id']} (valid {int(r.get('expires_in', 0)) // 86400} days)")
            except (PostError, requests.RequestException) as e:
                log(f"could not refresh {acc['id']}: {e}")
        Path(args.refresh_threads).write_text(json.dumps(out), encoding="utf-8")
        log(f"{n} Threads key(s) refreshed")
        return
    toks = sec.get("tokens", {})
    changed = 0
    for qf in sorted(QUEUE.glob("*.json")):
        if qf.name.startswith("_"):
            continue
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
            if t.get("due") and dt.datetime.fromisoformat(t["due"]) > now():
                continue  # this platform has its own (later) peak time
            p = acc["platform"]
            if args.dry_run:
                log(f"[dry run] {pid} -> {aid} ({p}) {post['video_url']}")
                continue
            tok = toks.get(aid)
            rec = {"status": "failed", "at": now().isoformat(timespec="seconds"), "tries": done.get("tries", 0) + 1}
            try:
                if not tok:
                    raise PostError(f"no key for this account: add the GitHub secret {secret_name(aid)}")
                if p != "youtube":
                    fill_ids(acc, tok)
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
