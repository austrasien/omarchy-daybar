"""Extrapolate quota points spent today, stopping at the provider's reset."""
import json
import os
from datetime import datetime
from pathlib import Path


def project(data, provider, folder=None):
    folder = folder or Path(os.getenv("XDG_STATE_HOME") or Path.home()/".local/state")/"omarchy/daybar"
    path = folder / ("pace-" + provider + ".json")
    try:
        prev = json.loads(path.read_text())
    except (OSError, ValueError):
        prev = {}
    for limit in data["limits"]:
        limit.pop("forecast", None)
        try:
            reset = datetime.fromisoformat(limit["resetsAt"].replace("Z", "+00:00")).timestamp()
            at, used = data["at"], float(limit["percent"])
        except (KeyError, TypeError, ValueError):
            continue
        midnight = datetime.fromtimestamp(at).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()
        start = reset - 604800
        if not start <= at < reset or data["stale"]:
            continue
        same = abs(prev.get("reset",0)-reset)<2 and prev.get("at",0)<=at
        if start >= midnight:
            base, initial = start, 0
        elif same and prev["at"] >= midnight:
            base, initial = prev["base"], prev["initial"]
        elif same and midnight-prev["at"] <= 3600:
            base, initial = midnight, prev["used"]
        else:
            base, initial = at, used
        if used < initial:
            base, initial = at, used
        record = dict(reset=reset,at=at,used=used,base=base,initial=initial)
        if record != prev and at >= prev.get("at",0):
            folder.mkdir(parents=True,exist_ok=True)
            tmp = path.with_suffix(".tmp-"+str(os.getpid()))
            tmp.write_text(json.dumps(record))
            tmp.replace(path)
        # Fall back to weekly pace until two sufficiently separated samples exist.
        if at-base >= 900:
            rate = (used-initial)/(at-base)
        else:
            rate = used/max(900,at-start)
        end = used + rate*(reset-at)
        f = dict(mid=end, daily=at-base>=900)
        if end>=1 and rate>0:
            f["capAt"]=datetime.fromtimestamp(at+max(0,1-used)/rate).astimezone().isoformat()
        limit["forecast"]=f
    return data
