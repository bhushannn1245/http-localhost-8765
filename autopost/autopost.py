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
    data = {"media_type": "REELS", "video_url": post["video_url"], "caption": t.get("caption", ""),
            "share_to_feed": "true", "access_token": tok,
            **({"cover_url": post["cover_url"]} if post.get("cover_url") else {})}
    try:
        r = check(requests.post(f"{GRAPH}/{ig}/media", timeout=TIMEOUT, data={
            **data, **({"is_ai_generated": "true"} if t.get("ai_generated", True) else {})}))
    except PostError as e:
        if "is_ai_generated" not in str(e):
            raise
        log("Instagram did not take the AI label; posting without it")  # nothing is published yet here
        r = check(requests.post(f"{GRAPH}/{ig}/media", timeout=TIMEOUT, data=data))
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
def _fb_reel(page, tok, post, t):
    start = check(requests.post(f"{GRAPH}/{page}/video_reels", timeout=TIMEOUT, data={"upload_phase": "start", "access_token": tok}))
    vid = start["video_id"]
    up = requests.post(start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH.rsplit('/', 1)[1]}/{vid}",
                       timeout=TIMEOUT, headers={"Authorization": f"OAuth {tok}", "file_url": post["video_url"]})
    check(up)
    check(requests.post(f"{GRAPH}/{page}/video_reels", timeout=TIMEOUT, data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": t.get("description", t.get("caption", "")), "access_token": tok}))
    return vid


def post_facebook(acc, tok, post, t):
    page = acc["page_id"]
    if float(post.get("seconds") or 0) > 90:
        # The Reels API takes 3 to 90 seconds only; longer videos go through the Page videos API.
        when = {"published": "true"}
        if t.get("publish_at"):  # Facebook itself makes it public at this time
            at = dt.datetime.fromisoformat(t["publish_at"])
            if at > now() + dt.timedelta(minutes=15):
                when = {"published": "false", "scheduled_publish_time": str(int(at.timestamp()))}
        vid = check(requests.post(f"{GRAPH.replace('graph.facebook', 'graph-video.facebook')}/{page}/videos", timeout=300, data={
            "file_url": post["video_url"], "description": t.get("description", t.get("caption", "")),
            "access_token": tok, **when}))["id"]
    else:
        vid = _fb_reel(page, tok, post, t)

    def ready():
        # the reel is already sent here; right after sending, Facebook may answer "does not exist" for a while
        r = requests.get(f"{GRAPH}/{vid}", timeout=TIMEOUT, params={"fields": "status", "access_token": tok})
        if r.status_code >= 400:
            return None
        s = r.json().get("status", {})
        if s.get("video_status") in ("ready", "published") or (s.get("publishing_phase") or {}).get("status") == "complete":
            return True
        if s.get("video_status") == "error":
            return json.dumps(s)[:200]
    wait_until(ready, "Facebook Reel processing", every=15)
    return vid, f"https://www.facebook.com/reel/{vid}"


# ---------------------------------------------------------------- Threads (video)
def post_threads(acc, tok, post, t):
    # the id that belongs to this key (an old id in accounts.json made posts fail on 14 Dec 2026)
    uid = check(requests.get(f"{THREADS}/me", timeout=TIMEOUT, params={"fields": "id", "access_token": tok}))["id"]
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
    if t.get("publish_at"):  # YouTube itself makes it public at this time
        at = dt.datetime.fromisoformat(t["publish_at"]).astimezone(dt.timezone.utc)
        if at > now() + dt.timedelta(minutes=5):
            meta["status"].update(privacyStatus="private", publishAt=at.strftime("%Y-%m-%dT%H:%M:%SZ"))
    if t.get("existing_id"):  # already uploaded: only change its text and privacy
        res = check(requests.put("https://www.googleapis.com/youtube/v3/videos", timeout=TIMEOUT,
                                 params={"part": "snippet,status"}, headers={"Authorization": f"Bearer {tok}"},
                                 json={"id": t["existing_id"], "snippet": meta["snippet"],
                                       "status": {**meta["status"], "embeddable": True, "license": "youtube",
                                                  "publicStatsViewable": True}}))
        yt_report(tok, res["id"])
        return res["id"], f"https://youtube.com/shorts/{res['id']}"
    with tempfile.NamedTemporaryFile(suffix=".mp4") as f:
        for n in range(6):  # the file host can be busy for a moment; nothing is uploaded yet, so trying again is safe
            f.seek(0)
            f.truncate()
            try:
                with requests.get(post["video_url"], stream=True, timeout=TIMEOUT) as v:
                    check(v) if not v.ok else None
                    for chunk in v.iter_content(1 << 20):
                        f.write(chunk)
                break
            except (PostError, requests.RequestException):
                if n == 5:
                    raise
                time.sleep(10 * (n + 1))
        f.flush()
        size = os.path.getsize(f.name)
        init = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                             timeout=TIMEOUT, json=meta, headers={"Authorization": f"Bearer {tok}",
                             "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
        check(init)
        f.seek(0)
        res = check(requests.put(init.headers["Location"], data=f, timeout=600,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}))
    yt_report(tok, res["id"])
    return res["id"], f"https://youtube.com/shorts/{res['id']}"


def yt_report(tok, vid):
    """Log what YouTube really did with the video (public, private, scheduled)."""
    try:
        time.sleep(20)
        r = check(requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=TIMEOUT,
                               params={"part": "status", "id": vid}, headers={"Authorization": f"Bearer {tok}"}))
        log("YouTube says:", json.dumps((r.get("items") or [{}])[0].get("status")))
    except (PostError, requests.RequestException) as e:
        log(f"could not read the video back: {e}")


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


def set_cover(acc, cred, post, media_id):
    """Put the 9:16 cover on a posted video. Instagram gets its cover while posting; Threads has no cover setting."""
    img = requests.get(post["cover_url"], timeout=TIMEOUT)
    if not img.ok:
        raise PostError(f"cover picture: HTTP {img.status_code}")
    if acc["platform"] == "youtube":
        check(requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", timeout=120, params={"videoId": media_id},
                            headers={"Authorization": f"Bearer {yt_access_token(cred)}", "Content-Type": "image/jpeg"}, data=img.content))
    elif acc["platform"] == "facebook":
        check(requests.post(f"{GRAPH}/{media_id}/thumbnails", timeout=120, data={"is_preferred": "true", "access_token": cred},
                            files={"source": ("cover.jpg", img.content, "image/jpeg")}))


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
    """Followers, views and per-video numbers from the official API. Anything the key's
    permissions do not allow is listed under "missing" instead of failing the whole account.
    "videos" holds every recent video with its full title/caption so the dashboard can check
    SEO and spot low views; "top" is kept for older dashboards."""
    p = acc["platform"]
    m = {"platform": p, "fetched_at": now().isoformat(timespec="seconds"), "missing": []}
    day = dt.timedelta(days=1)
    until = now().date()
    since = until - 30 * day

    def need(what, perm):
        if not any(perm in x for x in m["missing"]):
            m["missing"].append(f"{what} (needs the {perm} permission)")

    def ival(x):
        try:
            return int(x)
        except (TypeError, ValueError):
            return None

    def pages(url, params, headers=None, most=500):
        """Every row of a list, page after page."""
        rows, params = [], dict(params)
        while len(rows) < most:
            r = check(requests.get(url, timeout=TIMEOUT, params=params, headers=headers))
            rows += r.get("items") or r.get("data") or []
            nxt = r.get("nextPageToken") or (((r.get("paging") or {}).get("cursors") or {}).get("after") if (r.get("paging") or {}).get("next") else None)
            if not nxt:
                break
            params["pageToken" if "nextPageToken" in r else "after"] = nxt
        return rows

    vids = []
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
        items = pages(f"{YT}/playlistItems", {"part": "contentDetails", "playlistId": up, "maxResults": 50}, H)
        ids = [i["contentDetails"]["videoId"] for i in items]
        for k in range(0, len(ids), 50):
            for v in check(requests.get(f"{YT}/videos", timeout=TIMEOUT, headers=H,
                                        params={"part": "snippet,statistics,status,contentDetails", "id": ",".join(ids[k:k + 50])})).get("items", []):
                sn, s2 = v["snippet"], v["statistics"]
                vids.append({"id": v["id"], "title": sn.get("title", ""), "text": sn.get("description", ""), "tags": sn.get("tags", []),
                             "views": ival(s2.get("viewCount")), "likes": ival(s2.get("likeCount")), "comments": ival(s2.get("commentCount")),
                             "privacy": (v.get("status") or {}).get("privacyStatus"),
                             "length": (v.get("contentDetails") or {}).get("duration"),
                             "url": f"https://youtube.com/shorts/{v['id']}", "date": sn["publishedAt"][:10], "at": sn["publishedAt"]})
        # watch time comes from a second Google service, which needs its own permission on the key
        AN, start = "https://youtubeanalytics.googleapis.com/v2/reports", (until - 364 * day).isoformat()
        try:
            rep = check(requests.get(AN, timeout=TIMEOUT, headers=H, params={
                "ids": "channel==MINE", "startDate": start, "endDate": until.isoformat(), "dimensions": "day", "sort": "day",
                "metrics": "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,comments"}))
            m["daily"] = [{"date": r[0], "views": int(r[1]), "minutes": int(r[2]), "avg": int(r[3]), "followers": int(r[4]) - int(r[5]),
                           "interactions": int(r[6]) + int(r[7])} for r in rep.get("rows") or [] if any(r[1:])]
            m["watch"] = {"minutes": sum(d["minutes"] for d in m["daily"]), "since": start}
            by = {d["date"]: d for d in m["daily"]}
            for r in check(requests.get(AN, timeout=TIMEOUT, headers=H, params={
                    "ids": "channel==MINE", "startDate": start, "endDate": until.isoformat(), "dimensions": "day,creatorContentType",
                    "sort": "day", "metrics": "estimatedMinutesWatched"})).get("rows") or []:
                if r[0] in by:
                    d = by[r[0]]
                    d.setdefault("long", 0)
                    d.setdefault("shorts", 0)
                    k = {"shorts": "shorts", "videoOnDemand": "long"}.get(r[1])
                    if k:
                        d[k] += int(r[2])
            for r in check(requests.get(AN, timeout=TIMEOUT, headers=H, params={
                    "ids": "channel==MINE", "startDate": start, "endDate": until.isoformat(), "dimensions": "creatorContentType",
                    "metrics": "estimatedMinutesWatched,averageViewDuration"})).get("rows") or []:
                m["watch"][{"shorts": "shorts", "videoOnDemand": "long"}.get(r[0], r[0])] = int(r[1])
        except PostError as e:
            m.setdefault("notes", []).append(f"watch time: {str(e)[:200]}")
            if "watch" not in m:
                need("watch hours", "yt-analytics.readonly")
    elif p == "instagram":
        fill_ids(acc, tok)
        ig = acc["ig_user_id"]
        me = check(requests.get(f"{GRAPH}/{ig}", timeout=TIMEOUT, params={"fields": "username,followers_count,media_count", "access_token": tok}))
        m.update(name="@" + str(me.get("username")), followers=int(me.get("followers_count", 0)), posts=int(me.get("media_count", 0)))
        media = pages(f"{GRAPH}/{ig}/media", {
            "fields": "id,caption,permalink,timestamp,like_count,comments_count,media_product_type", "limit": 50, "access_token": tok})
        ok = True
        for x in media:
            cap = x.get("caption") or ""
            row = {"id": x["id"], "title": cap.split("\n")[0][:100], "text": cap, "views": None, "likes": x.get("like_count"),
                   "comments": x.get("comments_count"), "url": x.get("permalink"), "date": (x.get("timestamp") or "")[:10], "at": x.get("timestamp")}
            if ok:
                try:
                    ins = check(requests.get(f"{GRAPH}/{x['id']}/insights", timeout=TIMEOUT, params={
                        "metric": "views,reach,shares,saved", "access_token": tok}))
                    for d in ins.get("data", []):
                        row[{"saved": "saves"}.get(d["name"], d["name"])] = ival(((d.get("values") or [{}])[0]).get("value"))
                except PostError:
                    ok = False
                    need("views", "instagram_manage_insights")
            vids.append(row)
        if ok and vids:
            m["views_total"] = sum(v["views"] or 0 for v in vids)
        try:  # views of the whole account, day by day
            daily = []
            for k in range(29, -1, -1):
                a = dt.datetime.combine(until - k * day, dt.time(), dt.timezone.utc)
                ins = check(requests.get(f"{GRAPH}/{ig}/insights", timeout=TIMEOUT, params={
                    "metric": "views,reach,total_interactions", "metric_type": "total_value", "period": "day",
                    "since": int(a.timestamp()), "until": int((a + day).timestamp()) - 1, "access_token": tok}))
                got = {x["name"]: ival((x.get("total_value") or {}).get("value")) or 0 for x in ins.get("data", [])}
                daily.append({"date": a.date().isoformat(), "views": got.get("views", 0), "reach": got.get("reach", 0),
                              "interactions": got.get("total_interactions", 0)})
            m["daily"] = daily
        except PostError as e:
            m.setdefault("notes", []).append(f"daily views: {str(e)[:160]}")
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
            except PostError as e:
                m.setdefault("notes", []).append(f"{metric}: {str(e)[:160]}")
                continue
        if not got:
            need("views", "read_insights")
        seen, ok = set(), True
        for edge in ("video_reels", "videos"):
            try:
                rows = pages(f"{GRAPH}/{pg}/{edge}", {
                    "fields": "id,title,description,permalink_url,created_time", "limit": 50, "access_token": tok})
            except PostError as e:
                m.setdefault("notes", []).append(f"{edge}: {str(e)[:160]}")
                continue
            for x in rows:
                if x["id"] in seen:
                    continue
                seen.add(x["id"])
                d = x.get("description") or ""
                row = {"id": x["id"], "title": x.get("title") or d.split("\n")[0][:100], "text": d, "views": None,
                       "url": ("https://www.facebook.com" + x["permalink_url"]) if str(x.get("permalink_url", "")).startswith("/") else x.get("permalink_url"),
                       "date": (x.get("created_time") or "")[:10], "at": x.get("created_time")}
                if ok:
                    for metrics in ("fb_reels_total_plays,post_video_likes_by_reaction_type", "blue_reels_play_count", "total_video_views,total_video_reactions_by_type_total"):
                        try:
                            ins = check(requests.get(f"{GRAPH}/{x['id']}/video_insights", timeout=TIMEOUT, params={"metric": metrics, "access_token": tok}))
                        except PostError as e:
                            m.setdefault("notes", []).append(f"video_insights {metrics}: {str(e)[:120]}")
                            continue
                        for dd in ins.get("data", []):
                            val = ((dd.get("values") or [{}])[0]).get("value")
                            if dd["name"] in ("fb_reels_total_plays", "blue_reels_play_count", "total_video_views") and val is not None and row["views"] is None:
                                row["views"] = ival(val)
                            elif isinstance(val, dict):
                                row["likes"] = sum(ival(v) or 0 for v in val.values())
                        if row["views"] is not None:
                            break
                vids.append(row)
        m["posts"] = len(vids)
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
        posts = pages(f"{THREADS}/me/threads", {
            "fields": "id,text,permalink,timestamp,media_type", "limit": 50, "access_token": tok})
        m["posts"] = len(posts)
        ok = True
        for x in posts:
            t = x.get("text") or ""
            row = {"id": x["id"], "title": t.split("\n")[0][:100], "text": t, "views": None, "url": x.get("permalink"),
                   "date": (x.get("timestamp") or "")[:10], "at": x.get("timestamp"), "video": x.get("media_type") == "VIDEO"}
            if ok:
                try:
                    ins = check(requests.get(f"{THREADS}/{x['id']}/insights", timeout=TIMEOUT, params={
                        "metric": "views,likes,replies,reposts,shares", "access_token": tok}))
                    for d in ins.get("data", []):
                        v = ((d.get("values") or [{}])[0]).get("value") if d.get("values") else (d.get("total_value") or {}).get("value")
                        row[{"replies": "comments"}.get(d["name"], d["name"])] = ival(v)
                except PostError:
                    ok = False
                    need("post views", "threads_manage_insights")
            vids.append(row)

    # keep a small views history per video, so the dashboard can show how each one is growing
    old = load_json(METRICS / f"{acc['id']}.json", {}) or {}
    hist = old.get("video_hist") or {}
    stamp = now().isoformat(timespec="minutes")
    for v in vids:
        if v.get("views") is None:
            continue
        h = [x for x in hist.get(v["id"], []) if x[0][:13] != stamp[:13]]
        h.append([stamp, v["views"]])
        hist[v["id"]] = h[-30:]
    keep = {v["id"] for v in vids}
    m["video_hist"] = {k: h for k, h in hist.items() if k in keep}
    vids.sort(key=lambda v: v.get("at") or "", reverse=True)
    m["videos"] = vids
    m["top"] = sorted(({k: v[k] for k in ("id", "title", "views", "likes", "url", "date") if k in v} for v in vids),
                      key=lambda x: -(x.get("views") or 0))[:20]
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
    ap.add_argument("--covers", action="store_true", help="put the cover picture on posted YouTube and Facebook videos")
    ap.add_argument("--timed", action="store_true", help="timed.py already checked the time (a YouTube upload can be earlier than the post)")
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
    if args.covers:
        toks = sec.get("tokens", {})
        for qf in sorted(QUEUE.glob("*.json")):
            post = load_json(qf)
            sf = STATUS / f"{post.get('id')}.json"
            st = load_json(sf)
            if not st or not post.get("cover_url"):
                continue
            for aid, rec in st["targets"].items():
                acc = by_id.get(aid)
                if not acc or acc["platform"] not in ("youtube", "facebook") or rec.get("status") != "posted" or rec.get("cover") == "ok" or rec.get("cover_tries", 0) >= 3:
                    continue
                try:
                    set_cover(acc, toks[aid], post, rec["media_id"])
                    rec["cover"] = "ok"
                    rec.pop("cover_error", None)
                except (PostError, requests.RequestException, KeyError) as e:
                    rec.update(cover_tries=rec.get("cover_tries", 0) + 1, cover_error=str(e)[:200])
                log(f"cover {post['id']} -> {aid}: {rec.get('cover') or rec['cover_error']}")
                save_json(sf, st)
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
        if post.get("hold") or (due and due > now() and not args.timed):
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
            if t.get("due") and dt.datetime.fromisoformat(t["due"]) > now() and not args.timed:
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
