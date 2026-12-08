"""Load product events: user_id, event name, timestamp."""
import csv
import json
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Event:
    user_id: str
    event: str
    ts: datetime


def _parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00")).replace(tzinfo=None)


def load(path: str) -> list[Event]:
    """CSV (user_id,event,ts) or JSONL ({"user_id": ..., "event": ..., "ts": ...})."""
    events = []
    if path.endswith(".jsonl"):
        with open(path) as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    events.append(Event(str(row["user_id"]), row["event"], _parse_ts(row["ts"])))
    else:
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                events.append(Event(str(row["user_id"]), row["event"], _parse_ts(row["ts"])))
    events.sort(key=lambda e: e.ts)
    return events
