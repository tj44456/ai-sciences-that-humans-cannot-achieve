"""Append-only event log: one JSON object per line in logs/events.jsonl.

Entries are only ever added. The kit never edits or truncates the log.
"""
from __future__ import annotations

import json
from pathlib import Path

from .schema import utc_now


class EventLog:
    def __init__(self, home: str | Path):
        self.path = Path(home) / "logs" / "events.jsonl"

    def write(self, event: str, **fields) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        record = {"at": utc_now(), "event": event, **fields}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        return out
