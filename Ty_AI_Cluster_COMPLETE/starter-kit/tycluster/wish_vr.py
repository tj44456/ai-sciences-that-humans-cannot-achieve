"""F019: a local stereoscopic side-by-side preview.

This tool builds a side-by-side PPM pair from two fixture views. It can
preview that pair without a headset. Putting the preview on a real
display or a Meta Quest waits for Ty. It does not change a screen and
does not claim that a screen already looks like VR. Mock output does
not mark the wish done. This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F019"
WISH_TEXT = (
    "Make screens look as if viewed in VR, with or without a VR headset."
)
PPM_SOURCE = (
    "Netpbm, PPM format specification, "
    "https://netpbm.sourceforge.net/doc/ppm.html"
)
OPENXR_SOURCE = (
    "Khronos Group, The OpenXR Specification, stereo views, "
    "https://registry.khronos.org/OpenXR/specs/1.0/html/xrspec.html"
)


class VrPreviewError(ValueError):
    """The VR preview cannot be built or applied."""


def _parse_ppm(text: str, name: str) -> tuple[int, int, list[tuple[int, int, int]]]:
    if not isinstance(text, str) or not text.strip():
        raise VrPreviewError(f"{name} must be a PPM image")
    tokens = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            tokens.extend(line.split())
    if len(tokens) < 4 or tokens[0] != "P3":
        raise VrPreviewError(f"{name} must be a P3 PPM image")
    try:
        width = int(tokens[1])
        height = int(tokens[2])
        maxval = int(tokens[3])
    except ValueError as exc:
        raise VrPreviewError(f"{name} has a bad PPM header") from exc
    if width < 1 or height < 1:
        raise VrPreviewError(f"{name} must have a positive size")
    if maxval != 255:
        raise VrPreviewError(f"{name} must use maxval 255")
    values = tokens[4:]
    if len(values) != width * height * 3:
        raise VrPreviewError(f"{name} pixel count does not match its size")
    pixels = []
    try:
        numbers = [int(value) for value in values]
    except ValueError as exc:
        raise VrPreviewError(f"{name} has a non-integer pixel") from exc
    if any(value < 0 or value > 255 for value in numbers):
        raise VrPreviewError(f"{name} pixel values must be 0 to 255")
    for index in range(0, len(numbers), 3):
        pixels.append((numbers[index], numbers[index + 1], numbers[index + 2]))
    return width, height, pixels


def _write_ppm(width: int, height: int, pixels: list[tuple[int, int, int]]) -> str:
    lines = ["P3", f"{width} {height}", "255"]
    for row in range(height):
        start = row * width
        chunk = pixels[start : start + width]
        lines.append(" ".join(f"{r} {g} {b}" for r, g, b in chunk))
    return "\n".join(lines) + "\n"


def side_by_side(left_ppm: str, right_ppm: str) -> dict:
    """Return a side-by-side PPM pair. This does not change a display."""
    left_w, left_h, left_px = _parse_ppm(left_ppm, "left")
    right_w, right_h, right_px = _parse_ppm(right_ppm, "right")
    if (left_w, left_h) != (right_w, right_h):
        raise VrPreviewError("left and right views must have the same size")
    width = left_w + right_w
    pixels = []
    for row in range(left_h):
        start = row * left_w
        pixels.extend(left_px[start : start + left_w])
        pixels.extend(right_px[start : start + right_w])
    preview = _write_ppm(width, left_h, pixels)
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "side_by_side_preview",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "headset_required": False,
        "changes_display": False,
        "looks_like_vr": False,
        "left_width": left_w,
        "right_width": right_w,
        "width": width,
        "height": left_h,
        "ppm": preview,
        "sources": [PPM_SOURCE, OPENXR_SOURCE],
        "limits": (
            "This preview writes a local side-by-side PPM pair. It works "
            "without a headset. It does not change a screen, does not "
            "change tysbox, and does not claim that a screen already "
            "looks like VR. Putting the preview on a real display or a "
            "Meta Quest waits for Ty."
        ),
        "note": (
            "F019 builds a local stereoscopic side-by-side preview. This "
            "is not a finished wish, and mock output does not make it done."
        ),
    }


def refuse_apply() -> None:
    """Refuse changing a real display or headset."""
    raise VrPreviewError(
        "changing a real display or headset waits for Ty; this preview "
        "changes nothing"
    )


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F019 tool never does either."""
    return False
