"""Pulmonary-vascular-resistance-index physiology calculator.

Classroom pulmonary-vascular-resistance-index arithmetic.

BD, Normal Hemodynamic Parameters and Laboratory Values:

    PVRI = [(MPAP - PAOP) / CI] x 80

McGee, Quick Guide to Cardiopulmonary Care, 5th edition:

    PVRI = MPAP-PAOP x 80 / CI

LiDCO, Normal Hemodynamic Parameters:

    PVRI = 80 x (MPAP - PAWP) / CI

Deranged Physiology, derived values from cardiac output
measurement devices:

    PVRI = 80 x (MPAP - PAWP) / CI

Am J Cardiovasc Dis, right heart catheterization review:

    PVRI = 80 x (MPAP-PCWP) / CI

Yale School of Medicine PICU hemodynamic table:

    PVRI = [(PAP-PAOP)(80)] / CI

Pressures are in millimetres of mercury. Cardiac index is
in litres per minute per square metre. Pulmonary vascular
resistance index is returned in dynes seconds per
centimetre to the fifth times square metre, and in Wood
units times square metre. Values use fractions.Fraction
so textbook integer and decimal inputs stay exact.
Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom
physiology arithmetic for published textbook
mean-pulmonary-artery-pressure, wedge-pressure, and
cardiac-index examples, not a lab measurement, not
medical advice, and it does not use personal or
biometric measurements. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# PVRI = [(MPAP - PAOP)/CI] x 80. Published normal range
# 255-285 dynes/sec/cm^-5/m^2.
BD_PVRI_NORMAL_LOW = Fraction(255)
BD_PVRI_NORMAL_HIGH = Fraction(285)

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# PVRI = MPAP-PAOP x 80 / CI. Published normal range
# 255-285 dynes/sec/cm^-5/m^2.
EDWARDS_PVRI_NORMAL_LOW = Fraction(255)
EDWARDS_PVRI_NORMAL_HIGH = Fraction(285)

# LiDCO, Normal Hemodynamic Parameters.
# PVRI = 80 x (MPAP - PAWP)/CI. Published normal range
# 255-285 dynes sec/cm^5/m^2.
LIDCO_PVRI_NORMAL_LOW = Fraction(255)
LIDCO_PVRI_NORMAL_HIGH = Fraction(285)

# Am J Cardiovasc Dis, right heart catheterization review.
# PVRI = 80 x (MPAP-PCWP)/CI. Published normal range
# 255-285 dynes sec/cm^5/m^2.
PMC_PVRI_NORMAL_LOW = Fraction(255)
PMC_PVRI_NORMAL_HIGH = Fraction(285)

# Yale School of Medicine PICU hemodynamic table.
# PVRI = [(PAP-PAOP)(80)]/CI. Published adult range
# 250-400.
YALE_PVRI_NORMAL_LOW = Fraction(250)
YALE_PVRI_NORMAL_HIGH = Fraction(400)

# NeoCardio Lab, Physiology Definitions.
# Published mPAP 15 mm Hg, LAP 5 mm Hg, CI 3.5 L/min/m^2.
# Published PVRI (15-5)/3.5 x 80 ~= 229 dyn s cm^-5 m^2
# and ~= 2.9 Wood Units m^2.
NEOCARDIO_MPAP_MM_HG = Fraction(15)
NEOCARDIO_LAP_MM_HG = Fraction(5)
NEOCARDIO_CI_L_MIN_M2 = Fraction(35, 10)
NEOCARDIO_PVRI_DYNES = Fraction(229)
NEOCARDIO_PVRI_WOOD = Fraction(29, 10)

# Calculator Academy, Pulmonary Vascular Resistance calculator.
# Published mPAP 25 mm Hg, PAWP 10 mm Hg, CI 2.5 L/min/m^2.
# Published PVRI 6 WU m^2, or 480 dyn s cm^-5 m^2.
# Same result from CO 5 L/min and BSA 2 m^2, also PVR 3 x BSA 2.
ACADEMY_MPAP_MM_HG = Fraction(25)
ACADEMY_PAWP_MM_HG = Fraction(10)
ACADEMY_CI_L_MIN_M2 = Fraction(25, 10)
ACADEMY_CO_L_MIN = Fraction(5)
ACADEMY_BSA_M2 = Fraction(2)
ACADEMY_PVR_WOOD = Fraction(3)
ACADEMY_PVRI_WOOD = Fraction(6)
ACADEMY_PVRI_DYNES = Fraction(480)

# CalcEngines, Pulmonary Vascular Resistance calculator.
# Published mPAP 32 mm Hg, PAWP 10 mm Hg, CO 4.5 L/min,
# BSA 1.9 m^2. Published PVR 4.89 Wood units and 391
# dyn s cm^-5. Published PVRI 9.29 Wood units m^2 and
# 743 dyn s cm^-5 m^2, also 4.89 x 1.9.
CALCENGINES_MPAP_MM_HG = Fraction(32)
CALCENGINES_PAWP_MM_HG = Fraction(10)
CALCENGINES_CO_L_MIN = Fraction(45, 10)
CALCENGINES_BSA_M2 = Fraction(19, 10)
CALCENGINES_PVR_WOOD = Fraction(489, 100)
CALCENGINES_PVR_DYNES = Fraction(391)
CALCENGINES_PVRI_WOOD = Fraction(929, 100)
CALCENGINES_PVRI_DYNES = Fraction(743)

DYNES_PER_WOOD_UNIT = Fraction(80)


class PulmonaryVascularResistanceIndexError(ValueError):
    """Input cannot be used for a PVRI calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise PulmonaryVascularResistanceIndexError(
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
            raise PulmonaryVascularResistanceIndexError(
                f"{name} is not a valid fraction"
            ) from exc
    raise PulmonaryVascularResistanceIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise PulmonaryVascularResistanceIndexError(
            f"{name} must be 0 or greater"
        )
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise PulmonaryVascularResistanceIndexError(
            f"{name} must be greater than 0"
        )
    return value


def pulmonary_vascular_resistance_index(
    mean_pap_mm_hg, cardiac_index_l_min_m2, pawp_mm_hg=0
) -> dict:
    """Return PVRI = 80 * (mean PAP - PAWP) / CI.

    PAWP defaults to 0, matching the simplified form
    PVRI ~= 80 * mean PAP / CI when PAWP is near 0 mm Hg.
    """
    mean_pap_mm_hg = _positive(
        _as_fraction(mean_pap_mm_hg, "mean_pap_mm_hg"), "mean_pap_mm_hg"
    )
    cardiac_index_l_min_m2 = _positive(
        _as_fraction(cardiac_index_l_min_m2, "cardiac_index_l_min_m2"),
        "cardiac_index_l_min_m2",
    )
    pawp_mm_hg = _non_negative(
        _as_fraction(pawp_mm_hg, "pawp_mm_hg"), "pawp_mm_hg"
    )
    if mean_pap_mm_hg <= pawp_mm_hg:
        raise PulmonaryVascularResistanceIndexError(
            "mean_pap_mm_hg must be greater than pawp_mm_hg"
        )
    delta_p = mean_pap_mm_hg - pawp_mm_hg
    wood = delta_p / cardiac_index_l_min_m2
    dynes = DYNES_PER_WOOD_UNIT * wood
    return {
        "pvri_dynes_m2": dynes,
        "pvri_wood_units_m2": wood,
        "mean_pap_mm_hg": mean_pap_mm_hg,
        "pawp_mm_hg": pawp_mm_hg,
        "cardiac_index_l_min_m2": cardiac_index_l_min_m2,
        "delta_p_mm_hg": delta_p,
        "formula": "PVRI = 80 * (mean PAP - PAWP) / CI",
        "wood_formula": "PVRI_wood = (mean PAP - PAWP) / CI",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def pulmonary_vascular_resistance_index_from_pvr(
    pvr_dynes, bsa_m2
) -> dict:
    """Return PVRI = PVR * BSA from the indexed identity."""
    pvr_dynes = _non_negative(
        _as_fraction(pvr_dynes, "pvr_dynes"), "pvr_dynes"
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = pvr_dynes * bsa_m2
    return {
        "pvri_dynes_m2": value,
        "pvr_dynes": pvr_dynes,
        "bsa_m2": bsa_m2,
        "formula": "PVRI = PVR * BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def cardiac_index_from_pvri(
    mean_pap_mm_hg, pvri_dynes_m2, pawp_mm_hg=0
) -> dict:
    """Return CI = 80 * (mean PAP - PAWP) / PVRI from the PVRI identity."""
    mean_pap_mm_hg = _positive(
        _as_fraction(mean_pap_mm_hg, "mean_pap_mm_hg"), "mean_pap_mm_hg"
    )
    pvri_dynes_m2 = _positive(
        _as_fraction(pvri_dynes_m2, "pvri_dynes_m2"), "pvri_dynes_m2"
    )
    pawp_mm_hg = _non_negative(
        _as_fraction(pawp_mm_hg, "pawp_mm_hg"), "pawp_mm_hg"
    )
    if mean_pap_mm_hg <= pawp_mm_hg:
        raise PulmonaryVascularResistanceIndexError(
            "mean_pap_mm_hg must be greater than pawp_mm_hg"
        )
    value = DYNES_PER_WOOD_UNIT * (mean_pap_mm_hg - pawp_mm_hg) / pvri_dynes_m2
    return {
        "cardiac_index_l_min_m2": value,
        "mean_pap_mm_hg": mean_pap_mm_hg,
        "pawp_mm_hg": pawp_mm_hg,
        "pvri_dynes_m2": pvri_dynes_m2,
        "formula": "CI = 80 * (mean PAP - PAWP) / PVRI",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
