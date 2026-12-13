#!/usr/bin/env python3
"""Get non-expiring Facebook Page tokens and Instagram account ids. Run this on YOUR computer.

1. In https://developers.facebook.com/tools/explorer pick your app, add the permissions
   pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic,
   instagram_content_publish, business_management, read_insights and
   instagram_manage_insights (the last two give the dashboard its views numbers),
   then press "Generate Access Token".
2. Run:  python autopost/tools/meta_setup.py
   It asks for your App ID, App Secret and that short token (typing is hidden), and prints
   every Page you manage with its linked Instagram account and a Page token that does not
   expire. The same Page token posts to both the Page and its Instagram account.

Nothing is saved or sent anywhere except to graph.facebook.com.
"""
import os
import json
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _ask import ask  # noqa: E402

G = "https://graph.facebook.com/v27.0"


def get(path, **params):
    r = requests.get(f"{G}/{path}", params=params, timeout=60)
    if not r.ok:
        sys.exit(f"Facebook said: {r.json().get('error', {}).get('message', r.text[:200])}")
    return r.json()


app_id = input("App ID: ").strip()
app_secret = ask("App Secret")
short = ask("Short user token from Graph API Explorer")

long_user = get("oauth/access_token", grant_type="fb_exchange_token", client_id=app_id,
                client_secret=app_secret, fb_exchange_token=short)["access_token"]
pages = get("me/accounts", fields="id,name,access_token,instagram_business_account{id,username}", access_token=long_user)

out = {"tokens": {}, "accounts": []}
for p in pages.get("data", []):
    ig = p.get("instagram_business_account") or {}
    print(f"\nPage: {p['name']}  (page_id {p['id']})")
    print(f"  Instagram: @{ig.get('username')}  (ig_user_id {ig.get('id')})" if ig else "  No Instagram professional account linked to this Page")
    out["accounts"].append({"page_name": p["name"], "page_id": p["id"], "ig_user_id": ig.get("id"), "ig_username": ig.get("username")})
    out["tokens"][p["id"]] = p["access_token"]

with open("meta_tokens_KEEP_PRIVATE.json", "w") as f:
    json.dump(out, f, indent=2)
print("\nSaved meta_tokens_KEEP_PRIVATE.json in this folder.")
print("Copy each Page token into AUTOPOST_SECRETS for that Page's Facebook and Instagram account ids,")
print("then DELETE that file. Never commit it or paste it in a chat.")
