"""Mean arterial pressure physiology calculator.

Classroom arterial-pressure arithmetic (OpenStax Anatomy and
Physiology 2e, section 20.2):

    pulse_pressure = systolic_BP - diastolic_BP

    MAP = diastolic_BP + (systolic_BP - diastolic_BP) / 3

    MAP = diastolic_BP + pulse_pressure / 3

The equivalent weighted form from OpenStax Pharmacology for
Nurses, section 16.1:

    MAP = (2/3) * diastolic_BP + (1/3) * systolic_BP

Pressures are in millimetres of mercury. Values use
fractions.Fraction so textbook integer inputs stay exact.
Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom
physiology arithmetic for published textbook examples, not a
lab measurement, not medical advice, and it does not use
personal or biometric measurements. It does not design
proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax Anatomy and Physiology 2e, section 20.2.
# Typical adult reading 120/80 mm Hg. Published pulse pressure
# 40 mm Hg. Published MAP approximately 80 + (120 - 80) / 3,
# or 93.33.
OPENSTAX_SYSTOLIC_MM_HG = Fraction(120)
OPENSTAX_DIASTOLIC_MM_HG = Fraction(80)
OPENSTAX_PULSE_PRESSURE_MM_HG = Fraction(40)
OPENSTAX_MAP_MM_HG = Fraction(9333, 100)

# Oregon State University OpenStax Anatomy and Physiology 2e,
# section 20.2 critical-thinking answer. Blood pressure 130/85.
# Published pulse pressure 45 mm Hg. Published MAP
# 85 + 1/3 (45) = 100.
OREGON_SYSTOLIC_MM_HG = Fraction(130)
OREGON_DIASTOLIC_MM_HG = Fraction(85)
OREGON_PULSE_PRESSURE_MM_HG = Fraction(45)
OREGON_MAP_MM_HG = Fraction(100)

# UC Berkeley Introduction to Bioengineering, chapter 2.
# Pulse pressure 120 - 80 = 40 mmHg.
BERKELEY_SYSTOLIC_MM_HG = Fraction(120)
BERKELEY_DIASTOLIC_MM_HG = Fraction(80)
BERKELEY_PULSE_PRESSURE_MM_HG = Fraction(40)

# OpenStax Pharmacology for Nurses, section 16.1.
# MAP = (2/3) * diastolic + (1/3) * systolic.
PHARM_DIASTOLIC_WEIGHT = Fraction(2, 3)
PHARM_SYSTOLIC_WEIGHT = Fraction(1, 3)


class MeanArterialPressureError(ValueError):
    """Input cannot be used for a mean-arterial-pressure calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise MeanArterialPressureError(
            f"{name} must be an int, Fraction, or fraction string"
        )
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise MeanArterialPressureError(
                f"{name} is not a valid fraction"
            ) from exc
    raise MeanArterialPressureError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise MeanArterialPressureError(f"{name} must be greater than 0")
    return value


def _pressures(systolic_mm_hg, diastolic_mm_hg) -> tuple[Fraction, Fraction]:
    systolic = _positive(
        _as_fraction(systolic_mm_hg, "systolic_mm_hg"), "systolic_mm_hg"
    )
    diastolic = _positive(
        _as_fraction(diastolic_mm_hg, "diastolic_mm_hg"), "diastolic_mm_hg"
    )
    if systolic < diastolic:
        raise MeanArterialPressureError(
            "systolic_mm_hg must be greater than or equal to diastolic_mm_hg"
        )
    return systolic, diastolic


def pulse_pressure(systolic_mm_hg, diastolic_mm_hg) -> dict:
    """Return pulse pressure = systolic BP - diastolic BP, in mm Hg."""
    systolic, diastolic = _pressures(systolic_mm_hg, diastolic_mm_hg)
    value = systolic - diastolic
    return {
        "pulse_pressure_mm_hg": value,
        "systolic_mm_hg": systolic,
        "diastolic_mm_hg": diastolic,
        "formula": "pulse_pressure = systolic_BP - diastolic_BP",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def mean_arterial_pressure(systolic_mm_hg, diastolic_mm_hg) -> dict:
    """Return MAP = diastolic BP + (systolic BP - diastolic BP) / 3."""
    pulse = pulse_pressure(systolic_mm_hg, diastolic_mm_hg)
    value = pulse["diastolic_mm_hg"] + pulse["pulse_pressure_mm_hg"] / 3
    weighted = (
        PHARM_DIASTOLIC_WEIGHT * pulse["diastolic_mm_hg"]
        + PHARM_SYSTOLIC_WEIGHT * pulse["systolic_mm_hg"]
    )
    return {
        "mean_arterial_pressure_mm_hg": value,
        "weighted_mean_arterial_pressure_mm_hg": weighted,
        "pulse_pressure_mm_hg": pulse["pulse_pressure_mm_hg"],
        "systolic_mm_hg": pulse["systolic_mm_hg"],
        "diastolic_mm_hg": pulse["diastolic_mm_hg"],
        "formula": "MAP = diastolic_BP + (systolic_BP - diastolic_BP) / 3",
        "weighted_formula": "MAP = (2/3) * diastolic_BP + (1/3) * systolic_BP",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
