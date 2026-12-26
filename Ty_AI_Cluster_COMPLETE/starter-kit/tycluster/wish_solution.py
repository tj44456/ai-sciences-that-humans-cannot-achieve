"""F162: check that a proposed solution lists the required parts.

A complete proposal names conditions, implementation steps, verification
criteria, failure detection, and feedback. This checker does not run a model,
does not treat mock output as finished work, and does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F162"
WISH_TEXT = (
    "Correct application: every proposed solution includes conditions, "
    "implementation steps, verification criteria, failure detection and "
    "feedback (pasted note)."
)
REQUIRED_FIELDS = (
    "conditions",
    "steps",
    "verification",
    "failure_detection",
    "feedback",
)


class SolutionError(ValueError):
    """The proposed solution is missing a required part."""


def _nonempty(value) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple)):
        return any(_nonempty(item) for item in value)
    return False


def check_proposed_solution(proposal: dict) -> dict:
    """Return a checklist report. Incomplete proposals are refused."""
    if not isinstance(proposal, dict):
        raise SolutionError("proposal must be an object")
    missing = [field for field in REQUIRED_FIELDS if not _nonempty(proposal.get(field))]
    if missing:
        raise SolutionError("proposal is missing: " + ", ".join(missing))
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "checked",
        "done": False,
        "mock_output_accepted": False,
        "complete": True,
        "fields": list(REQUIRED_FIELDS),
        "note": (
            "F162 checks that a proposed solution lists conditions, steps, "
            "verification, failure detection, and feedback. This check is not "
            "a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F162 checker never does either."""
    return False
