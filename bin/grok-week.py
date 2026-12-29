"""Return the newest Grok weekly counter, from this machine or a synced one."""
import json
import os
from datetime import datetime
from pathlib import Path

state = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "omarchy/agents"


def weekly(record):
    return [w for w in record.get("limits") or []
            if str(w.get("label", "")).lower().startswith("weekly")]


def latest():
    best = dict(at=0, limits=[], stale=True)
    for path in [state / "usage/grok.json", *(state / "sync").glob("*.json")]:
        try:
            data = json.loads(path.read_text())
            if path.parent.name == "sync":
                record = data["providers"]["grok"]
                at = datetime.fromisoformat(data["updatedAt"].replace("Z", "+00:00")).timestamp()
            else:
                record = data
                at = float(data.get("limitsFetchedAt") or 0) / 1000
            limits = weekly(record)
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            continue
        if limits and at > best["at"]:
            best = dict(at=at, limits=limits, stale=bool(record.get("limitsStale")))
    return best


print(json.dumps(latest()))
