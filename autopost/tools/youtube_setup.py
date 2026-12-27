#!/usr/bin/env python3
"""Get a YouTube refresh token for uploads. Run this on YOUR computer (it opens your browser).

Before running: in Google Cloud Console create a project, enable "YouTube Data API v3",
set up the OAuth consent screen (External, add yourself as a test user, then press
"Publish app" so the token does not expire after 7 days), and create an OAuth client of
type "Desktop app". Keep its Client ID and Client Secret ready.

Run:  pip install requests
      python autopost/tools/youtube_setup.py
Sign in with the Google account that owns the channel and allow access.
"""
import os
import http.server
import json
import sys
import threading
import urllib.parse
import webbrowser

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _ask import ask  # noqa: E402

cid = input("OAuth Client ID: ").strip()
secret = ask("OAuth Client Secret")
PORT = 8765
redirect = f"http://127.0.0.1:{PORT}/"
got = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        got.update(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Done. You can close this tab and go back to the terminal.")

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.handle_request, daemon=True).start()
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": redirect, "response_type": "code", "access_type": "offline", "prompt": "select_account consent",
    "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly"})
print("Opening your browser. If it does not open, visit:\n" + url)
webbrowser.open(url)
while "code" not in got and "error" not in got:
    threading.Event().wait(0.5)
if "error" in got:
    sys.exit(f"Google said: {got['error'][0]}")

r = requests.post("https://oauth2.googleapis.com/token", timeout=60, data={
    "code": got["code"][0], "client_id": cid, "client_secret": secret, "redirect_uri": redirect, "grant_type": "authorization_code"})
if not r.ok or "refresh_token" not in r.json():
    sys.exit(f"Google said: {r.text[:300]}")
tok = r.json()
ch = requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=60,
                  params={"part": "snippet", "mine": "true"}, headers={"Authorization": f"Bearer {tok['access_token']}"}).json()
name = (ch.get("items") or [{}])[0].get("snippet", {}).get("title")
print(f"\nChannel: {name}")
with open("youtube_token_KEEP_PRIVATE.json", "w") as f:
    json.dump({"client_id": cid, "client_secret": secret, "refresh_token": tok["refresh_token"]}, f, indent=2)
print("Saved youtube_token_KEEP_PRIVATE.json. Put its contents in AUTOPOST_SECRETS for the YouTube account, then delete the file.")
