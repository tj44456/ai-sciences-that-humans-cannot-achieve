"""F026: a local Owl3D settings checklist and before/after fixture check.

This helper lists published Owl3D output formats and checks fixture
before-and-after frame sizes. It does not start Owl3D, does not change
Owl3D, and does not apply anything on the PC, Shadow PC, or Meta Quest
3S. Those steps wait for Ty. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F026"
WISH_TEXT = (
    "Apply the screen wishes through the Owl3D app on the PC, "
    "Shadow PC or Meta Quest 3S."
)
OWL3D_CONVERTER_SOURCE = (
    "Owl3D, Convert a video to 3D, "
    "https://www.owl3d.com/tutorial/converter"
)
OWL3D_SPECS_SOURCE = (
    "Owl3D, Owl3D Cloud Specs: Input, Output, Codec, HDR and Limits, "
    "updated 12 November 2026, "
    "https://www.owl3d.com/guides/owl3d-cloud-specs"
)
QUEST_SOURCE = (
    "Meta, Meta Quest 3S, display resolution 1832 x 1920 pixels per eye, "
    "https://www.meta.com/quest/quest-3s/"
)

FORMATS = ("Full SBS", "Half SBS", "Top-Bottom")
TARGETS = ("PC", "Shadow PC", "Meta Quest 3S")
CHECKED_KEYS = ("format", "target", "width", "height")

# Owl3D published Full SBS example: 1920 x 1080 becomes 3840 x 1080.
BEFORE_WIDTH = 1920
BEFORE_HEIGHT = 1080
AFTER_FULL_SBS_WIDTH = 3840
AFTER_FULL_SBS_HEIGHT = 1080
QUEST_EYE_WIDTH = 1832
QUEST_EYE_HEIGHT = 1920


class Owl3DCheckError(ValueError):
    """The Owl3D checklist or before/after check cannot be completed."""


def _positive_int(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise Owl3DCheckError(f"{name} must be an integer")
    if value < 1:
        raise Owl3DCheckError(f"{name} must be > 0")
    return value


def _settings(values, name: str) -> dict:
    if not isinstance(values, dict):
        raise Owl3DCheckError(f"{name} must be a settings map")
    missing = [key for key in CHECKED_KEYS if key not in values]
    if missing:
        raise Owl3DCheckError(f"{name} is missing {', '.join(missing)}")
    fmt = str(values["format"]).strip()
    target = str(values["target"]).strip()
    if fmt not in FORMATS:
        raise Owl3DCheckError("format must be Full SBS, Half SBS, or Top-Bottom")
    if target not in TARGETS:
        raise Owl3DCheckError("target must be PC, Shadow PC, or Meta Quest 3S")
    return {
        "format": fmt,
        "target": target,
        "width": _positive_int(values["width"], f"{name} width"),
        "height": _positive_int(values["height"], f"{name} height"),
    }


def expected_after(before: dict) -> dict:
    """Return the published Owl3D output size for a fixture source frame."""
    source = _settings(before, "before")
    width = source["width"]
    height = source["height"]
    if source["format"] == "Full SBS":
        width = width * 2
    elif source["format"] == "Top-Bottom":
        height = height * 2
    return {
        "format": source["format"],
        "target": source["target"],
        "width": width,
        "height": height,
    }


def check_before_after(before, after) -> dict:
    """Compare fixture Owl3D output with the published frame-size rule."""
    source = _settings(before, "before")
    result = _settings(after, "after")
    wanted = expected_after(source)
    mismatches = []
    for key in CHECKED_KEYS:
        if wanted[key] != result[key]:
            mismatches.append(
                {
                    "setting": key,
                    "expected": wanted[key],
                    "actual": result[key],
                }
            )
    return {
        "wish_id": WISH_ID,
        "matched": not mismatches,
        "mismatches": mismatches,
        "before": source,
        "after": result,
        "expected_after": wanted,
        "changes_owl3d": False,
        "applies_to_device": False,
        "done": False,
    }


def refuse_apply() -> None:
    """Refuse starting Owl3D or applying output on a real device."""
    raise Owl3DCheckError(
        "starting Owl3D or applying output on the PC, Shadow PC, or "
        "Meta Quest 3S waits for Ty; this checklist changes nothing"
    )


def checklist() -> dict:
    """Return a local F026 Owl3D checklist. The wish stays unfinished."""
    before = {
        "format": "Full SBS",
        "target": "Meta Quest 3S",
        "width": BEFORE_WIDTH,
        "height": BEFORE_HEIGHT,
    }
    after = {
        "format": "Full SBS",
        "target": "Meta Quest 3S",
        "width": AFTER_FULL_SBS_WIDTH,
        "height": AFTER_FULL_SBS_HEIGHT,
    }
    comparison = check_before_after(before, after)
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "owl3d_checklist",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "changes_owl3d": False,
        "applies_to_device": False,
        "screen_wishes_applied": False,
        "formats": list(FORMATS),
        "targets": list(TARGETS),
        "quest_eye_width": QUEST_EYE_WIDTH,
        "quest_eye_height": QUEST_EYE_HEIGHT,
        "comparison": comparison,
        "sources": [
            OWL3D_CONVERTER_SOURCE,
            OWL3D_SPECS_SOURCE,
            QUEST_SOURCE,
        ],
        "limits": (
            "This helper lists published Owl3D formats and checks fixture "
            "before-and-after frame sizes. It does not start Owl3D, does "
            "not change Owl3D, and does not apply anything on the PC, "
            "Shadow PC, or Meta Quest 3S. Those steps wait for Ty."
        ),
        "note": (
            "F026 records a settings checklist and before/after checks "
            "for Owl3D output. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F026 tool never does either."""
    return False
