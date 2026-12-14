#!/usr/bin/env python3
"""Print seconds until the next released (not on hold), not fully posted queue item is due.
Prints 0 if one is already due, nothing if there is none. Used by autopost-timer.yml."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
now = dt.datetime.now(dt.timezone.utc)
best = None
for qf in sorted((ROOT / "queue").glob("*.json")):
    if qf.name.startswith("_"):
        continue
    q = json.loads(qf.read_text(encoding="utf-8"))
    if q.get("hold") or not q.get("due"):
        continue
    try:
        st = json.loads((ROOT / "status" / qf.name).read_text(encoding="utf-8")).get("targets", {})
    except (FileNotFoundError, ValueError):
        st = {}
    left = [t for t in q.get("targets", {}) if (st.get(t) or {}).get("status") != "posted"
            and (st.get(t) or {}).get("tries", 0) < 3]
    for t in left:
        d = q["targets"][t].get("due") or q["due"]
        due = max(dt.datetime.fromisoformat(d.replace("Z", "+00:00")), dt.datetime.fromisoformat(q["due"].replace("Z", "+00:00")))
        secs = max(0, int((due - now).total_seconds()))
        best = secs if best is None else min(best, secs)
if best is not None:
    print(best)
