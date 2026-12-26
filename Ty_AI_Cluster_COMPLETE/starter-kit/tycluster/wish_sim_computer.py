"""F022: a design study of a simulated computer with fixture sensors.

This study places a small simulated computer in a 3D layout and reads
fixture microphone samples and fixture screen-light values. It does not
open a real microphone, does not change a display, and does not claim
that the simulation is a real high-end gaming computer. Mock output
does not mark the wish done. This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F022"
WISH_TEXT = (
    "Design a computer in a 3D environment that works like a real "
    "high-end gaming computer, sensing through microphones and "
    "screen light."
)
EDVAC_SOURCE = (
    "von Neumann, First Draft of a Report on the EDVAC, Moore School "
    "of Electrical Engineering, University of Pennsylvania, 30 June 1945, "
    "Godfrey typeset copy, https://web.mit.edu/STS.035/www/PDFs/edvac.pdf"
)
WAVE_SOURCE = (
    "Kabal, Wave File Specifications, McGill University MMSP Lab, "
    "27 September 2022, "
    "https://mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/WAVE.html"
)
BT709_SOURCE = (
    "ITU-R BT.709-6, Parameter values for the HDTV standards for "
    "production and international programme exchange, June 2015, "
    "https://www.itu.int/rec/R-REC-BT.709"
)
GLTF_SOURCE = (
    "Khronos Group, glTF 2.0 Specification, "
    "https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html"
)

# ITU-R BT.709-6 item 3.2 luminance coefficients.
BT709_Y_R = 0.2126
BT709_Y_G = 0.7152
BT709_Y_B = 0.0722

LAYOUT = (
    {"name": "case", "x": 0.0, "y": 0.0, "z": 0.0},
    {"name": "cpu", "x": 0.1, "y": 0.2, "z": 0.0},
    {"name": "gpu", "x": 0.3, "y": 0.2, "z": 0.0},
    {"name": "microphone", "x": 0.0, "y": 0.4, "z": 0.2},
    {"name": "screen", "x": 0.0, "y": 0.5, "z": 0.3},
)
PARTS = (
    "central arithmetic",
    "central control",
    "memory",
    "input",
    "output",
)


class SimComputerError(ValueError):
    """The simulated computer study cannot be completed."""


def _mic_level(samples: list) -> float:
    if not isinstance(samples, list) or not samples:
        raise SimComputerError("microphone fixture must be a non-empty list")
    total = 0.0
    for sample in samples:
        if isinstance(sample, bool) or not isinstance(sample, (int, float)):
            raise SimComputerError("microphone samples must be numbers")
        total += abs(float(sample))
    return total / len(samples)


def _screen_light(rgb) -> dict:
    if not isinstance(rgb, (list, tuple)) or len(rgb) != 3:
        raise SimComputerError("screen light must be three RGB values")
    channels = []
    for value in rgb:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise SimComputerError("screen light values must be numbers")
        number = float(value)
        if number < 0 or number > 255:
            raise SimComputerError("screen light values must be 0 to 255")
        channels.append(number / 255.0)
    red, green, blue = channels
    luminance = BT709_Y_R * red + BT709_Y_G * green + BT709_Y_B * blue
    return {
        "red": rgb[0],
        "green": rgb[1],
        "blue": rgb[2],
        "luminance": luminance,
    }


def simulate(mic_samples: list, screen_rgb) -> dict:
    """Read fixture sensors. This does not open a microphone or change a screen."""
    mic_level = _mic_level(mic_samples)
    light = _screen_light(screen_rgb)
    return {
        "wish_id": WISH_ID,
        "layout": [dict(node) for node in LAYOUT],
        "parts": list(PARTS),
        "mic_level": mic_level,
        "screen_light": light,
        "opens_microphone": False,
        "changes_display": False,
        "real_gaming_computer": False,
        "done": False,
    }


def refuse_real_sensors() -> None:
    """Refuse opening a real microphone or changing a real display."""
    raise SimComputerError(
        "opening a real microphone or changing a real display waits for Ty; "
        "this study uses fixture sensors only"
    )


def design_study() -> dict:
    """Return a cited F022 design study. The wish stays unfinished."""
    fixture = simulate([0, 1000, -1000, 500], (0, 255, 0))
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "design_study",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "established": (
            "von Neumann's 1945 EDVAC draft divides a stored-program "
            "computer into central arithmetic, central control, memory, "
            "input, and output. WAVE PCM stores microphone-like samples "
            "as numbers. ITU-R BT.709-6 gives the luminance formula "
            "Y = 0.2126 R + 0.7152 G + 0.0722 B. glTF 2.0 describes a "
            "3D scene as nodes with positions."
        ),
        "simulation": fixture,
        "open_question": (
            "Whether a later simulated computer can match a real "
            "high-end gaming computer, including live microphones and "
            "screen light on tysbox, stays an open question. Real sensor "
            "use waits for Ty."
        ),
        "speculation": (
            "A claim that this kit has already built a computer in a 3D "
            "environment that works like a real high-end gaming computer "
            "is speculative and is not treated as established."
        ),
        "limits": (
            "This study places a simulated computer in a 3D layout and "
            "reads fixture microphone samples and fixture screen light. "
            "It does not open a real microphone, does not change a "
            "display, and does not claim that the simulation is a real "
            "high-end gaming computer."
        ),
        "sources": [
            EDVAC_SOURCE,
            WAVE_SOURCE,
            BT709_SOURCE,
            GLTF_SOURCE,
        ],
        "note": (
            "F022 records a design study of a simulated computer with "
            "fixture microphone and screen-light input. This is not a "
            "finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F022 tool never does either."""
    return False
