"""Return only the newest Codex weekly counter. No network or transcript output."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

home = Path.home()
state = Path(os.getenv("XDG_STATE_HOME") or home / ".local/state")
sessions = Path(os.getenv("CODEX_HOME") or home / ".codex") / "sessions"
now = time.time()


def latest():
    try:
        data = json.loads((state / "omarchy/agents/usage/codex.json").read_text())
        ts = float(data.get("limitsFetchedAt") or 0) / 1000
        limits = [w for w in data.get("limits", []) if w["label"].lower().startswith("weekly")]
        stale = bool(data.get("limitsStale"))
    except (OSError, ValueError, TypeError, KeyError):
        ts, limits, stale = 0, [], True
    if limits and not stale and now - ts < 900:
        return dict(at=ts, limits=limits, stale=False)

    # Only scan bounded tails of recent sessions when the collector is unavailable.
    files = []
    for d in {datetime.fromtimestamp(now - i * 86400, tz).strftime("%Y/%m/%d")
              for tz in (None, timezone.utc) for i in (0, 1)}:
        for p in (sessions / d).glob("rollout-*.jsonl"):
            try:
                files.append((p.stat().st_mtime, p))
            except OSError:
                continue
    for mtime, p in sorted(files, reverse=True)[:8]:
        if mtime < ts:
            break
        try:
            with p.open("rb") as f:
                f.seek(max(0, f.seek(0, 2) - 524288))
                lines = f.read().splitlines()
        except OSError:
            continue
        for line in reversed(lines):
            if b'"rate_limits"' not in line:
                continue
            try:
                event = json.loads(line)
                r = event["payload"]["rate_limits"]
                if not r or r.get("limit_id") != "codex":
                    continue
                at = datetime.fromisoformat(event["timestamp"]).timestamp()
                w = next((v for v in (r.get("primary"), r.get("secondary"))
                          if v and v.get("window_minutes") == 10080), None)
                if w and at > ts:
                    reset = datetime.fromtimestamp(w["resets_at"], timezone.utc).isoformat()
                    limits = [dict(label="Weekly", percent=w["used_percent"]/100, resetsAt=reset)]
                    ts, stale = at, False
                if w:
                    break
            except (ValueError, TypeError, KeyError, OverflowError, OSError):
                continue
    return dict(at=ts, limits=limits, stale=stale)


from day_projection import project
print(json.dumps(project(latest(), "codex")))
