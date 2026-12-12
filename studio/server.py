"""PuranOjas Studio - local server.

Run:  python server.py      then open http://localhost:8765
Uses only the Python standard library (Python 3.8+).

- Serves the website from this folder.
- POST /api/save     saves your edits to data/content.js (+ a dated backup in data/backups/).
- POST /api/refresh  pulls fresh numbers from Windsor.ai into data/snapshot.js
                     (needs your Windsor.ai API key in config.json).
The server only listens on your own computer (127.0.0.1).
"""
import datetime
import json
import os
import shutil
import sys
import urllib.parse
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
PORT = 8765

# What the dashboard reads from Windsor.ai (connector, fields, date_preset or None)
QUERIES = {
    "yt_channel": ("youtube", ["channel_title", "subscriber_count", "video_count", "view_count"], None),
    "yt_videos": ("youtube", ["video", "video_title", "published_at", "video_view_count",
                              "video_like_count", "video_comment_count", "videourl"], "last_30d"),
    "yt_daily": ("youtube", ["date", "views", "engaged_views", "estimated_minutes_watched", "likes"], "last_30d"),
    "ig_account": ("instagram", ["username", "followers_count", "media_count"], None),
    "ig_daily": ("instagram", ["date", "views", "reach", "accounts_engaged", "total_interactions"], "last_30d"),
    "ig_posts": ("instagram", ["date", "media_id", "media_caption", "media_permalink", "media_views",
                               "media_reach", "media_shares", "media_saved"], "last_30d"),
    "fb_page": ("facebook_organic", ["page_name", "page_fans", "page_follows"], None),
    "th_profile": ("threads", ["profile_username", "profile_followers_count"], None),
}


def load_js(name, var):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return None
    text = open(path, encoding="utf-8").read().strip()
    prefix = "window.%s = " % var
    if text.startswith(prefix):
        text = text[len(prefix):]
    return json.loads(text.rstrip(";"))


def write_js(name, var, obj):
    path = os.path.join(DATA, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("window.%s = %s;\n" % (var, json.dumps(obj, ensure_ascii=False, indent=1)))
    os.replace(tmp, path)


def api_key():
    cfg = os.path.join(ROOT, "config.json")
    if not os.path.exists(cfg):
        return None
    try:
        return (json.load(open(cfg, encoding="utf-8")).get("windsor_api_key") or "").strip() or None
    except Exception:
        return None


def windsor(key, connector, fields, preset):
    q = {"api_key": key, "fields": ",".join(fields)}
    if preset:
        q["date_preset"] = preset
    url = "https://connectors.windsor.ai/%s?%s" % (connector, urllib.parse.urlencode(q))
    with urllib.request.urlopen(url, timeout=90) as r:
        body = json.loads(r.read().decode("utf-8"))
    if isinstance(body, dict) and body.get("error"):
        raise RuntimeError(str(body["error"]))
    return body.get("data", body) if isinstance(body, dict) else body


def refresh():
    key = api_key()
    if not key:
        return {"ok": False, "error": "No API key. Copy config.example.json to config.json and paste your Windsor.ai API key."}
    old = load_js("snapshot.js", "SNAPSHOT") or {}
    new = dict(old)
    errors = {}
    for name, (conn, fields, preset) in QUERIES.items():
        try:
            new[name] = windsor(key, conn, fields, preset)
        except Exception as e:  # keep the old numbers for this part
            errors[name] = str(e)[:200]
    today = datetime.date.today().isoformat()

    def first(name, field):
        rows = new.get(name) or []
        try:
            return float(rows[0].get(field) or 0)
        except Exception:
            return 0

    point = {"date": today,
             "yt_subs": first("yt_channel", "subscriber_count"),
             "yt_views": first("yt_channel", "view_count"),
             "ig_followers": first("ig_account", "followers_count"),
             "fb_follows": first("fb_page", "page_follows"),
             "th_followers": first("th_profile", "profile_followers_count")}
    hist = [h for h in (old.get("history") or []) if h.get("date") != today]
    hist.append(point)
    new["history"] = hist[-400:]
    new["fetched_at"] = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    new["source"] = "Windsor.ai (refreshed on this computer)"
    write_js("snapshot.js", "SNAPSHOT", new)
    return {"ok": not errors or len(errors) < len(QUERIES), "errors": errors, "fetched_at": new["fetched_at"]}


def save(content):
    os.makedirs(os.path.join(DATA, "backups"), exist_ok=True)
    cur = os.path.join(DATA, "content.js")
    if os.path.exists(cur):
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy(cur, os.path.join(DATA, "backups", "content-%s.js" % stamp))
        backups = sorted(os.listdir(os.path.join(DATA, "backups")))
        for old in backups[:-50]:
            os.remove(os.path.join(DATA, "backups", old))
    write_js("content.js", "CONTENT", content)
    return {"ok": True}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/ping"):
            return self._json(200, {"ok": True, "has_key": bool(api_key())})
        if self.path.startswith("/config.json"):
            return self._json(403, {"error": "private"})
        return super().do_GET()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b"{}"
        try:
            if self.path == "/api/save":
                payload = json.loads(raw.decode("utf-8"))
                return self._json(200, save(payload))
            if self.path == "/api/refresh":
                return self._json(200, refresh())
        except Exception as e:
            return self._json(500, {"ok": False, "error": str(e)[:300]})
        self._json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = "http://localhost:%d" % PORT
    print("PuranOjas Studio is running at", url)
    print("Keep this window open. Press Ctrl+C to stop.")
    if "--no-browser" not in sys.argv:
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception:
            pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
