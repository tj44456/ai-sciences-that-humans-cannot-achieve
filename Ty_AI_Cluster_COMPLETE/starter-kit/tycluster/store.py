"""The shared folder ("cache / shared memory"): where units, wishes, results and logs live.

Layout of the shared folder (called the "home"):

  home/
    wishes/        W-<id>.json          one file per wish
    units/         U-<id>.json          one file per work unit (stage is in "status")
    locks/         U-<id>.lock          claim files; stale ones are moved, never deleted
    locks/stale/   old lock files kept for inspection
    approvals/     A-<id>.json          risky actions waiting for Ty
    results/       W-<id>-result.md     assembled answers
    logs/          events.jsonl         append-only event log
    control/       STOP                 if this file exists, no new work starts (an "interrupt")
    resource_policy.json  ceilings and auto_sizing (see resources.py)
    workers.json   list of workers ("cores")

Units stay in one folder and carry their stage in the "status" field. That
avoids moving files between folders and keeps every unit easy to find.
Nothing in this kit deletes files.
"""
from __future__ import annotations

import json
from pathlib import Path

from .schema import atomic_write_json, read_json, utc_now, validate_unit

SUBDIRS = ("wishes", "units", "locks", "locks/stale", "approvals", "results", "logs", "control",
           "knowledge", "knowledge/solutions")

DEFAULT_WORKERS = [
    # name, role, endpoint kind. "mock" needs no model and is safe for testing.
    {"name": "alpha-1", "role": "worker", "endpoint": "mock"},
    {"name": "alpha-2", "role": "worker", "endpoint": "mock"},
    {"name": "omega-checker", "role": "checker", "endpoint": "mock"},
]


def configured_default_workers(home) -> list[dict]:
    """Return the default workers for a new home folder.

    With no local_endpoint.json, the three default workers stay mock.
    When that file names a localhost openai_compatible endpoint, those
    workers record that real endpoint, including its model name. Mock
    workers remain the default when nothing is configured. This reads
    only the given home folder. It does not change workers on tysbox.
    """
    workers = [dict(worker) for worker in DEFAULT_WORKERS]
    path = Path(home) / "local_endpoint.json"
    if not path.is_file():
        return workers
    from .endpoints import load_configured_endpoint

    endpoint = load_configured_endpoint(home)
    if endpoint is None or getattr(endpoint, "name", "mock") == "mock":
        return workers
    data = json.loads(path.read_text(encoding="utf-8"))
    recorded = {
        "kind": "openai_compatible",
        "base_url": data.get("base_url"),
        "model": data.get("model"),
    }
    if data.get("api_key_env"):
        recorded["api_key_env"] = data["api_key_env"]
    for worker in workers:
        worker["endpoint"] = dict(recorded)
    return workers


class Store:
    def __init__(self, home: str | Path):
        self.home = Path(home)

    # ---- setup -----------------------------------------------------------
    def init(self) -> None:
        for sub in SUBDIRS:
            (self.home / sub).mkdir(parents=True, exist_ok=True)
        from .resources import load_policy
        load_policy(self.home)  # creates resource_policy.json with defaults if missing
        workers = self.home / "workers.json"
        if not workers.exists():
            atomic_write_json(workers, {"workers": configured_default_workers(self.home)})

    def workers(self) -> list[dict]:
        return [w for w in read_json(self.home / "workers.json")["workers"] if w.get("enabled", True)]

    # ---- wishes ----------------------------------------------------------
    def save_wish(self, wish: dict) -> Path:
        path = self.home / "wishes" / f"{wish['id']}.json"
        atomic_write_json(path, wish)
        return path

    def load_wish(self, wish_id: str) -> dict:
        return read_json(self.home / "wishes" / f"{wish_id}.json")

    def wishes(self) -> list[dict]:
        return [read_json(p) for p in sorted((self.home / "wishes").glob("W-*.json"))]

    # ---- units -----------------------------------------------------------
    def unit_path(self, unit_id: str) -> Path:
        return self.home / "units" / f"{unit_id}.json"

    def save_unit(self, unit: dict) -> None:
        problems = validate_unit(unit)
        if problems:
            raise ValueError(f"refusing to save invalid unit {unit.get('id')}: {problems}")
        unit["updated_at"] = utc_now()
        atomic_write_json(self.unit_path(unit["id"]), unit)

    def load_unit(self, unit_id: str) -> dict:
        return read_json(self.unit_path(unit_id))

    def units(self, wish_id: str | None = None, status: str | None = None) -> list[dict]:
        out = []
        # Science-track units (SCI-*.json) belong to the queue wish "SCIENCE-<wish>",
        # so they never mix into the normal wish Fxxx.
        paths = sorted((self.home / "units").glob("U-*.json")) + sorted((self.home / "units").glob("SCI-*.json"))
        for p in paths:
            try:
                u = read_json(p)
            except (OSError, json.JSONDecodeError):
                continue  # an unreadable unit is reported by "status", never removed
            owner = u.get("parent_wish", {}).get("id")
            if str(u.get("id", "")).startswith("SCI-"):
                owner = "SCIENCE-" + str(owner)
            if wish_id and owner != wish_id:
                continue
            if status and u.get("status") != status:
                continue
            out.append(u)
        return out

    # ---- interrupts ------------------------------------------------------
    def stop_requested(self) -> bool:
        """Ty can create the file control/STOP to pause new work safely."""
        return (self.home / "control" / "STOP").exists()
