"""Systemic-vascular-resistance-index physiology calculator.

Classroom systemic-vascular-resistance-index arithmetic.

BD, Normal Hemodynamic Parameters and Laboratory Values:

    SVRI = [(MAP - RAP) / CI] x 80

McGee, Quick Guide to Cardiopulmonary Care, 5th edition:

    SVRI = MAP-RAP x 80 / CI

LiDCO, Normal Hemodynamic Parameters:

    SVRI = 80 x (MAP - RAP) / CI

Deranged Physiology, derived values from cardiac output
measurement devices:

    SVRI = 80 x (MAP - CVP) / CI

Am J Cardiovasc Dis, right heart catheterization review:

    SVRI = 80 x (MAP - RAP) / CI

Yale School of Medicine PICU hemodynamic table:

    SVRI = [(MAP - CVP)(80)] / CI

Pressures are in millimetres of mercury. Cardiac index is
in litres per minute per square metre. Systemic vascular
resistance index is returned in dynes seconds per
centimetre to the fifth per square metre, and in Wood
units times square metre. Values use fractions.Fraction
so textbook integer and decimal inputs stay exact.
Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom
physiology arithmetic for published textbook
mean-arterial-pressure, right-atrial-pressure, and
cardiac-index examples, not a lab measurement, not
medical advice, and it does not use personal or
biometric measurements. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# SVRI = [(MAP - RAP)/CI] x 80. Published normal range
# 1970-2390 dynes/sec/cm^-5/m^2.
BD_SVRI_NORMAL_LOW = Fraction(1970)
BD_SVRI_NORMAL_HIGH = Fraction(2390)

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# SVRI = MAP-RAP x 80 / CI. Published normal range
# 1970-2390 dynes/sec/cm^-5/m^2.
EDWARDS_SVRI_NORMAL_LOW = Fraction(1970)
EDWARDS_SVRI_NORMAL_HIGH = Fraction(2390)

# LiDCO, Normal Hemodynamic Parameters.
# SVRI = 80 x (MAP - RAP)/CI. Published normal range
# 1970-2390 dynes sec/cm^5/m^2.
LIDCO_SVRI_NORMAL_LOW = Fraction(1970)
LIDCO_SVRI_NORMAL_HIGH = Fraction(2390)

# Deranged Physiology. SVRI = 80 x (MAP - CVP) / CI.
# Published normal range 1970-2390 dynes.sec.cm^-5.m^2.
DERANGED_SVRI_NORMAL_LOW = Fraction(1970)
DERANGED_SVRI_NORMAL_HIGH = Fraction(2390)

# Am J Cardiovasc Dis, right heart catheterization review.
# SVRI = 80 x (MAP-RAP)/CI. Published normal range
# 1970-2390 dynes sec/cm^5/m^2.
PMC_SVRI_NORMAL_LOW = Fraction(1970)
PMC_SVRI_NORMAL_HIGH = Fraction(2390)

# Yale School of Medicine PICU hemodynamic table.
# SVRI = [(MAP-CVP)(80)]/CI. Published adult range
# 1500-2400.
YALE_SVRI_NORMAL_LOW = Fraction(1500)
YALE_SVRI_NORMAL_HIGH = Fraction(2400)

# NeoCardio Lab, Physiology Definitions.
# Published MAP 30 mm Hg, RAP 5 mm Hg, CI 3.5 L/min/m^2.
# Published SVRI (30-5)/3.5 x 80 ~= 571 dyn s cm^-5 m^2
# and ~= 7 Wood Units m^2.
NEOCARDIO_MAP_MM_HG = Fraction(30)
NEOCARDIO_RAP_MM_HG = Fraction(5)
NEOCARDIO_CI_L_MIN_M2 = Fraction(35, 10)
NEOCARDIO_SVRI_DYNES = Fraction(571)
NEOCARDIO_SVRI_WOOD = Fraction(7)

# ICU Room / icupearls.org archive, 12 October 2007.
# Published MAP 80 mm Hg, CVP 10 mm Hg, CI 4.0 L/min/m^2.
# Published SVRI (80-10)/4 x 80 = 1400.
ICUROOM_MAP_MM_HG = Fraction(80)
ICUROOM_CVP_MM_HG = Fraction(10)
ICUROOM_CI_L_MIN_M2 = Fraction(4)
ICUROOM_SVRI_DYNES = Fraction(1400)

# CalcEngines, Systemic Vascular Resistance calculator.
# Published MAP 85 mm Hg, CVP 6 mm Hg, CO 5.5 L/min,
# BSA 1.9 m^2. Published CI 2.89 L/min/m^2, published
# SVR 1149 dyn s cm^-5, and published SVRI 2183
# dyn s cm^-5 m^2, also 1149 x 1.9.
CALCENGINES_MAP_MM_HG = Fraction(85)
CALCENGINES_CVP_MM_HG = Fraction(6)
CALCENGINES_CO_L_MIN = Fraction(55, 10)
CALCENGINES_BSA_M2 = Fraction(19, 10)
CALCENGINES_CI = Fraction(289, 100)
CALCENGINES_SVR_DYNES = Fraction(1149)
CALCENGINES_SVRI_DYNES = Fraction(2183)

DYNES_PER_WOOD_UNIT = Fraction(80)


class SystemicVascularResistanceIndexError(ValueError):
    """Input cannot be used for an SVRI calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise SystemicVascularResistanceIndexError(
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
            raise SystemicVascularResistanceIndexError(
                f"{name} is not a valid fraction"
            ) from exc
    raise SystemicVascularResistanceIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise SystemicVascularResistanceIndexError(
            f"{name} must be 0 or greater"
        )
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise SystemicVascularResistanceIndexError(
            f"{name} must be greater than 0"
        )
    return value


def systemic_vascular_resistance_index(
    map_mm_hg, cardiac_index_l_min_m2, rap_mm_hg=0
) -> dict:
    """Return SVRI = 80 * (MAP - RAP) / CI.

    RAP defaults to 0, matching the simplified form
    SVRI ~= 80 * MAP / CI when RAP is near 0 mm Hg.
    """
    map_mm_hg = _positive(_as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg")
    cardiac_index_l_min_m2 = _positive(
        _as_fraction(cardiac_index_l_min_m2, "cardiac_index_l_min_m2"),
        "cardiac_index_l_min_m2",
    )
    rap_mm_hg = _non_negative(
        _as_fraction(rap_mm_hg, "rap_mm_hg"), "rap_mm_hg"
    )
    if map_mm_hg <= rap_mm_hg:
        raise SystemicVascularResistanceIndexError(
            "map_mm_hg must be greater than rap_mm_hg"
        )
    delta_p = map_mm_hg - rap_mm_hg
    wood = delta_p / cardiac_index_l_min_m2
    dynes = DYNES_PER_WOOD_UNIT * wood
    return {
        "svri_dynes_m2": dynes,
        "svri_wood_units_m2": wood,
        "map_mm_hg": map_mm_hg,
        "rap_mm_hg": rap_mm_hg,
        "cardiac_index_l_min_m2": cardiac_index_l_min_m2,
        "delta_p_mm_hg": delta_p,
        "formula": "SVRI = 80 * (MAP - RAP) / CI",
        "wood_formula": "SVRI_wood = (MAP - RAP) / CI",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def systemic_vascular_resistance_index_from_svr(
    svr_dynes, bsa_m2
) -> dict:
    """Return SVRI = SVR * BSA from the indexed identity."""
    svr_dynes = _non_negative(
        _as_fraction(svr_dynes, "svr_dynes"), "svr_dynes"
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = svr_dynes * bsa_m2
    return {
        "svri_dynes_m2": value,
        "svr_dynes": svr_dynes,
        "bsa_m2": bsa_m2,
        "formula": "SVRI = SVR * BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def cardiac_index_from_svri(
    map_mm_hg, svri_dynes_m2, rap_mm_hg=0
) -> dict:
    """Return CI = 80 * (MAP - RAP) / SVRI from the SVRI identity."""
    map_mm_hg = _positive(_as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg")
    svri_dynes_m2 = _positive(
        _as_fraction(svri_dynes_m2, "svri_dynes_m2"), "svri_dynes_m2"
    )
    rap_mm_hg = _non_negative(
        _as_fraction(rap_mm_hg, "rap_mm_hg"), "rap_mm_hg"
    )
    if map_mm_hg <= rap_mm_hg:
        raise SystemicVascularResistanceIndexError(
            "map_mm_hg must be greater than rap_mm_hg"
        )
    value = DYNES_PER_WOOD_UNIT * (map_mm_hg - rap_mm_hg) / svri_dynes_m2
    return {
        "cardiac_index_l_min_m2": value,
        "map_mm_hg": map_mm_hg,
        "rap_mm_hg": rap_mm_hg,
        "svri_dynes_m2": svri_dynes_m2,
        "formula": "CI = 80 * (MAP - RAP) / SVRI",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
