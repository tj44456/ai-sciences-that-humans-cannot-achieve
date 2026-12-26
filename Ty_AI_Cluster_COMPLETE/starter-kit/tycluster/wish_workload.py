"""F135: divide one wish into work units and assign them among components.

This is the Folding@home-style split for catalog wish F135. It writes a plan
only. It does not run a model, does not treat mock output as finished work,
and does not change tysbox.
"""
from __future__ import annotations

from .scheduler import split_wish

WISH_ID = "F135"
WISH_TEXT = (
    "Divide the workloads of the wishes into units among components, "
    "Folding@home style."
)


class WorkloadError(ValueError):
    """The wish or the component list cannot be divided."""


def divide_wish_workload(wish_text: str, components: list[str], max_units: int = 6) -> dict:
    """Split wish_text into units and assign each unit to one component.

    Assignment is round-robin across the named components. The result is a
    plan. ``done`` stays false. Mock output is not accepted as completion.
    """
    text = (wish_text or "").strip()
    if not text:
        raise WorkloadError("wish text is required")
    names = [str(name).strip() for name in components if str(name).strip()]
    if not names:
        raise WorkloadError("at least one component is required")
    if len(set(names)) != len(names):
        raise WorkloadError("component names must be unique")
    goals = split_wish(text, max_units=max_units)
    units = []
    for index, goal in enumerate(goals, start=1):
        units.append({
            "unit": index,
            "goal": goal,
            "component": names[(index - 1) % len(names)],
            "status": "planned",
        })
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "source_wish": text,
        "label": "planned",
        "done": False,
        "mock_output_accepted": False,
        "components": names,
        "units": units,
        "note": (
            "F135 divides a wish into units among components. "
            "This plan is not a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F135 planner never does either."""
    return False
