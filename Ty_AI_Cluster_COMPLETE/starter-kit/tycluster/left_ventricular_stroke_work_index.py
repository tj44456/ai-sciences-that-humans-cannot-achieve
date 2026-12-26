"""Left-ventricular-stroke-work-index physiology calculator.

Classroom left-ventricular-stroke-work-index arithmetic.

BD, Normal Hemodynamic Parameters and Laboratory Values:

    LVSWI = SVI x (MAP - PAOP) x 0.0136

McGee, Quick Guide to Cardiopulmonary Care, 5th edition:

    LVSWI = SVI x (MAP - PAOP) x 0.0136

LiDCO, Normal Hemodynamic Parameters:

    LVSWI = SVI x (MAP - PAWP) x 0.0136
    LVSW = SV x (MAP - PAWP) x 0.0136

Deranged Physiology, derived values from cardiac output
measurement devices:

    LVSWI = SVI x (MAP - PAWP) x 0.0136

Edwards HemoSphere operator manual, calculated parameters:

    LVSWI = SVI x (MAP - PAWP) x 0.0136

Yale School of Medicine PICU hemodynamic table:

    LVSWI = [1.36 (MAP - PAOP) (SVI)] / 100

Stroke volume index is in millilitres per beat per square
metre. Pressures are in millimetres of mercury. Left
ventricular stroke work index is returned in gram-metres
per square metre per beat. Values use fractions.Fraction
so textbook integer and decimal inputs stay exact.
Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom
physiology arithmetic for published textbook
stroke-volume-index, mean-arterial-pressure, and
wedge-pressure examples, not a lab measurement, not
medical advice, and it does not use personal or
biometric measurements. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# Conversion from mm Hg * mL to gram-metres.
WORK_FACTOR = Fraction(136, 10000)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# LVSWI = SVI x (MAP - PAOP) x 0.0136. Published normal
# range 50-62 g-m/m^2/beat.
BD_LVSWI_NORMAL_LOW = Fraction(50)
BD_LVSWI_NORMAL_HIGH = Fraction(62)

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# LVSWI = SVI x (MAP - PAOP) x 0.0136. Published normal
# range 50-62 g-m/m^2/beat.
EDWARDS_LVSWI_NORMAL_LOW = Fraction(50)
EDWARDS_LVSWI_NORMAL_HIGH = Fraction(62)

# LiDCO, Normal Hemodynamic Parameters.
# LVSWI = SVI x (MAP - PAWP) x 0.0136. Published normal
# range 50-62 gm-m/m^2/beat. LVSW range 58-104 gm-m/beat.
LIDCO_LVSWI_NORMAL_LOW = Fraction(50)
LIDCO_LVSWI_NORMAL_HIGH = Fraction(62)
LIDCO_LVSW_NORMAL_LOW = Fraction(58)
LIDCO_LVSW_NORMAL_HIGH = Fraction(104)

# Yale School of Medicine PICU hemodynamic table.
# LVSWI = [1.36(MAP-PAOP)(SVI)]/100. Published adult
# range 45-60.
YALE_LVSWI_NORMAL_LOW = Fraction(45)
YALE_LVSWI_NORMAL_HIGH = Fraction(60)

# Civetta, Taylor, and Kirby, Critical Care, 4th edition,
# Chapter 18. LVSWI = SVI x (MAP - PAOP) x 0.0136.
# Published normal range 43-61 g m/m^2.
CIVETTA_LVSWI_NORMAL_LOW = Fraction(43)
CIVETTA_LVSWI_NORMAL_HIGH = Fraction(61)

# NMI Labs, Left ventricular stroke work index.
# Published SVI 39.29 mL/m^2, MAP 80 mm Hg, PCWP 12 mm Hg.
# Published LVSWI 36.3 g.m/m2/beat.
NMI_SVI_ML_M2 = Fraction(3929, 100)
NMI_MAP_MM_HG = Fraction(80)
NMI_PCWP_MM_HG = Fraction(12)
NMI_LVSWI = Fraction(363, 10)

# Jentzer, Wiley, and Anavekar, PLOS ONE educational
# ECHO-LVSWI sample. The sheet states the sample data are
# not from a specific patient. Published MAP
# 106.66666666666667 mm Hg, SVI 39.56030035580191 mL/m^2,
# LVEDP 11.1 mm Hg, LVSWI 51.41678610777144.
MAYO_MAP_MM_HG = Fraction(320, 3)
MAYO_SVI_ML_M2 = Fraction("39.56030035580191")
MAYO_LVEDP_MM_HG = Fraction(111, 10)
MAYO_SV_ML = Fraction("90.47786842368")
MAYO_LVSWI = Fraction("51.41678610777144")
MAYO_LVSW = Fraction("117.59468877604637")


class LeftVentricularStrokeWorkIndexError(ValueError):
    """Input cannot be used for an LVSWI calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise LeftVentricularStrokeWorkIndexError(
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
            raise LeftVentricularStrokeWorkIndexError(
                f"{name} is not a valid fraction"
            ) from exc
    raise LeftVentricularStrokeWorkIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise LeftVentricularStrokeWorkIndexError(
            f"{name} must be 0 or greater"
        )
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise LeftVentricularStrokeWorkIndexError(
            f"{name} must be greater than 0"
        )
    return value


def left_ventricular_stroke_work_index(
    stroke_volume_index_ml_m2, map_mm_hg, pawp_mm_hg
) -> dict:
    """Return LVSWI = SVI * (MAP - PAWP) * 0.0136."""
    stroke_volume_index_ml_m2 = _positive(
        _as_fraction(
            stroke_volume_index_ml_m2, "stroke_volume_index_ml_m2"
        ),
        "stroke_volume_index_ml_m2",
    )
    map_mm_hg = _positive(
        _as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg"
    )
    pawp_mm_hg = _non_negative(
        _as_fraction(pawp_mm_hg, "pawp_mm_hg"), "pawp_mm_hg"
    )
    if map_mm_hg <= pawp_mm_hg:
        raise LeftVentricularStrokeWorkIndexError(
            "map_mm_hg must be greater than pawp_mm_hg"
        )
    delta_p = map_mm_hg - pawp_mm_hg
    value = stroke_volume_index_ml_m2 * delta_p * WORK_FACTOR
    return {
        "lvswi_g_m_m2": value,
        "stroke_volume_index_ml_m2": stroke_volume_index_ml_m2,
        "map_mm_hg": map_mm_hg,
        "pawp_mm_hg": pawp_mm_hg,
        "delta_p_mm_hg": delta_p,
        "formula": "LVSWI = SVI * (MAP - PAWP) * 0.0136",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def left_ventricular_stroke_work(
    stroke_volume_ml, map_mm_hg, pawp_mm_hg
) -> dict:
    """Return LVSW = SV * (MAP - PAWP) * 0.0136."""
    stroke_volume_ml = _positive(
        _as_fraction(stroke_volume_ml, "stroke_volume_ml"),
        "stroke_volume_ml",
    )
    map_mm_hg = _positive(
        _as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg"
    )
    pawp_mm_hg = _non_negative(
        _as_fraction(pawp_mm_hg, "pawp_mm_hg"), "pawp_mm_hg"
    )
    if map_mm_hg <= pawp_mm_hg:
        raise LeftVentricularStrokeWorkIndexError(
            "map_mm_hg must be greater than pawp_mm_hg"
        )
    delta_p = map_mm_hg - pawp_mm_hg
    value = stroke_volume_ml * delta_p * WORK_FACTOR
    return {
        "lvsw_g_m": value,
        "stroke_volume_ml": stroke_volume_ml,
        "map_mm_hg": map_mm_hg,
        "pawp_mm_hg": pawp_mm_hg,
        "delta_p_mm_hg": delta_p,
        "formula": "LVSW = SV * (MAP - PAWP) * 0.0136",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def left_ventricular_stroke_work_index_from_work(
    lvsw_g_m, bsa_m2
) -> dict:
    """Return LVSWI = LVSW / BSA from the indexed identity."""
    lvsw_g_m = _non_negative(
        _as_fraction(lvsw_g_m, "lvsw_g_m"), "lvsw_g_m"
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = lvsw_g_m / bsa_m2
    return {
        "lvswi_g_m_m2": value,
        "lvsw_g_m": lvsw_g_m,
        "bsa_m2": bsa_m2,
        "formula": "LVSWI = LVSW / BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stroke_volume_index_from_lvswi(
    lvswi_g_m_m2, map_mm_hg, pawp_mm_hg
) -> dict:
    """Return SVI = LVSWI / ((MAP - PAWP) * 0.0136)."""
    lvswi_g_m_m2 = _positive(
        _as_fraction(lvswi_g_m_m2, "lvswi_g_m_m2"), "lvswi_g_m_m2"
    )
    map_mm_hg = _positive(
        _as_fraction(map_mm_hg, "map_mm_hg"), "map_mm_hg"
    )
    pawp_mm_hg = _non_negative(
        _as_fraction(pawp_mm_hg, "pawp_mm_hg"), "pawp_mm_hg"
    )
    if map_mm_hg <= pawp_mm_hg:
        raise LeftVentricularStrokeWorkIndexError(
            "map_mm_hg must be greater than pawp_mm_hg"
        )
    value = lvswi_g_m_m2 / ((map_mm_hg - pawp_mm_hg) * WORK_FACTOR)
    return {
        "stroke_volume_index_ml_m2": value,
        "lvswi_g_m_m2": lvswi_g_m_m2,
        "map_mm_hg": map_mm_hg,
        "pawp_mm_hg": pawp_mm_hg,
        "formula": "SVI = LVSWI / ((MAP - PAWP) * 0.0136)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
