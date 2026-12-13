#!/usr/bin/env python3
"""Get the key for ONE autopost account and copy it, ready to paste into GitHub.

The dashboard (Settings > Autopost > Add account) shows the exact command, for example:

    python autopost/tools/add_account.py hs-th threads

It runs the right sign-in for the platform, copies the key to your clipboard, deletes the
temporary key file, and opens GitHub's "New secret" page. There, type the secret name it
prints (for example AP_HS_TH), paste the key with Ctrl+V and press "Add secret".
The dashboard shows the account as ready after the next check (a few minutes).

Platforms: youtube, instagram, facebook, threads.
Nothing is saved anywhere except the GitHub secret you add yourself.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "bhushannn1245/http-localhost-8765"
TOOL = {"youtube": "youtube_setup.py", "instagram": "meta_setup.py", "facebook": "meta_setup.py", "threads": "threads_setup.py"}


def secret_name(aid):
    return "AP_" + re.sub(r"[^A-Z0-9]", "_", aid.upper())


def copy(text):
    try:
        if sys.platform == "win32":
            subprocess.run("clip", input=text.encode("utf-16-le"), check=True, shell=True)
        elif sys.platform == "darwin":
            subprocess.run(["pbcopy"], input=text.encode(), check=True)
        else:
            import tkinter
            r = tkinter.Tk()
            r.withdraw()
            r.clipboard_clear()
            r.clipboard_append(text)
            r.update()
            r.destroy()
        return True
    except Exception:
        return False


def pick_page(data, platform):
    pages = data.get("accounts", [])
    if platform == "instagram":
        pages = [p for p in pages if p.get("ig_user_id")]
    if not pages:
        sys.exit("No Page found" + (" with an Instagram professional account linked." if platform == "instagram" else "."))
    if len(pages) == 1:
        return pages[0]
    print("\nWhich one is this account?")
    for i, p in enumerate(pages, 1):
        print(f"  {i}. {p['page_name']}" + (f"  (Instagram @{p['ig_username']})" if p.get("ig_username") else ""))
    while True:
        n = input("Number: ").strip()
        if n.isdigit() and 1 <= int(n) <= len(pages):
            return pages[int(n) - 1]


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in TOOL:
        sys.exit("Usage: python autopost/tools/add_account.py <account id> <youtube|instagram|facebook|threads>")
    aid, platform = sys.argv[1].strip(), sys.argv[2]
    work = tempfile.mkdtemp(prefix="autopost-key-")
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, TOOL[platform])], cwd=work)
        if r.returncode:
            sys.exit("The sign-in did not finish. Run this again.")
        if platform == "youtube":
            key = json.dumps(json.load(open(os.path.join(work, "youtube_token_KEEP_PRIVATE.json"))))
        elif platform == "threads":
            key = open(os.path.join(work, "threads_token_KEEP_PRIVATE.txt")).read().strip()
        else:
            data = json.load(open(os.path.join(work, "meta_tokens_KEEP_PRIVATE.json")))
            key = data["tokens"][pick_page(data, platform)["page_id"]]
    finally:
        shutil.rmtree(work, ignore_errors=True)  # the key file is gone either way

    name = secret_name(aid)
    print("\n" + "=" * 60)
    print(f"  Secret name:  {name}")
    if copy(key):
        print("  Secret value: copied to your clipboard (paste with Ctrl+V)")
    else:
        print("  Could not copy automatically. Run again, or copy the value shown below:")
        print("  " + key)
    print("=" * 60)
    print("\nOpening GitHub. Type the name above, paste the value, then press \"Add secret\".")
    webbrowser.open(f"https://github.com/{REPO}/settings/secrets/actions/new")
    input("\nPress Enter here after you added it (this clears the clipboard)... ")
    copy(" ")


if __name__ == "__main__":
    main()
