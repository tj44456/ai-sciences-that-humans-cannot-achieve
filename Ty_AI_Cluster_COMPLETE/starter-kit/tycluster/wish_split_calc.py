"""F185: split one calculation range into many small pieces.

This is work-unit splitting for catalog wish F185. It writes a plan only.
It does not run a model, does not treat mock output as finished work, and
does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F185"
WISH_TEXT = (
    "Split calculations into many small pieces, like seeds planted in many "
    "places (Folding@home / PS3 clusters)."
)


class SplitCalcError(ValueError):
    """The calculation range or piece count cannot be split."""


def split_calculation(start: int, stop: int, pieces: int) -> dict:
    """Split the half-open integer range [start, stop) into contiguous pieces.

    The pieces cover the whole range with no overlap. The result is a plan.
    ``done`` stays false. Mock output is not accepted as completion.
    """
    if not isinstance(start, int) or not isinstance(stop, int) or isinstance(start, bool) or isinstance(stop, bool):
        raise SplitCalcError("start and stop must be integers")
    if not isinstance(pieces, int) or isinstance(pieces, bool):
        raise SplitCalcError("pieces must be an integer")
    if stop <= start:
        raise SplitCalcError("stop must be greater than start")
    if pieces < 1:
        raise SplitCalcError("at least one piece is required")
    span = stop - start
    if pieces > span:
        raise SplitCalcError("pieces cannot exceed the size of the range")
    base, extra = divmod(span, pieces)
    units = []
    cursor = start
    for index in range(1, pieces + 1):
        size = base + (1 if index <= extra else 0)
        units.append({
            "piece": index,
            "start": cursor,
            "stop": cursor + size,
            "status": "planned",
        })
        cursor += size
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "planned",
        "done": False,
        "mock_output_accepted": False,
        "start": start,
        "stop": stop,
        "pieces": units,
        "note": (
            "F185 splits a calculation into many small pieces. "
            "This plan is not a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F185 splitter never does either."""
    return False
