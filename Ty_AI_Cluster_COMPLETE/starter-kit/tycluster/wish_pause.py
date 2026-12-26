"""F225: pause a large computation, resume it later, and keep important work first.

Checkpoints are local JSON files. This module does not run a model, does not
treat mock output as finished work, and does not change tysbox.
"""
from __future__ import annotations

import json
from pathlib import Path

WISH_ID = "F225"
WISH_TEXT = (
    "Use technology that pauses very large computations and resumes them "
    "later, while important work keeps priority."
)

PRIORITY_RANK = {"important": 0, "normal": 1, "low": 2}


class PauseError(ValueError):
    """The pause, resume, or priority request cannot be completed."""


def pause_computation(path, state: dict) -> dict:
    """Save a paused computation checkpoint and return a pause report."""
    if not isinstance(state, dict) or not state:
        raise PauseError("pause state is required")
    checkpoint = Path(path)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "wish_id": WISH_ID,
        "status": "paused",
        "state": state,
    }
    checkpoint.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "paused",
        "done": False,
        "mock_output_accepted": False,
        "checkpoint": str(checkpoint),
        "note": (
            "F225 pauses a computation and can resume it later. "
            "This pause is not a finished wish, and mock output does not make it done."
        ),
    }


def resume_computation(path) -> dict:
    """Load a paused checkpoint and return the saved state for later work."""
    checkpoint = Path(path)
    if not checkpoint.is_file():
        raise PauseError("paused checkpoint is missing")
    try:
        payload = json.loads(checkpoint.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PauseError(f"paused checkpoint does not parse: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("status") != "paused":
        raise PauseError("checkpoint is not a paused computation")
    state = payload.get("state")
    if not isinstance(state, dict):
        raise PauseError("paused checkpoint has no state")
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "resumed",
        "done": False,
        "mock_output_accepted": False,
        "state": state,
        "note": (
            "F225 resumes a paused computation from its checkpoint. "
            "This resume is not a finished wish, and mock output does not make it done."
        ),
    }


def order_by_priority(items: list[dict]) -> list[dict]:
    """Return work items with important work first. Unknown priority is refused."""
    ordered = []
    for item in items:
        if not isinstance(item, dict):
            raise PauseError("each work item must be an object")
        priority = str(item.get("priority") or "normal")
        if priority not in PRIORITY_RANK:
            raise PauseError(f"unknown priority: {priority}")
        ordered.append(dict(item, priority=priority))
    ordered.sort(key=lambda item: (PRIORITY_RANK[item["priority"]], str(item.get("id", ""))))
    return ordered


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F225 tool never does either."""
    return False
