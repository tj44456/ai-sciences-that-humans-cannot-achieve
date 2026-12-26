"""Pulmonary vascular resistance physiology calculator.

Classroom pulmonary-resistance arithmetic.

OpenStax Anatomy and Physiology 2e, section 20.2:

    Resistance = delta_P / blood_flow

Beachey, Respiratory Care Anatomy and Physiology, Chapter 6,
Pulmonary Blood Flow:

    PVR = (mean PAP - PCWP) / pulmonary_blood_flow

    PVR_dynes = 80 * PVR_wood

Des Jardins, Cardiopulmonary Anatomy and Physiology, Chapter 15:

    PVR_dynes = 80 * (PA - PCWP) / CO

Medscape, Cardiac Formulas:

    PVR = (mean PAP - mean PCWP) * 80 / CO

Klabunde, CV Pharmacology, Pulmonary Arterial Pressure:

    PAP = (CO * PVR) + PVP

    PVR = (PAP - PVP) / CO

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

# Beachey, Respiratory Care Anatomy and Physiology, Chapter 6.
# Checkable copy: Clinical Gate, Pulmonary Blood Flow.
# CO 5 L/min, mean PAP 14 mm Hg, PCWP 8 mm Hg.
# Published PVR 1.2 mm Hg/(L/min) = 96 dynes s cm^-5.
BEACHEY_CO_L_MIN = Fraction(5)
BEACHEY_MEAN_PAP_MM_HG = Fraction(14)
BEACHEY_PCWP_MM_HG = Fraction(8)
BEACHEY_PVR_WOOD = Fraction(12, 10)
BEACHEY_PVR_DYNES = Fraction(96)

# Des Jardins, Cardiopulmonary Anatomy and Physiology, 5th ed.,
# Chapter 15. PA 15 mm Hg, PCWP 5 mm Hg, CO 5 L/min.
# Published PVR 160 dynes s cm^-5.
# Table 15-2 published normal PVR 20-120 dynes s cm^-5.
DES_JARDINS_PA_MM_HG = Fraction(15)
DES_JARDINS_PCWP_MM_HG = Fraction(5)
DES_JARDINS_CO_L_MIN = Fraction(5)
DES_JARDINS_PVR_DYNES = Fraction(160)
DES_JARDINS_PVR_NORMAL_LOW_DYNES = Fraction(20)
DES_JARDINS_PVR_NORMAL_HIGH_DYNES = Fraction(120)

# Medscape, Cardiac Formulas.
# PVR = (mean PAP - mean PCWP) * 80 / CO.
# Published reference range 125-250 dynes.

# StatPearls, Physiology, Pulmonary Vascular Resistance.
# Ohm's-law model. Typical mean PAP 15 mm Hg, PCWP 5-6 mm Hg,
# CO 5-6 L/min. Published normal 0.25-1.6 Wood units and
# 37-250 dynes s cm^-5.
STATPEARLS_PVR_NORMAL_LOW_WOOD = Fraction(25, 100)
STATPEARLS_PVR_NORMAL_HIGH_WOOD = Fraction(16, 10)
STATPEARLS_PVR_NORMAL_LOW_DYNES = Fraction(37)
STATPEARLS_PVR_NORMAL_HIGH_DYNES = Fraction(250)

# Klabunde, CV Pharmacology. PAP = (CO * PVR) + PVP.
# Typical mean PAP about 15 mm Hg, PVP about 8 mm Hg.

# McGraw Hill Critical Care formulas.
# PVR = (MPAP - PAWP) / CO * 80. Published normal <250 dynes.

DYNES_PER_WOOD_UNIT = Fraction(80)


class PulmonaryVascularResistanceError(ValueError):
    """Input cannot be used for a pulmonary-vascular-resistance calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise PulmonaryVascularResistanceError(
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
            raise PulmonaryVascularResistanceError(
                f"{name} is not a valid fraction"
            ) from exc
    raise PulmonaryVascularResistanceError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise PulmonaryVascularResistanceError(f"{name} must be greater than 0")
    return value


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise PulmonaryVascularResistanceError(f"{name} must be 0 or greater")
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
        "dynes_formula": "PVR_dynes = 80 * Resistance_wood",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def pulmonary_vascular_resistance(
    mean_pap_mm_hg, cardiac_output_l_min, pcwp_mm_hg
) -> dict:
    """Return PVR = (mean PAP - PCWP) / CO, in Wood units and dynes."""
    mean_pap_mm_hg = _positive(
        _as_fraction(mean_pap_mm_hg, "mean_pap_mm_hg"), "mean_pap_mm_hg"
    )
    cardiac_output_l_min = _positive(
        _as_fraction(cardiac_output_l_min, "cardiac_output_l_min"),
        "cardiac_output_l_min",
    )
    pcwp_mm_hg = _non_negative(
        _as_fraction(pcwp_mm_hg, "pcwp_mm_hg"), "pcwp_mm_hg"
    )
    if mean_pap_mm_hg <= pcwp_mm_hg:
        raise PulmonaryVascularResistanceError(
            "mean_pap_mm_hg must be greater than pcwp_mm_hg"
        )
    delta_p = mean_pap_mm_hg - pcwp_mm_hg
    wood = delta_p / cardiac_output_l_min
    dynes = DYNES_PER_WOOD_UNIT * wood
    return {
        "pvr_wood_units": wood,
        "pvr_dynes": dynes,
        "mean_pap_mm_hg": mean_pap_mm_hg,
        "pcwp_mm_hg": pcwp_mm_hg,
        "cardiac_output_l_min": cardiac_output_l_min,
        "delta_p_mm_hg": delta_p,
        "formula": "PVR = (mean PAP - PCWP) / CO",
        "dynes_formula": "PVR_dynes = 80 * (mean PAP - PCWP) / CO",
        "klabunde_formula": "PAP = (CO * PVR) + PVP",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def pap_from_cardiac_output_pvr_and_pvp(
    cardiac_output_l_min, pvr_wood_units, pvp_mm_hg
) -> dict:
    """Return PAP = (CO * PVR) + PVP from the Klabunde identity."""
    cardiac_output_l_min = _positive(
        _as_fraction(cardiac_output_l_min, "cardiac_output_l_min"),
        "cardiac_output_l_min",
    )
    pvr_wood_units = _positive(
        _as_fraction(pvr_wood_units, "pvr_wood_units"), "pvr_wood_units"
    )
    pvp_mm_hg = _non_negative(
        _as_fraction(pvp_mm_hg, "pvp_mm_hg"), "pvp_mm_hg"
    )
    value = cardiac_output_l_min * pvr_wood_units + pvp_mm_hg
    return {
        "mean_pap_mm_hg": value,
        "cardiac_output_l_min": cardiac_output_l_min,
        "pvr_wood_units": pvr_wood_units,
        "pvp_mm_hg": pvp_mm_hg,
        "formula": "PAP = (CO * PVR) + PVP",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
