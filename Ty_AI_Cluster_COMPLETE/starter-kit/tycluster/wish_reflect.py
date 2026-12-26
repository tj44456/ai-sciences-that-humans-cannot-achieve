"""F029: a local reflection demo from a fixture 360-degree environment map.

This helper samples a fixture equirectangular map with the law of
reflection. It can show reflected directions from that fixture. It
does not capture real surroundings, does not change a display, and
does not claim that a screen can show what is physically behind real
objects. Privacy skips alignment with the surroundings map. Mock
output does not mark the wish done. This module does not change
tysbox.
"""
from __future__ import annotations

import math

WISH_ID = "F029"
WISH_TEXT = (
    "Screens show reflections in all directions so things behind "
    "objects can be seen, aligned with the real surroundings unless "
    "privacy is wanted."
)
PPM_SOURCE = (
    "Netpbm, PPM format specification, "
    "https://netpbm.sourceforge.net/doc/ppm.html"
)
REFLECTION_SOURCE = (
    "OpenStax, College Physics 2e, 25.2 The Law of Reflection, "
    "https://openstax.org/books/college-physics-2e/pages/25-2-the-law-of-reflection"
)
EQUIRECT_SOURCE = (
    "Wikipedia, Equirectangular projection, plate carree special case, "
    "https://en.wikipedia.org/wiki/Equirectangular_projection"
)
NIST_MAP_SOURCE = (
    "Sriram and Griffin, A Sampling-Agnostic Software Framework for "
    "Converting Between Texture Map Representations of Virtual "
    "Environments, J Res Natl Inst Stan 122:25 (2017), "
    "https://doi.org/10.6028/jres.122.025"
)
GREENE_SOURCE = (
    "Greene, Environment Mapping and Other Applications of World "
    "Projections, IEEE Computer Graphics and Applications, November 1986, "
    "https://doi.org/10.1109/MCG.1986.276658"
)

# OpenStax: the angle of reflection equals the angle of incidence.
PUBLISHED_INCIDENCE_DEG = 30.0

# Fixture 4 x 2 equirectangular map. Width is twice height.
# Equator row: behind-left red, front-left green, front-right blue,
# behind-right yellow.
FIXTURE_MAP = """P3
4 2
255
255 255 255  255 255 255  255 255 255  255 255 255
255 0 0  0 255 0  0 0 255  255 255 0
"""
BEHIND_COLOR = (255, 0, 0)
PRIVATE_COLOR = (0, 0, 0)


class ReflectionDemoError(ValueError):
    """The reflection demo cannot be completed."""


def _unit(vector, name: str) -> tuple[float, float, float]:
    if not isinstance(vector, (list, tuple)) or len(vector) != 3:
        raise ReflectionDemoError(f"{name} must be an x, y, z triple")
    values = []
    for item in vector:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ReflectionDemoError(f"{name} components must be numbers")
        values.append(float(item))
    length = math.sqrt(sum(item * item for item in values))
    if length == 0:
        raise ReflectionDemoError(f"{name} must not be the zero vector")
    return (values[0] / length, values[1] / length, values[2] / length)


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def reflect(incident, normal) -> tuple[float, float, float]:
    """Return the reflected direction. Angles follow the law of reflection."""
    incoming = _unit(incident, "incident")
    surface = _unit(normal, "normal")
    scale = 2.0 * _dot(incoming, surface)
    return (
        incoming[0] - scale * surface[0],
        incoming[1] - scale * surface[1],
        incoming[2] - scale * surface[2],
    )


def angle_from_normal_deg(direction, normal) -> float:
    """Return the angle in degrees between a direction and the surface normal."""
    unit_dir = _unit(direction, "direction")
    unit_normal = _unit(normal, "normal")
    cosine = max(-1.0, min(1.0, abs(_dot(unit_dir, unit_normal))))
    return math.degrees(math.acos(cosine))


