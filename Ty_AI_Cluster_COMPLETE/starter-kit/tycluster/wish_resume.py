"""F238: keep wish work going after an interruption by resuming saved checkpoints.

This uses the kit scheduler's crash-safe recover path. It does not run a model,
does not treat mock output as finished work, and does not change tysbox.
"""
from __future__ import annotations

from .eventlog import EventLog
from .scheduler import Scheduler
from .store import Store

WISH_ID = "F238"
WISH_TEXT = (
    "Keep working on the wishes even after reboot, shutdown, power or "
    "internet outage."
)


def resume_wish_work(home) -> dict:
    """Recover in-progress units and keep their saved checkpoints.

    The result is a resume report. ``done`` stays false. Mock output is not
    accepted as completion.
    """
    store = Store(home)
    store.init()
    log = EventLog(home)
    recovered_ids = Scheduler(store, log).recover()
    recovered = []
    for unit_id in recovered_ids:
        unit = store.load_unit(unit_id)
        recovered.append({
            "unit_id": unit_id,
            "status": unit["status"],
            "checkpoint_steps": [item["step"] for item in unit.get("checkpoints", [])],
            "next_step": unit.get("next_step"),
        })
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "resumed" if recovered else "idle",
        "done": False,
        "mock_output_accepted": False,
        "recovered": recovered,
        "note": (
            "F238 resumes wish work from saved checkpoints after an interruption. "
            "This resume is not a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F238 resume never does either."""
    return False
