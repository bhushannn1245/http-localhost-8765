#!/usr/bin/env python3
"""Post queued videos exactly on time.

GitHub starts scheduled jobs hours late, so this starts early, waits, and posts at the
due time. Each target is tried once only: a failed one is never retried by itself, so a
post cannot go out twice. Keys come in as AP_<ACCOUNT ID> environment variables.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOOK_AHEAD = 5 * 3600     # wait for posts due within this time
MAX_RUN = 5.6 * 3600      # GitHub stops a job after 6 hours
TOO_LATE = 12 * 3600      # older than this: leave it for a person to decide
start = time.time()


def sh(*a, **k):
    return subprocess.run(a, cwd=ROOT.parent, **k)


def pull():
    if sh("git", "pull", "-q", "--rebase").returncode:
        sys.exit("could not read the latest queue; stopping so nothing posts twice")


def targets():
    accs = {a["id"] for a in json.loads((ROOT / "accounts.json").read_text())["accounts"] if a.get("enabled", True)}
    out = []
    for f in sorted((ROOT / "queue").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        if f.name.startswith("_") or p.get("hold") or not p.get("timed"):
            continue
        sf = ROOT / "status" / f"{p['id']}.json"
        st = json.loads(sf.read_text(encoding="utf-8"))["targets"] if sf.exists() else {}
        for aid, t in p["targets"].items():
            if aid in accs and aid not in st:
                due = dt.datetime.fromisoformat(t.get("due") or p["due"]).timestamp()
                out.append((due, p["id"], aid))
    return sorted(out)


def save(pid):
    sh("git", "add", f"autopost/status/{pid}.json")
    sh("git", "commit", "-qm", f"Posted: {pid}")
    for i in range(5):
        if sh("git", "pull", "-q", "--rebase").returncode == 0 and sh("git", "push", "-q").returncode == 0:
            return
        time.sleep(5 * (i + 1))
    sys.exit("could not save the result; stopping so nothing posts twice")


def keys(aid):
    env = {k: v for k, v in os.environ.items() if not k.startswith("AP_")}
    env.update(ACCOUNT_ID=aid, ACCOUNT_KEY=os.environ.get("AP_" + aid.upper().replace("-", "_"), ""))
    return env


def covers():
    """Give every posted YouTube and Facebook video its cover picture (a missing cover never blocks a post)."""
    for a in json.loads((ROOT / "accounts.json").read_text())["accounts"]:
        if a["platform"] in ("youtube", "facebook") and a.get("enabled", True):
            sh(sys.executable, "autopost/autopost.py", "--account", a["id"], "--covers", env=keys(a["id"]))
    if sh("git", "status", "--porcelain", "autopost/status", capture_output=True, text=True).stdout.strip():
        for f in sorted((ROOT / "status").glob("nachiketa-*.json")):
            sh("git", "add", str(f.relative_to(ROOT.parent)))
        sh("git", "commit", "-qam", "Covers added")
        for i in range(5):
            if sh("git", "pull", "-q", "--rebase").returncode == 0 and sh("git", "push", "-q").returncode == 0:
                return
            time.sleep(5 * (i + 1))


def main():
    dry = "--dry-run" in sys.argv
    tried = set()
    while time.time() - start < MAX_RUN:
        if not dry:
            pull()
        now = time.time()
        todo = [x for x in targets() if (x[1], x[2]) not in tried and x[0] > now - TOO_LATE]
        if dry:
            for due, pid, aid in todo:
                print(pid, aid, dt.datetime.fromtimestamp(due, dt.timezone(dt.timedelta(hours=5.5))))
            return
        if not todo or todo[0][0] - now > LOOK_AHEAD:
            covers()
            print("nothing due soon", flush=True)
            return
        due, pid, aid = todo[0]
        if due > now:
            print(f"next: {pid} -> {aid} in {int(due - now)} s", flush=True)
            time.sleep(min(due - now, 300) + .5)
            continue
        tried.add((pid, aid))
        env = keys(aid)
        sh(sys.executable, "autopost/autopost.py", "--account", aid, "--only", pid, "--timed", env=env)
        sf = ROOT / "status" / f"{pid}.json"
        st = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {"id": pid, "targets": {}}
        if aid not in st["targets"]:  # it stopped half way: a person must look before any retry
            st["targets"][aid] = {"status": "failed", "tries": 1, "error": "stopped without a result; check the app"}
            sf.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        save(pid)
        if not any(x[0] <= time.time() and (x[1], x[2]) not in tried for x in targets()):
            covers()


main()
