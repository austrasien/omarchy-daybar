"""Tokens by day for ChatGPT, Claude and Grok, summed over the machines My Agents syncs.

My Agents only keeps the last week, so each day is kept here as it goes by.
"""
import json
import os
import re
from pathlib import Path

state = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "omarchy"
store = state / "daybar/ai-days.json"
providers = ("codex", "grok", "claude")


def read(path):
    try:
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


# Machine -> provider -> date -> tokens. A synced folder holds this machine too;
# without one, its own records are all there is.
machines = {}
for path in (state / "agents/sync").glob("*.json"):
    data = read(path)
    if isinstance(data.get("providers"), dict):
        machines[str(data.get("deviceId") or path.stem)] = data["providers"]
if not machines:
    machines["local"] = {p: read(state / f"agents/usage/{p}.json") for p in providers}

kept = read(store)
before = json.dumps(kept, sort_keys=True)
for machine, records in machines.items():
    for provider in providers:
        for day in (records.get(provider) or {}).get("recentDays") or []:
            date, tokens = str(day.get("date")), int(day.get("messageCount") or 0)
            if tokens > 0 and re.fullmatch(r"\d{4}-\d\d-\d\d", date):
                days = kept.setdefault(machine, {}).setdefault(provider, {})
                # A session file deleted later must not shrink a day gone by.
                days[date] = max(tokens, days.get(date, 0))
if json.dumps(kept, sort_keys=True) != before:
    store.parent.mkdir(parents=True, exist_ok=True)
    tmp = store.with_suffix(".tmp")
    tmp.write_text(json.dumps(kept, indent=1, sort_keys=True))
    tmp.replace(store)

total = {}
for records in kept.values():
    for provider in providers:
        for date, tokens in records.get(provider, {}).items():
            total.setdefault(date, dict.fromkeys(providers, 0))[provider] += tokens
print(json.dumps([dict(date=d, **total[d]) for d in sorted(total)]))
