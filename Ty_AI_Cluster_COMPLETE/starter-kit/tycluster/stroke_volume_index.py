"""Stroke-volume-index physiology calculator.

Classroom stroke-volume-index arithmetic.

McGee, Quick Guide to Cardiopulmonary Care, 5th edition:

    Stroke Volume Index (SVI) = SV/BSA

BD, Normal Hemodynamic Parameters and Laboratory Values:

    Stroke Volume Index (SVI) SV/BSA

Yale School of Medicine PICU hemodynamic table:

    SVI = SV/BSA

Sramek, Hemodynamic Management:

    SI = SV / BSA

Edwards table, Deranged Physiology, and Am J Cardiovasc Dis
right-heart-catheterization review:

    SVI = CI/HR x 1000

Stroke volume is in millilitres per beat. Body surface area is
in square metres. Stroke volume index is returned in millilitres
per beat per square metre. Values use fractions.Fraction so
textbook integer and decimal inputs stay exact. Results are
labelled "computed". On the science evidence ladder that is
at most simulated. This is classroom physiology arithmetic
for published textbook stroke-volume and body-surface-area
examples, not a lab measurement, not medical advice, and it
does not use personal or biometric measurements. It does not
design proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# SVI = SV/BSA. Published normal range 33 to 47 mL/m^2/beat.
# Table also publishes SVI = CI/HR x 1000.
EDWARDS_SVI_NORMAL_LOW = Fraction(33)
EDWARDS_SVI_NORMAL_HIGH = Fraction(47)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# SVI = SV/BSA. Published normal range 33-47 mL/m^2/beat.
BD_SVI_NORMAL_LOW = Fraction(33)
BD_SVI_NORMAL_HIGH = Fraction(47)

# Yale School of Medicine PICU hemodynamic table.
# SVI = SV/BSA. Published adult range 30-65 mL/beat/m^2.
YALE_SVI_NORMAL_LOW = Fraction(30)
YALE_SVI_NORMAL_HIGH = Fraction(65)

# Sramek, Hemodynamic Management.
# SI = SV / BSA. Published normal range 35 to 65 mL/beat/m^2.
SRAMEK_SI_NORMAL_LOW = Fraction(35)
SRAMEK_SI_NORMAL_HIGH = Fraction(65)

# Smith, USCOM - What the numbers mean.
# Published stroke volume 95 mL and BSA 1.64 m^2 give
# published SVI 95/1.64 = 58 mL/m^2.
USCOM_SV_ML = Fraction(95)
USCOM_BSA_M2 = Fraction(164, 100)
USCOM_SVI = Fraction(58)

# Classroom hemodynamic calculation published in respiratory-care
# course reviews. CO 4.5 L/min, HR 110 beats/min, BSA 1.3 m^2.
# Published SV 41 mL and SI 31.5 mL/m^2.
CLASSROOM_CO_L_MIN = Fraction(45, 10)
CLASSROOM_HR_BPM = Fraction(110)
CLASSROOM_BSA_M2 = Fraction(13, 10)
CLASSROOM_SV_ML = Fraction(41)
CLASSROOM_SI = Fraction(315, 10)

# Second classroom item. CO 3.7 L/min, HR 90 beats/min,
# BSA 1.7 m^2. Published stroke index 24 mL/m^2.
CLASSROOM_SECOND_CO_L_MIN = Fraction(37, 10)
CLASSROOM_SECOND_HR_BPM = Fraction(90)
CLASSROOM_SECOND_BSA_M2 = Fraction(17, 10)
CLASSROOM_SECOND_SI = Fraction(24)

# UT Health San Antonio, Left and Right Ventricular Systolic
# Function. Published SV 46 mL and BSA 1.62 m^2. The chapter
# publishes CI, not SVI. The identity SVI = SV/BSA still uses
# those published inputs.
UTHSCSA_SV_ML = Fraction(46)
UTHSCSA_BSA_M2 = Fraction(162, 100)
UTHSCSA_CI = Fraction(250, 100)
UTHSCSA_HR_BPM = Fraction(88)

# Am J Cardiovasc Dis, right heart catheterization review.
# SVI = CI/HR x 1000. Published normal range 33-47.
PMC_SVI_NORMAL_LOW = Fraction(33)
PMC_SVI_NORMAL_HIGH = Fraction(47)


class StrokeVolumeIndexError(ValueError):
    """Input cannot be used for a stroke-volume-index calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise StrokeVolumeIndexError(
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
            raise StrokeVolumeIndexError(
                f"{name} is not a valid fraction"
            ) from exc
    raise StrokeVolumeIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise StrokeVolumeIndexError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise StrokeVolumeIndexError(f"{name} must be greater than 0")
    return value


def stroke_volume_index(stroke_volume_ml, bsa_m2) -> dict:
    """Return SVI = SV / BSA, in mL/beat/m^2."""
    stroke_volume_ml = _non_negative(
        _as_fraction(stroke_volume_ml, "stroke_volume_ml"),
        "stroke_volume_ml",
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = stroke_volume_ml / bsa_m2
    return {
        "stroke_volume_index_ml_beat_m2": value,
        "stroke_volume_ml": stroke_volume_ml,
        "bsa_m2": bsa_m2,
        "formula": "SVI = SV / BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stroke_volume_from_index(stroke_volume_index_ml_beat_m2, bsa_m2) -> dict:
    """Return SV = SVI * BSA from the stroke-volume-index identity."""
    stroke_volume_index_ml_beat_m2 = _non_negative(
        _as_fraction(
            stroke_volume_index_ml_beat_m2,
            "stroke_volume_index_ml_beat_m2",
        ),
        "stroke_volume_index_ml_beat_m2",
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = stroke_volume_index_ml_beat_m2 * bsa_m2
    return {
        "stroke_volume_ml": value,
        "stroke_volume_index_ml_beat_m2": stroke_volume_index_ml_beat_m2,
        "bsa_m2": bsa_m2,
        "formula": "SV = SVI * BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stroke_volume_index_from_cardiac_index(
    cardiac_index_l_min_m2, heart_rate_bpm
) -> dict:
    """Return SVI = CI * 1000 / HR, in mL/beat/m^2."""
    cardiac_index_l_min_m2 = _non_negative(
        _as_fraction(cardiac_index_l_min_m2, "cardiac_index_l_min_m2"),
        "cardiac_index_l_min_m2",
    )
    heart_rate_bpm = _positive(
        _as_fraction(heart_rate_bpm, "heart_rate_bpm"), "heart_rate_bpm"
    )
    value = cardiac_index_l_min_m2 * 1000 / heart_rate_bpm
    return {
        "stroke_volume_index_ml_beat_m2": value,
        "cardiac_index_l_min_m2": cardiac_index_l_min_m2,
        "heart_rate_bpm": heart_rate_bpm,
        "formula": "SVI = CI * 1000 / HR",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
