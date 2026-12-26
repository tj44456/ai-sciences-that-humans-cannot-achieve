"""Right-ventricular-stroke-work-index physiology calculator.

Classroom right-ventricular-stroke-work-index arithmetic.

BD, Normal Hemodynamic Parameters and Laboratory Values:

    RVSWI = SVI x (MPAP - RAP) x 0.0136

McGee, Quick Guide to Cardiopulmonary Care, 5th edition:

    RVSWI = SVI x (MPAP - RAP) x 0.0136

LiDCO, Normal Hemodynamic Parameters:

    RVSWI = SVI x (MPAP - RAP) x 0.0136
    RVSW = SV x (MPAP - RAP) x 0.0136

Deranged Physiology, derived values from cardiac output
measurement devices:

    RVSWI = SVI x (MPAP - CVP) x 0.0136

Edwards HemoSphere operator manual, calculated parameters:

    RVSWI = SVI x (MPAP - CVP) x 0.0136

Yale School of Medicine PICU hemodynamic table:

    RVSWI = [1.36 (PAP - CVP) (SVI)] / 100

Stroke volume index is in millilitres per beat per square
metre. Pressures are in millimetres of mercury. Right
ventricular stroke work index is returned in gram-metres
per square metre per beat. Values use fractions.Fraction
so textbook integer and decimal inputs stay exact.
Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom
physiology arithmetic for published textbook
stroke-volume-index, mean-pulmonary-artery-pressure, and
right-atrial-pressure examples, not a lab measurement, not
medical advice, and it does not use personal or
biometric measurements. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# Conversion from mm Hg * mL to gram-metres.
WORK_FACTOR = Fraction(136, 10000)

# Cardiology Guide, Right Heart Cath and Hemodynamics.
# Synthetic case: SVI 20 mL/m^2, mPAP 29 mm Hg, RA 16 mm Hg.
# Published RVSWI 260 mm Hg mL/m^2/beat, or 3.54 g-m/m^2/beat.
GUIDE_SVI_ML_M2 = Fraction(20)
GUIDE_MPAP_MM_HG = Fraction(29)
GUIDE_RAP_MM_HG = Fraction(16)
GUIDE_CI_L_MIN_M2 = Fraction(18, 10)
GUIDE_HR_BPM = Fraction(90)
GUIDE_RVSWI_MMHG_ML_M2 = Fraction(260)
GUIDE_RVSWI = Fraction(354, 100)

# MendelMD, RVSWI Calculator.
# Published low-value references 0.15-0.33 mm Hg L/m^2/beat
# correspond to 2.04-4.49 g-m/m^2/beat.
MENDEL_LOW_MMHG_L = Fraction(15, 100)
MENDEL_HIGH_MMHG_L = Fraction(33, 100)
MENDEL_LOW_G_M = Fraction(204, 100)
MENDEL_HIGH_G_M = Fraction(449, 100)
MENDEL_G_PER_MMHG_L = Fraction(136, 10)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 g-m/m^2/beat.
BD_RVSWI_NORMAL_LOW = Fraction(5)
BD_RVSWI_NORMAL_HIGH = Fraction(10)

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 g-m/m^2/beat.
EDWARDS_RVSWI_NORMAL_LOW = Fraction(5)
EDWARDS_RVSWI_NORMAL_HIGH = Fraction(10)

# LiDCO, Normal Hemodynamic Parameters.
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 gm-m/m^2/beat. RVSW range 8-16 gm-m/beat.
LIDCO_RVSWI_NORMAL_LOW = Fraction(5)
LIDCO_RVSWI_NORMAL_HIGH = Fraction(10)
LIDCO_RVSW_NORMAL_LOW = Fraction(8)
LIDCO_RVSW_NORMAL_HIGH = Fraction(16)

# Yale School of Medicine PICU hemodynamic table.
# RVSWI = [1.36(PAP-CVP)(SVI)]/100. Published adult
# range 5-10.
YALE_RVSWI_NORMAL_LOW = Fraction(5)
YALE_RVSWI_NORMAL_HIGH = Fraction(10)

# Civetta, Taylor, and Kirby, Critical Care, 4th edition,
# Chapter 18. RVSWI = SVI x (MPAP - CVP) x 0.0136.
# Published normal range 7-12 g m/m^2.
CIVETTA_RVSWI_NORMAL_LOW = Fraction(7)
CIVETTA_RVSWI_NORMAL_HIGH = Fraction(12)

# McGraw Hill, Critical Care, Chapter 114, Formulas.
# Right ventricular stroke work index
# SVI x (MPAP - RAP) x 0.0136, range 5-10 g m/m^2/beat.
MCGRAW_RVSWI_NORMAL_LOW = Fraction(5)
MCGRAW_RVSWI_NORMAL_HIGH = Fraction(10)


class RightVentricularStrokeWorkIndexError(ValueError):
    """Input cannot be used for an RVSWI calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise RightVentricularStrokeWorkIndexError(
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
            raise RightVentricularStrokeWorkIndexError(
                f"{name} is not a valid fraction"
            ) from exc
    raise RightVentricularStrokeWorkIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise RightVentricularStrokeWorkIndexError(
            f"{name} must be 0 or greater"
        )
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise RightVentricularStrokeWorkIndexError(
            f"{name} must be greater than 0"
        )
    return value


def right_ventricular_stroke_work_index(
    stroke_volume_index_ml_m2, mpap_mm_hg, rap_mm_hg
) -> dict:
    """Return RVSWI = SVI * (MPAP - RAP) * 0.0136."""
    stroke_volume_index_ml_m2 = _positive(
        _as_fraction(
            stroke_volume_index_ml_m2, "stroke_volume_index_ml_m2"
        ),
        "stroke_volume_index_ml_m2",
    )
    mpap_mm_hg = _positive(
        _as_fraction(mpap_mm_hg, "mpap_mm_hg"), "mpap_mm_hg"
    )
    rap_mm_hg = _non_negative(
        _as_fraction(rap_mm_hg, "rap_mm_hg"), "rap_mm_hg"
    )
    if mpap_mm_hg <= rap_mm_hg:
        raise RightVentricularStrokeWorkIndexError(
            "mpap_mm_hg must be greater than rap_mm_hg"
        )
    delta_p = mpap_mm_hg - rap_mm_hg
    raw = stroke_volume_index_ml_m2 * delta_p
    value = raw * WORK_FACTOR
    return {
        "rvswi_g_m_m2": value,
        "rvswi_mmhg_ml_m2": raw,
        "stroke_volume_index_ml_m2": stroke_volume_index_ml_m2,
        "mpap_mm_hg": mpap_mm_hg,
        "rap_mm_hg": rap_mm_hg,
        "delta_p_mm_hg": delta_p,
        "formula": "RVSWI = SVI * (MPAP - RAP) * 0.0136",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def right_ventricular_stroke_work(
    stroke_volume_ml, mpap_mm_hg, rap_mm_hg
) -> dict:
    """Return RVSW = SV * (MPAP - RAP) * 0.0136."""
    stroke_volume_ml = _positive(
        _as_fraction(stroke_volume_ml, "stroke_volume_ml"),
        "stroke_volume_ml",
    )
    mpap_mm_hg = _positive(
        _as_fraction(mpap_mm_hg, "mpap_mm_hg"), "mpap_mm_hg"
    )
    rap_mm_hg = _non_negative(
        _as_fraction(rap_mm_hg, "rap_mm_hg"), "rap_mm_hg"
    )
    if mpap_mm_hg <= rap_mm_hg:
        raise RightVentricularStrokeWorkIndexError(
            "mpap_mm_hg must be greater than rap_mm_hg"
        )
    delta_p = mpap_mm_hg - rap_mm_hg
    value = stroke_volume_ml * delta_p * WORK_FACTOR
    return {
        "rvsw_g_m": value,
        "stroke_volume_ml": stroke_volume_ml,
        "mpap_mm_hg": mpap_mm_hg,
        "rap_mm_hg": rap_mm_hg,
        "delta_p_mm_hg": delta_p,
        "formula": "RVSW = SV * (MPAP - RAP) * 0.0136",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def right_ventricular_stroke_work_index_from_work(
    rvsw_g_m, bsa_m2
) -> dict:
    """Return RVSWI = RVSW / BSA from the indexed identity."""
    rvsw_g_m = _non_negative(
        _as_fraction(rvsw_g_m, "rvsw_g_m"), "rvsw_g_m"
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = rvsw_g_m / bsa_m2
    return {
        "rvswi_g_m_m2": value,
        "rvsw_g_m": rvsw_g_m,
        "bsa_m2": bsa_m2,
        "formula": "RVSWI = RVSW / BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stroke_volume_index_from_rvswi(
    rvswi_g_m_m2, mpap_mm_hg, rap_mm_hg
) -> dict:
    """Return SVI = RVSWI / ((MPAP - RAP) * 0.0136)."""
    rvswi_g_m_m2 = _positive(
        _as_fraction(rvswi_g_m_m2, "rvswi_g_m_m2"), "rvswi_g_m_m2"
    )
    mpap_mm_hg = _positive(
        _as_fraction(mpap_mm_hg, "mpap_mm_hg"), "mpap_mm_hg"
    )
    rap_mm_hg = _non_negative(
        _as_fraction(rap_mm_hg, "rap_mm_hg"), "rap_mm_hg"
    )
    if mpap_mm_hg <= rap_mm_hg:
        raise RightVentricularStrokeWorkIndexError(
            "mpap_mm_hg must be greater than rap_mm_hg"
        )
    value = rvswi_g_m_m2 / ((mpap_mm_hg - rap_mm_hg) * WORK_FACTOR)
    return {
        "stroke_volume_index_ml_m2": value,
        "rvswi_g_m_m2": rvswi_g_m_m2,
        "mpap_mm_hg": mpap_mm_hg,
        "rap_mm_hg": rap_mm_hg,
        "formula": "SVI = RVSWI / ((MPAP - RAP) * 0.0136)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stroke_volume_index_from_ci_hr(cardiac_index_l_min_m2, heart_rate_bpm) -> dict:
    """Return SVI = 1000 * CI / HR, as published with the synthetic case."""
    cardiac_index_l_min_m2 = _positive(
        _as_fraction(cardiac_index_l_min_m2, "cardiac_index_l_min_m2"),
        "cardiac_index_l_min_m2",
    )
    heart_rate_bpm = _positive(
        _as_fraction(heart_rate_bpm, "heart_rate_bpm"), "heart_rate_bpm"
    )
    value = Fraction(1000) * cardiac_index_l_min_m2 / heart_rate_bpm
    return {
        "stroke_volume_index_ml_m2": value,
        "cardiac_index_l_min_m2": cardiac_index_l_min_m2,
        "heart_rate_bpm": heart_rate_bpm,
        "formula": "SVI = 1000 * CI / HR",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def rvswi_g_m_from_mmhg_l(rvswi_mmhg_l_m2) -> dict:
    """Return g-m/m^2/beat = (mm Hg L/m^2/beat) * 13.6."""
    rvswi_mmhg_l_m2 = _non_negative(
        _as_fraction(rvswi_mmhg_l_m2, "rvswi_mmhg_l_m2"),
        "rvswi_mmhg_l_m2",
    )
    value = rvswi_mmhg_l_m2 * MENDEL_G_PER_MMHG_L
    return {
        "rvswi_g_m_m2": value,
        "rvswi_mmhg_l_m2": rvswi_mmhg_l_m2,
        "formula": "RVSWI_g = RVSWI_mmHg_L * 13.6",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
