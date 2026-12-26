"""Cardiac-output physiology calculator.

Classroom cardiac physiology (OpenStax Anatomy and Physiology 2e,
section 19.4):

    SV = EDV - ESV

    CO = HR * SV

    ejection_fraction = SV / EDV

    cardiac_reserve = CO_max - CO_rest

Heart rate is in beats per minute. Volumes may be given in
millilitres. Cardiac output is returned in millilitres per minute
and in litres per minute. Ejection fraction is returned as a
fraction and as a percent.

Values use fractions.Fraction so textbook integer and decimal
inputs stay exact. Results are labelled "computed". On the
science evidence ladder that is at most simulated. This is
classroom physiology arithmetic for published textbook examples,
not a lab measurement, not medical advice, and it does not use
personal or biometric measurements. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax Anatomy and Physiology 2e, section 19.4.
# Resting HR 75 bpm, SV 70 mL = 0.070 L. Published mean CO
# 5.25 L/min. Exercise HR 150 bpm, SV 130 mL. Published CO
# approximately 19.5 L/min.
OPENSTAX_RESTING_HR_BPM = Fraction(75)
OPENSTAX_RESTING_SV_ML = Fraction(70)
OPENSTAX_RESTING_CO_L_MIN = Fraction(525, 100)
OPENSTAX_EXERCISE_HR_BPM = Fraction(150)
OPENSTAX_EXERCISE_SV_ML = Fraction(130)
OPENSTAX_EXERCISE_CO_L_MIN = Fraction(195, 10)

# Oregon State University OpenStax Anatomy and Physiology 2e,
# section 19.4. Typical EDV 120 mL, ESV 50 mL, SV 70 mL.
# Published ejection fraction 58 percent from 70/120.
OPENSTAX_EDV_ML = Fraction(120)
OPENSTAX_ESV_ML = Fraction(50)
OPENSTAX_EJECTION_FRACTION_PERCENT = Fraction(58)

# UC Berkeley Introduction to Bioengineering, chapter 2.
# Resting CO = 75 * 70 = 5250 mL/min = 5.25 L/min.
# Problem 2: EDV 130 mL, ESV 60 mL, SV 70 mL, EF 0.54 = 54 percent,
# HR 75 bpm, CO 5.25 L/min.
BERKELEY_RESTING_CO_ML_MIN = Fraction(5250)
BERKELEY_EDV_ML = Fraction(130)
BERKELEY_ESV_ML = Fraction(60)
BERKELEY_SV_ML = Fraction(70)
BERKELEY_EJECTION_FRACTION = Fraction(54, 100)
BERKELEY_HR_BPM = Fraction(75)

ML_PER_L = Fraction(1000)


class CardiacOutputError(ValueError):
    """Input cannot be used for a cardiac-output calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise CardiacOutputError(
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
            raise CardiacOutputError(f"{name} is not a valid fraction") from exc
    raise CardiacOutputError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise CardiacOutputError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise CardiacOutputError(f"{name} must be greater than 0")
    return value


def stroke_volume(edv_ml, esv_ml) -> dict:
    """Return SV = EDV - ESV, with volumes in millilitres."""
    edv_ml = _positive(_as_fraction(edv_ml, "edv_ml"), "edv_ml")
    esv_ml = _non_negative(_as_fraction(esv_ml, "esv_ml"), "esv_ml")
    if esv_ml > edv_ml:
        raise CardiacOutputError("esv_ml must be less than or equal to edv_ml")
    value = edv_ml - esv_ml
    return {
        "stroke_volume_ml": value,
        "edv_ml": edv_ml,
        "esv_ml": esv_ml,
        "formula": "SV = EDV - ESV",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def cardiac_output(heart_rate_bpm, stroke_volume_ml) -> dict:
    """Return CO = HR * SV.

    Stroke volume is in millilitres per beat. Cardiac output is
    returned in millilitres per minute and litres per minute.
    """
    heart_rate_bpm = _non_negative(
        _as_fraction(heart_rate_bpm, "heart_rate_bpm"), "heart_rate_bpm"
    )
    stroke_volume_ml = _non_negative(
        _as_fraction(stroke_volume_ml, "stroke_volume_ml"), "stroke_volume_ml"
    )
    co_ml_min = heart_rate_bpm * stroke_volume_ml
    co_l_min = co_ml_min / ML_PER_L
    return {
        "cardiac_output_ml_min": co_ml_min,
        "cardiac_output_l_min": co_l_min,
        "heart_rate_bpm": heart_rate_bpm,
        "stroke_volume_ml": stroke_volume_ml,
        "formula": "CO = HR * SV",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def ejection_fraction(stroke_volume_ml, edv_ml) -> dict:
    """Return ejection fraction = SV / EDV, as a fraction and a percent."""
    stroke_volume_ml = _non_negative(
        _as_fraction(stroke_volume_ml, "stroke_volume_ml"), "stroke_volume_ml"
    )
    edv_ml = _positive(_as_fraction(edv_ml, "edv_ml"), "edv_ml")
    if stroke_volume_ml > edv_ml:
        raise CardiacOutputError("stroke_volume_ml must be less than or equal to edv_ml")
    fraction = stroke_volume_ml / edv_ml
    percent = fraction * 100
    return {
        "ejection_fraction": fraction,
        "ejection_fraction_percent": percent,
        "stroke_volume_ml": stroke_volume_ml,
        "edv_ml": edv_ml,
        "formula": "ejection_fraction = SV / EDV",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def cardiac_reserve(co_max_l_min, co_rest_l_min) -> dict:
    """Return cardiac reserve = maximum CO - resting CO, in L/min."""
    co_max_l_min = _non_negative(
        _as_fraction(co_max_l_min, "co_max_l_min"), "co_max_l_min"
    )
    co_rest_l_min = _non_negative(
        _as_fraction(co_rest_l_min, "co_rest_l_min"), "co_rest_l_min"
    )
    if co_max_l_min < co_rest_l_min:
        raise CardiacOutputError("co_max_l_min must be at least co_rest_l_min")
    value = co_max_l_min - co_rest_l_min
    return {
        "cardiac_reserve_l_min": value,
        "co_max_l_min": co_max_l_min,
        "co_rest_l_min": co_rest_l_min,
        "formula": "cardiac_reserve = CO_max - CO_rest",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