def _parse_ppm(text: str) -> tuple[int, int, list[tuple[int, int, int]]]:
    if not isinstance(text, str) or not text.strip():
        raise ReflectionDemoError("environment map must be a PPM fixture")
    tokens = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            tokens.extend(line.split())
    if len(tokens) < 4 or tokens[0] != "P3":
        raise ReflectionDemoError("environment map must be a P3 PPM fixture")
    try:
        width = int(tokens[1])
        height = int(tokens[2])
        maxval = int(tokens[3])
    except ValueError as exc:
        raise ReflectionDemoError("environment map has a bad PPM header") from exc
    if width < 2 or height < 1 or width != 2 * height:
        raise ReflectionDemoError(
            "equirectangular fixture width must be twice its height"
        )
    if maxval != 255:
        raise ReflectionDemoError("environment map must use maxval 255")
    values = tokens[4:]
    if len(values) != width * height * 3:
        raise ReflectionDemoError("environment map pixel count does not match its size")
    try:
        numbers = [int(value) for value in values]
    except ValueError as exc:
        raise ReflectionDemoError("environment map has a non-integer pixel") from exc
    if any(value < 0 or value > 255 for value in numbers):
        raise ReflectionDemoError("environment map pixel values must be 0 to 255")
    pixels = []
    for index in range(0, len(numbers), 3):
        pixels.append((numbers[index], numbers[index + 1], numbers[index + 2]))
    return width, height, pixels


def direction_to_uv(direction) -> tuple[float, float]:
    """Map a direction onto equirectangular u, v in 0..1."""
    x, y, z = _unit(direction, "direction")
    longitude = math.atan2(x, z)
    latitude = math.asin(max(-1.0, min(1.0, y)))
    u = (longitude / (2.0 * math.pi)) + 0.5
    v = 0.5 - (latitude / math.pi)
    if u >= 1.0:
        u -= 1.0
    if u < 0.0:
        u += 1.0
    v = max(0.0, min(1.0, v))
    return u, v


def sample_map(ppm: str, direction, privacy: bool = False) -> tuple[int, int, int]:
    """Sample the fixture map, or a blank color when privacy is wanted."""
    if privacy:
        return PRIVATE_COLOR
    width, height, pixels = _parse_ppm(ppm)
    u, v = direction_to_uv(direction)
    column = min(width - 1, int(u * width))
    row = min(height - 1, int(v * height))
    return pixels[row * width + column]


def demo(privacy: bool = False) -> dict:
    """Return a local F029 reflection demo. The wish stays unfinished."""
    normal = (0.0, 1.0, 0.0)
    incident = (
        math.sin(math.radians(PUBLISHED_INCIDENCE_DEG)),
        -math.cos(math.radians(PUBLISHED_INCIDENCE_DEG)),
        0.0,
    )
    reflected = reflect(incident, normal)
    incidence = angle_from_normal_deg(incident, normal)
    reflection = angle_from_normal_deg(reflected, normal)
    behind = sample_map(FIXTURE_MAP, (0.0, 0.0, -1.0), privacy=privacy)
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "reflection_demo",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "changes_display": False,
        "captures_surroundings": False,
        "shows_behind_real_objects": False,
        "privacy": bool(privacy),
        "aligned_with_surroundings": not bool(privacy),
        "incidence_deg": incidence,
        "reflection_deg": reflection,
        "reflected": reflected,
        "behind_color": behind,
        "sources": [
            PPM_SOURCE,
            REFLECTION_SOURCE,
            EQUIRECT_SOURCE,
            NIST_MAP_SOURCE,
            GREENE_SOURCE,
        ],
        "limits": (
            "This demo samples a fixture 360-degree environment map. It "
            "does not capture real surroundings, does not change a "
            "display, and does not claim that a screen can show what is "
            "physically behind real objects. Privacy skips alignment "
            "with the surroundings map. Putting a reflection on a real "
            "screen waits for Ty."
        ),
        "note": (
            "F029 builds a local reflection demo from a fixture "
            "environment map. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def refuse_apply() -> None:
    """Refuse changing a real display or capturing real surroundings."""
    raise ReflectionDemoError(
        "changing a real display or capturing real surroundings waits "
        "for Ty; this demo changes nothing"
    )


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F029 tool never does either."""
    return False
