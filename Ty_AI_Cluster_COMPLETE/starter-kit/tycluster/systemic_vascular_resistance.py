"""Systemic vascular resistance physiology calculator.

Classroom vascular-resistance arithmetic.

OpenStax Anatomy and Physiology 2e, section 20.2:

    Resistance = delta_P / blood_flow

OpenStax Pharmacology for Nurses, section 16.2:

    MAP = cardiac_output * systemic_vascular_resistance

    SVR = MAP / cardiac_output

Klabunde, CV Physiology, Systemic Vascular Resistance:

    SVR = (MAP - CVP) / CO

    SVR ~= MAP / CO    when CVP is near 0 mm Hg

NursingCenter and Medscape cardiac formulas convert Wood
units (mm Hg per L/min) to dynes s cm^-5:

    SVR_dynes = 80 * (MAP - CVP) / CO

Pressures are in millimetres of mercury. Cardiac output is
in litres per minute. Values use fractions.Fraction so
textbook inputs stay exact. Results are labelled "computed".
On the science evidence ladder that is at most simulated.
This is classroom physiology arithmetic for published
textbook examples, not a lab measurement, not medical
advice, and it does not use personal or biometric
measurements. It does not design proteins, molecules,
pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax Anatomy and Physiology 2e, section 20.2.
# Resistance = delta_P / blood_flow.
# Typical MAP approximation for 120/80 is 93.33 mm Hg.
OPENSTAX_MAP_MM_HG = Fraction(9333, 100)

# OpenStax Anatomy and Physiology 2e, section 19.4.
# Resting cardiac output 5.25 L/min.
OPENSTAX_CO_L_MIN = Fraction(525, 100)

# OpenStax Pharmacology for Nurses, section 16.2.
# MAP = CO * SVR, so SVR = MAP / CO.

# Klabunde, CV Physiology. SVR = (MAP - CVP) / CO.
# Simplified form SVR ~= MAP / CO when CVP is near 0.

# NursingCenter, Systemic Vascular Resistance.
# MAP 68 mm Hg, CVP 12 mm Hg, CO 4.3 L/min.
# Published SVR 1042 dynes/sec/cm^-5.
# Formula: 80 * (MAP - CVP) / CO.
NURSINGCENTER_MAP_MM_HG = Fraction(68)
NURSINGCENTER_CVP_MM_HG = Fraction(12)
NURSINGCENTER_CO_L_MIN = Fraction(43, 10)
NURSINGCENTER_SVR_DYNES = Fraction(1042)

# Medscape, Cardiac Formulas.
# SVR = (MAP - mean right atrial pressure) * 80 / CO.
# Right atrial pressure is interchangeable with CVP in
# OpenStax Medical-Surgical Nursing, section 35.2.

# OpenStax Medical-Surgical Nursing, section 35.2, Table 35.2.
# Published normal SVR range 800-1200 dynes/sec/cm^-5.
OPENSTAX_SVR_NORMAL_LOW_DYNES = Fraction(800)
OPENSTAX_SVR_NORMAL_HIGH_DYNES = Fraction(1200)

DYNES_PER_WOOD_UNIT = Fraction(80)


class SystemicVascularResistanceError(ValueError):
    """Input cannot be used for a systemic-vascular-resistance calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise SystemicVascularResistanceError(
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
            raise SystemicVascularResistanceError(
                f"{name} is not a valid fraction"
            ) from exc
    raise SystemicVascularResistanceError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise SystemicVascularResistanceError(f"{name} must be greater than 0")
    return value


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise SystemicVascularResistanceError(f"{name} must be 0 or greater")
    return value


def vascular_resistance(delta_p_mm_hg, blood_flow_l_min) -> dict:
    """Return Resistance = delta_P / blood_flow, in Wood units."""
    delta_p = _positive(
        _as_fraction(delta_p_mm_hg, "delta_p_mm_hg"), "delta_p_mm_hg"
    )
    flow = _positive(
        _as_fraction(blood_flow_l_min, "blood_flow_l_min"), "blood_flow_l_min"
    )
    wood = delta_p / flow
    return {
        "resistance_wood_units": wood,
        "resistance_dynes": wood * DYNES_PER_WOOD_UNIT,
        "delta_p_mm_hg": delta_p,
        "blood_flow_l_min": flow,
        "formula": "Resistance = delta_P / blood_flow",
        "dynes_formula": "SVR_dynes = 80 * Resistance_wood",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def systemic_vascular_resistance(
    map_mm_hg, cardiac_output_l_min, cvp_mm_hg=0
) -> dict:
    """Return SVR = (MAP - CVP) / CO, in Wood units and dynes.

    CVP defaults to 0, matching the Klabunde simplified form
    SVR ~= MAP / CO and the OpenStax Pharmacology form
    SVR = MAP / CO.
    """
    map_mm_hg = _positive(_as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg")
    cardiac_output_l_min = _positive(
        _as_fraction(cardiac_output_l_min, "cardiac_output_l_min"),
        "cardiac_output_l_min",
    )
    cvp_mm_hg = _non_negative(
        _as_fraction(cvp_mm_hg, "cvp_mm_hg"), "cvp_mm_hg"
    )
    if map_mm_hg <= cvp_mm_hg:
        raise SystemicVascularResistanceError(
            "map_mm_hg must be greater than cvp_mm_hg"
        )
    delta_p = map_mm_hg - cvp_mm_hg
    wood = delta_p / cardiac_output_l_min
    dynes = DYNES_PER_WOOD_UNIT * wood
    simplified = map_mm_hg / cardiac_output_l_min
    return {
        "svr_wood_units": wood,
        "svr_dynes": dynes,
        "simplified_svr_wood_units": simplified,
        "map_mm_hg": map_mm_hg,
        "cvp_mm_hg": cvp_mm_hg,
        "cardiac_output_l_min": cardiac_output_l_min,
        "delta_p_mm_hg": delta_p,
        "formula": "SVR = (MAP - CVP) / CO",
        "simplified_formula": "SVR ~= MAP / CO",
        "dynes_formula": "SVR_dynes = 80 * (MAP - CVP) / CO",
        "openstax_formula": "MAP = cardiac_output * systemic_vascular_resistance",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def map_from_cardiac_output_and_svr(cardiac_output_l_min, svr_wood_units) -> dict:
    """Return MAP = CO * SVR from the OpenStax Pharmacology identity."""
    cardiac_output_l_min = _positive(
        _as_fraction(cardiac_output_l_min, "cardiac_output_l_min"),
        "cardiac_output_l_min",
    )
    svr_wood_units = _positive(
        _as_fraction(svr_wood_units, "svr_wood_units"), "svr_wood_units"
    )
    value = cardiac_output_l_min * svr_wood_units
    return {
        "map_mm_hg": value,
        "cardiac_output_l_min": cardiac_output_l_min,
        "svr_wood_units": svr_wood_units,
        "formula": "MAP = cardiac_output * systemic_vascular_resistance",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
