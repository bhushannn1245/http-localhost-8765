#!/usr/bin/env python3
"""Get a 60-day Threads token and your Threads user id. Run this on YOUR computer.

Before running: in your Meta app add the "Threads API" use case with the permissions
threads_basic, threads_content_publish and threads_manage_insights (for followers and views), add your Threads account as a Threads Tester
(and accept the invite in the Threads app: Settings > Account > Website permissions),
and add https://localhost/ as a Redirect Callback URL.

Run:  python autopost/tools/threads_setup.py
It prints a link: open it, approve, and you land on a page that may not load. Copy the
whole address from the browser bar and paste it here.
"""
import os
import sys
import urllib.parse

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _ask import ask  # noqa: E402

app_id = input("Threads App ID (Threads use case > Settings): ").strip()
secret = ask("Threads App Secret")
redirect = "https://localhost/"
print("\nOpen this link, approve, then copy the address you land on:\n")
print("https://threads.net/oauth/authorize?" + urllib.parse.urlencode({
    "client_id": app_id, "redirect_uri": redirect, "scope": "threads_basic,threads_content_publish,threads_manage_insights", "response_type": "code"}))
back = input("\nPaste the full address here: ").strip()
code = urllib.parse.parse_qs(urllib.parse.urlparse(back).query).get("code", [""])[0].split("#")[0]
if not code:
    sys.exit("No code found in that address.")

r = requests.post("https://graph.threads.net/oauth/access_token", timeout=60, data={
    "client_id": app_id, "client_secret": secret, "grant_type": "authorization_code", "redirect_uri": redirect, "code": code})
if not r.ok:
    sys.exit(f"Threads said: {r.text[:300]}")
short = r.json()["access_token"]
r = requests.get("https://graph.threads.net/access_token", timeout=60, params={
    "grant_type": "th_exchange_token", "client_secret": secret, "access_token": short})
if not r.ok:
    sys.exit(f"Threads said: {r.text[:300]}")
long_tok = r.json()["access_token"]
me = requests.get("https://graph.threads.net/v1.0/me", timeout=60, params={"fields": "id,username", "access_token": long_tok}).json()
print(f"\nThreads account @{me.get('username')}  threads_user_id {me.get('id')}")
with open("threads_token_KEEP_PRIVATE.txt", "w") as f:
    f.write(long_tok + "\n")
print("Saved the 60-day token in threads_token_KEEP_PRIVATE.txt. Put it in AUTOPOST_SECRETS, then delete the file.")
