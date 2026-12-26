"""F025: a local scale-check helper for fixture images and video frames.

This helper measures pixel distances on a P3 PPM fixture and converts
them with a stated scale. It uses published water-molecule distances
and published adult height means as check values. It does not capture
a screen, does not change a display, and does not claim that a real
screen already shows correct scale. Mock output does not mark the
wish done. This module does not change tysbox.
"""
from __future__ import annotations

import math

WISH_ID = "F025"
WISH_TEXT = (
    "Measure sizes on screen (for example water molecules, people) "
    "so scale and proportions look right."
)
PPM_SOURCE = (
    "Netpbm, PPM format specification, "
    "https://netpbm.sourceforge.net/doc/ppm.html"
)
WATER_SOURCE = (
    "NIST Computational Chemistry Comparison and Benchmark Database, "
    "experimental geometry for H2O, CAS 7732-18-5, "
    "https://cccbdb.nist.gov/exp2x.asp?casno=7732185"
)
HEIGHT_SOURCE = (
    "Fryar, Gu, Afful, and Carroll, Anthropometric Reference Data for "
    "Children and Adults: United States, August 2021-August 2023, "
    "NCHS Vital and Health Statistics Series 3 Number 50, Table 7, "
    "https://www.cdc.gov/nchs/data/series/sr_03/sr03-050.pdf"
)

# NIST CCCBDB experimental equilibrium OH length, and the cartesian
# atom-atom distances listed on the same page.
WATER_OH_RE_ANGSTROM = 0.958
WATER_OH_CARTESIAN_ANGSTROM = 0.9578
WATER_HH_CARTESIAN_ANGSTROM = 1.5144

# CDC/NCHS Table 7 mean heights for adults age 20 and older.
MALE_HEIGHT_CM = 175.1
FEMALE_HEIGHT_CM = 161.2


class ScaleCheckError(ValueError):
    """The scale check cannot be completed."""


def _parse_ppm(text: str) -> tuple[int, int]:
    if not isinstance(text, str) or not text.strip():
        raise ScaleCheckError("image must be a PPM fixture")
    tokens = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            tokens.extend(line.split())
    if len(tokens) < 4 or tokens[0] != "P3":
        raise ScaleCheckError("image must be a P3 PPM fixture")
    try:
        width = int(tokens[1])
        height = int(tokens[2])
        maxval = int(tokens[3])
    except ValueError as exc:
        raise ScaleCheckError("image has a bad PPM header") from exc
    if width < 1 or height < 1:
        raise ScaleCheckError("image must have a positive size")
    if maxval != 255:
        raise ScaleCheckError("image must use maxval 255")
    values = tokens[4:]
    if len(values) != width * height * 3:
        raise ScaleCheckError("image pixel count does not match its size")
    try:
        numbers = [int(value) for value in values]
    except ValueError as exc:
        raise ScaleCheckError("image has a non-integer pixel") from exc
    if any(value < 0 or value > 255 for value in numbers):
        raise ScaleCheckError("image pixel values must be 0 to 255")
    return width, height


def _point(point, width: int, height: int, name: str) -> tuple[float, float]:
    if not isinstance(point, (list, tuple)) or len(point) != 2:
        raise ScaleCheckError(f"{name} must be an x, y pair")
    coords = []
    for value in point:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ScaleCheckError(f"{name} coordinates must be numbers")
        coords.append(float(value))
    x, y = coords
    if x < 0 or y < 0 or x > width - 1 or y > height - 1:
        raise ScaleCheckError(f"{name} is outside the fixture image")
    return x, y


def pixel_distance(ppm: str, start, end) -> float:
    """Return the Euclidean pixel distance between two fixture points."""
    width, height = _parse_ppm(ppm)
    x1, y1 = _point(start, width, height, "start")
    x2, y2 = _point(end, width, height, "end")
    return math.hypot(x2 - x1, y2 - y1)


def scaled_length(pixel_length: float, units_per_pixel: float) -> float:
    """Convert a pixel length with a stated scale."""
    if isinstance(pixel_length, bool) or not isinstance(pixel_length, (int, float)):
        raise ScaleCheckError("pixel length must be a number")
    if isinstance(units_per_pixel, bool) or not isinstance(
        units_per_pixel, (int, float)
    ):
        raise ScaleCheckError("scale must be a number")
    if pixel_length < 0 or units_per_pixel <= 0:
        raise ScaleCheckError("pixel length must be >= 0 and scale must be > 0")
    return float(pixel_length) * float(units_per_pixel)


def proportion_ok(length_a: float, length_b: float, expected_ratio: float) -> bool:
    """Return True when two lengths match an expected ratio within 1%."""
    for value, name in (
        (length_a, "length_a"),
        (length_b, "length_b"),
        (expected_ratio, "expected_ratio"),
    ):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ScaleCheckError(f"{name} must be a number")
        if value <= 0:
            raise ScaleCheckError(f"{name} must be > 0")
    measured = float(length_a) / float(length_b)
    return abs(measured - float(expected_ratio)) / float(expected_ratio) <= 0.01


def refuse_screen_capture() -> None:
    """Refuse capturing a real screen or changing a display."""
    raise ScaleCheckError(
        "capturing a real screen or changing a display waits for Ty; "
        "this helper uses fixture images only"
    )


def scale_check() -> dict:
    """Return a local F025 scale check. The wish stays unfinished."""
    water_ppm = (
        "P3\n11 1\n255\n"
        + " ".join(["255 255 255"] * 11)
        + "\n"
    )
    people_ppm = (
        "P3\n1 11\n255\n"
        + "\n".join(["200 160 120"] * 11)
        + "\n"
    )
    water_pixels = pixel_distance(water_ppm, (0, 0), (10, 0))
    water_length = scaled_length(water_pixels, WATER_OH_RE_ANGSTROM / 10.0)
    people_pixels = pixel_distance(people_ppm, (0, 0), (0, 10))
    people_length = scaled_length(people_pixels, MALE_HEIGHT_CM / 10.0)
    water_ratio = WATER_HH_CARTESIAN_ANGSTROM / WATER_OH_CARTESIAN_ANGSTROM
    height_ratio = MALE_HEIGHT_CM / FEMALE_HEIGHT_CM
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "scale_check",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "captures_screen": False,
        "changes_display": False,
        "scale_looks_right": False,
        "water_pixels": water_pixels,
        "water_length_angstrom": water_length,
        "people_pixels": people_pixels,
        "people_length_cm": people_length,
        "water_proportion_ok": proportion_ok(
            WATER_HH_CARTESIAN_ANGSTROM,
            WATER_OH_CARTESIAN_ANGSTROM,
            water_ratio,
        ),
        "height_proportion_ok": proportion_ok(
            MALE_HEIGHT_CM, FEMALE_HEIGHT_CM, height_ratio
        ),
        "sources": [PPM_SOURCE, WATER_SOURCE, HEIGHT_SOURCE],
        "limits": (
            "This helper measures fixture PPM images and video-frame "
            "stand-ins. It does not capture a screen, does not change a "
            "display, and does not claim that a real screen already "
            "shows correct scale. Real screen use waits for Ty."
        ),
        "note": (
            "F025 measures sizes on fixture images so scale and "
            "proportions can be checked. This is not a finished wish, "
            "and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F025 tool never does either."""
    return False
