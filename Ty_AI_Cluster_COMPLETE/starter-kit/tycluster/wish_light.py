"""F004: a cited research note on wavelength, frequency, and HDR light.

The Light_Reflection_Simulator file is not in this repository, so this note
does not claim to have studied that file. Wavelength and frequency use the
exact SI speed of light. HDR facts come from ITU-R BT.2100-3. Claims stay
on the evidence ladder and are never marked proven. Mock output does not
mark the wish done. This module does not change tysbox.
"""
from __future__ import annotations

from fractions import Fraction

WISH_ID = "F004"
WISH_TEXT = (
    "Study the HDR and light parts of the Light_Reflection_Simulator file, "
    "with the wavelength-frequency formula."
)
# SI defining constant. NIST CODATA 2022 lists this value as exact.
SPEED_OF_LIGHT_M_S = 299_792_458
NIST_SOURCE = (
    "NIST CODATA, speed of light in vacuum, 299792458 m/s exact, "
    "https://physics.nist.gov/cuu/Constants/Value/c.html"
)
ITU_SOURCE = (
    "Recommendation ITU-R BT.2100-3 (02/2025), Image parameter values for "
    "high dynamic range television, https://www.itu.int/rec/R-REC-BT.2100-3-202502-I/en"
)
SIMULATOR_NOTE = (
    "The Light_Reflection_Simulator file is not present in this repository, "
    "so this note does not quote or study that file."
)


class LightError(ValueError):
    """The light calculation or research note cannot be completed."""


def _positive_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise LightError(f"{name} refuses binary floating point")
    try:
        number = Fraction(value)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise LightError(f"{name} does not parse: {value}") from exc
    if number <= 0:
        raise LightError(f"{name} must be positive")
    return number


def frequency_hz(wavelength_m) -> dict:
    """Return frequency from wavelength with f = c / lambda."""
    wavelength = _positive_fraction(wavelength_m, "wavelength")
    frequency = Fraction(SPEED_OF_LIGHT_M_S) / wavelength
    return {
        "wish_id": WISH_ID,
        "wavelength_m": str(wavelength),
        "frequency_hz": str(frequency),
        "speed_of_light_m_s": SPEED_OF_LIGHT_M_S,
        "formula": "frequency = speed of light / wavelength",
        "done": False,
        "mock_output_accepted": False,
        "source": NIST_SOURCE,
    }


def wavelength_m(frequency_hz_value) -> dict:
    """Return wavelength from frequency with lambda = c / f."""
    frequency = _positive_fraction(frequency_hz_value, "frequency")
    wavelength = Fraction(SPEED_OF_LIGHT_M_S) / frequency
    return {
        "wish_id": WISH_ID,
        "frequency_hz": str(frequency),
        "wavelength_m": str(wavelength),
        "speed_of_light_m_s": SPEED_OF_LIGHT_M_S,
        "formula": "wavelength = speed of light / frequency",
        "done": False,
        "mock_output_accepted": False,
        "source": NIST_SOURCE,
    }


def research_note() -> dict:
    """Return a cited F004 research note. The wish stays unfinished."""
    # 630 nm is the informative red-primary wavelength in ITU-R BT.2100-3.
    red = frequency_hz(Fraction(630, 1_000_000_000))
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "simulator_file_present": False,
        "simulator_note": SIMULATOR_NOTE,
        "established": (
            "In vacuum, wavelength times frequency equals the speed of light. "
            "NIST lists the speed of light in vacuum as 299792458 m/s exact. "
            "ITU-R BT.2100-3 specifies HDR-TV image parameters using PQ and HLG, "
            "and lists an informative red primary of monochromatic 630 nm."
        ),
        "open_question": (
            "This repository does not contain the Light_Reflection_Simulator "
            "file, so the HDR and light parts of that file stay unchecked."
        ),
        "speculation": (
            "A later desk simulation of reflection is speculative until it is "
            "checked against cited optics and the missing simulator file."
        ),
        "example_630_nm": red,
        "sources": [NIST_SOURCE, ITU_SOURCE],
        "note": (
            "F004 records a cited research note on wavelength, frequency, and "
            "HDR light. This is not a finished wish, and mock output does not "
            "make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F004 tool never does either."""
    return False
