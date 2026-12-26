"""Cardiac-index physiology calculator.

Classroom cardiac-index arithmetic.

OpenStax Clinical Nursing Skills, section 18.2, and OpenStax
Fundamentals of Nursing, section 19.2:

    CI = CO / BSA

Medscape, Cardiac Formulas:

    Cardiac index = cardiac output / body surface area

Lemone and Burke, Medical-Surgical Nursing, Chapter 29:

    CI = CO / BSA

Klabunde, CV Physiology, Cardiac Function:

    cardiac index has units L/min/m^2

Guyton and Hall, Textbook of Medical Physiology, Chapter 20:

    cardiac index is the cardiac output per square meter of
    body surface area

Cardiac output is in litres per minute. Body surface area is
in square metres. Cardiac index is returned in litres per
minute per square metre. Values use fractions.Fraction so
textbook integer and decimal inputs stay exact. Results are
labelled "computed". On the science evidence ladder that is
at most simulated. This is classroom physiology arithmetic
for published textbook cardiac-output and body-surface-area
examples, not a lab measurement, not medical advice, and it
does not use personal or biometric measurements. It does not
design proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax Clinical Nursing Skills, section 18.2, Table 18.2.
# CI = CO/BSA. Published normal range 2.5 to 4 L/min/m^2.
OPENSTAX_CI_NORMAL_LOW = Fraction(25, 10)
OPENSTAX_CI_NORMAL_HIGH = Fraction(4)

# OpenStax Fundamentals of Nursing, section 19.2, Table 19.2.
# Same published formula CI = CO/BSA and range 2.5 to 4.

# Medscape, Cardiac Formulas.
# Cardiac index = cardiac output / body surface area.
# Published reference range 2.5-4 L/min/m^2.
MEDSCAPE_CI_NORMAL_LOW = Fraction(25, 10)
MEDSCAPE_CI_NORMAL_HIGH = Fraction(4)

# Lemone and Burke, Medical-Surgical Nursing, 6th edition,
# Chapter 29. Checkable copy: Pearson chapter 29 PDF.
# Two published classroom examples share CO 4 L/min.
# First published BSA 1.54 m^2. Published CI 4 / 1.54 = 2.6.
# Second published BSA 2.52 m^2. Published CI 4 / 2.52 = 1.6.
# Published adequate range 2.5 to 4.2 L/min/m^2.
LEMONE_CO_L_MIN = Fraction(4)
LEMONE_FIRST_BSA_M2 = Fraction(154, 100)
LEMONE_FIRST_CI = Fraction(26, 10)
LEMONE_SECOND_BSA_M2 = Fraction(252, 100)
LEMONE_SECOND_CI = Fraction(16, 10)
LEMONE_CI_NORMAL_LOW = Fraction(25, 10)
LEMONE_CI_NORMAL_HIGH = Fraction(42, 10)

# Community College of Philadelphia hemodynamic notes,
# Section Four, More about the Swan-Ganz.
# Published CO 5.5 L/min and BSA 1.85 m^2 give CI 2.97.
CCP_CO_L_MIN = Fraction(55, 10)
CCP_BSA_M2 = Fraction(185, 100)
CCP_CI = Fraction(297, 100)

# UT Health San Antonio, Left and Right Ventricular Systolic
# Function. Published CO 4.05 L/min and BSA 1.62 m^2 give
# published CI 2.50 L/min/m^2.
UTHSCSA_CO_L_MIN = Fraction(405, 100)
UTHSCSA_BSA_M2 = Fraction(162, 100)
UTHSCSA_CI = Fraction(250, 100)

# Guyton and Hall, Textbook of Medical Physiology, Chapter 20.
# Checkable copy: doctorlib chapter 20.
# Resting adult CO often stated about 5 L/min. Published BSA
# about 1.7 m^2. Published average cardiac index about 3.
GUYTON_CO_L_MIN = Fraction(5)
GUYTON_BSA_M2 = Fraction(17, 10)
GUYTON_CI = Fraction(3)

# Klabunde, CV Physiology, Cardiac Function - Introduction.
# Cardiac index units L/min/m^2. Published normal range
# 2.6 to 4.2 L/min/m^2.
KLABUNDE_CI_NORMAL_LOW = Fraction(26, 10)
KLABUNDE_CI_NORMAL_HIGH = Fraction(42, 10)


class CardiacIndexError(ValueError):
    """Input cannot be used for a cardiac-index calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise CardiacIndexError(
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
            raise CardiacIndexError(f"{name} is not a valid fraction") from exc
    raise CardiacIndexError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise CardiacIndexError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise CardiacIndexError(f"{name} must be greater than 0")
    return value


def cardiac_index(cardiac_output_l_min, bsa_m2) -> dict:
    """Return CI = CO / BSA, in L/min/m^2."""
    cardiac_output_l_min = _non_negative(
        _as_fraction(cardiac_output_l_min, "cardiac_output_l_min"),
        "cardiac_output_l_min",
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = cardiac_output_l_min / bsa_m2
    return {
        "cardiac_index_l_min_m2": value,
        "cardiac_output_l_min": cardiac_output_l_min,
        "bsa_m2": bsa_m2,
        "formula": "CI = CO / BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def cardiac_output_from_index(cardiac_index_l_min_m2, bsa_m2) -> dict:
    """Return CO = CI * BSA from the cardiac-index identity."""
    cardiac_index_l_min_m2 = _non_negative(
        _as_fraction(cardiac_index_l_min_m2, "cardiac_index_l_min_m2"),
        "cardiac_index_l_min_m2",
    )
    bsa_m2 = _positive(_as_fraction(bsa_m2, "bsa_m2"), "bsa_m2")
    value = cardiac_index_l_min_m2 * bsa_m2
    return {
        "cardiac_output_l_min": value,
        "cardiac_index_l_min_m2": cardiac_index_l_min_m2,
        "bsa_m2": bsa_m2,
        "formula": "CO = CI * BSA",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
