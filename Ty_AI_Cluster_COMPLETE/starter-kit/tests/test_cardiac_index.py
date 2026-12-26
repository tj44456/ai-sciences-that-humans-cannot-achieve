"""Cardiac-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.cardiac_index import (  # noqa: E402
    CCP_BSA_M2,
    CCP_CI,
    CCP_CO_L_MIN,
    GUYTON_BSA_M2,
    GUYTON_CI,
    GUYTON_CO_L_MIN,
    LEMONE_CI_NORMAL_HIGH,
    LEMONE_CI_NORMAL_LOW,
    LEMONE_CO_L_MIN,
    LEMONE_FIRST_BSA_M2,
    LEMONE_FIRST_CI,
    LEMONE_SECOND_BSA_M2,
    LEMONE_SECOND_CI,
    MEDSCAPE_CI_NORMAL_HIGH,
    MEDSCAPE_CI_NORMAL_LOW,
    OPENSTAX_CI_NORMAL_HIGH,
    OPENSTAX_CI_NORMAL_LOW,
    UTHSCSA_BSA_M2,
    UTHSCSA_CI,
    UTHSCSA_CO_L_MIN,
    CardiacIndexError,
    cardiac_index,
    cardiac_output_from_index,
)

# OpenStax Clinical Nursing Skills, section 18.2, Table 18.2.
# Checkable copy:
# https://openstax.org/books/clinical-nursing-skills/pages/18-2-cardiovascular-system
# CI = CO/BSA. Published normal range 2.5 to 4 L/min/m^2.

# OpenStax Fundamentals of Nursing, section 19.2, Table 19.2.
# Checkable copy:
# https://openstax.org/books/fundamentals-nursing/pages/19-2-cardiovascular-system
# Same published formula CI = CO/BSA and range 2.5 to 4.

# Medscape, Cardiac Formulas.
# Checkable copy:
# https://emedicine.medscape.com/article/2172353-overview
# Cardiac index = cardiac output / body surface area.
# Published reference range 2.5-4 L/min/m^2.

# Lemone and Burke, Medical-Surgical Nursing, 6th edition,
# Chapter 29, Assessing the Cardiovascular and Lymphatic Systems.
# Checkable copy:
# https://www.pearson.com/content/dam/one-dot-com/one-dot-com/us/en/higher-ed/en/products-services/lemone-6e-info/pdf/lemone-6e-chapter-29.pdf
# Two published classroom examples share CO 4 L/min.
# First published BSA 1.54 m^2. Published CI 4 / 1.54 = 2.6.
# Exact arithmetic gives 200/77. The published 2.6 is rounded
# to one decimal, so the stated tolerance is 0.05.
# Second published BSA 2.52 m^2. Published CI 4 / 2.52 = 1.6.
# Exact arithmetic gives 100/63. The published 1.6 is rounded
# to one decimal, so the stated tolerance is 0.05.
# Published adequate range 2.5 to 4.2 L/min/m^2.
LEMONE_CI_TOLERANCE = Fraction(5, 100)

# Community College of Philadelphia hemodynamic notes,
# Section Four, More about the Swan-Ganz.
# Checkable copy:
# http://faculty.ccp.edu/faculty/cblaine/locked/hemodyna/MORESG.HTM
# Published CO 5.5 L/min and BSA 1.85 m^2 give CI 2.97.
# Exact arithmetic gives 110/37. The published 2.97 is rounded
# to two decimals, so the stated tolerance is 0.005.
CCP_CI_TOLERANCE = Fraction(5, 1000)

# UT Health San Antonio, Left and Right Ventricular Systolic
# Function.
# Checkable copy:
# https://lsom.uthscsa.edu/pulmonary-diseases/wp-content/uploads/sites/50/2022/11/1.1-LV-Function.pdf
# Published CO 4.05 L/min and BSA 1.62 m^2 give published
# CI 2.50 L/min/m^2. Exact arithmetic matches 2.50.

# Guyton and Hall, Textbook of Medical Physiology, Chapter 20.
# Checkable copy:
# https://doctorlib.org/physiology/textbook-medical-physiology/20.html
# Resting adult CO often stated about 5 L/min. Published BSA
# about 1.7 m^2. Published average cardiac index about 3.
# Exact arithmetic gives 50/17. The published "about 3" is
# rounded to the nearest integer, so the stated tolerance is 0.1.
GUYTON_CI_TOLERANCE = Fraction(1, 10)

# Klabunde, CV Physiology, Cardiac Function - Introduction.
# Checkable copy:
# https://cvphysiology.com/cardiac-function/cf001
# Cardiac index units L/min/m^2. Published normal range
# 2.6 to 4.2 L/min/m^2.


class TestCardiacIndexCalculator(unittest.TestCase):
    def test_lemone_4_over_1_54_ci_2_6_reference(self):
        got = cardiac_index(LEMONE_CO_L_MIN, LEMONE_FIRST_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(200, 77))
        self.assertLessEqual(
            abs(got["cardiac_index_l_min_m2"] - LEMONE_FIRST_CI),
            LEMONE_CI_TOLERANCE,
        )
        self.assertGreaterEqual(
            got["cardiac_index_l_min_m2"], LEMONE_CI_NORMAL_LOW
        )
        self.assertLessEqual(
            got["cardiac_index_l_min_m2"], LEMONE_CI_NORMAL_HIGH
        )

    def test_lemone_4_over_2_52_ci_1_6_reference(self):
        got = cardiac_index(LEMONE_CO_L_MIN, LEMONE_SECOND_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(100, 63))
        self.assertLessEqual(
            abs(got["cardiac_index_l_min_m2"] - LEMONE_SECOND_CI),
            LEMONE_CI_TOLERANCE,
        )

    def test_ccp_5_5_over_1_85_ci_2_97_reference(self):
        got = cardiac_index(CCP_CO_L_MIN, CCP_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(110, 37))
        self.assertLessEqual(
            abs(got["cardiac_index_l_min_m2"] - CCP_CI),
            CCP_CI_TOLERANCE,
        )

    def test_uthscsa_4_05_over_1_62_ci_2_50_reference(self):
        got = cardiac_index(UTHSCSA_CO_L_MIN, UTHSCSA_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_index_l_min_m2"], UTHSCSA_CI)
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(5, 2))

    def test_guyton_5_over_1_7_ci_about_3_reference(self):
        got = cardiac_index(GUYTON_CO_L_MIN, GUYTON_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(50, 17))
        self.assertLessEqual(
            abs(got["cardiac_index_l_min_m2"] - GUYTON_CI),
            GUYTON_CI_TOLERANCE,
        )

    def test_openstax_and_medscape_ci_equals_co_over_bsa(self):
        got = cardiac_index("4", "154/100")
        openstax = Fraction(4) / Fraction(154, 100)
        medscape = Fraction(4) / Fraction("1.54")
        self.assertEqual(got["cardiac_index_l_min_m2"], openstax)
        self.assertEqual(got["cardiac_index_l_min_m2"], medscape)
        self.assertEqual(got["formula"], "CI = CO / BSA")
        self.assertGreaterEqual(OPENSTAX_CI_NORMAL_LOW, MEDSCAPE_CI_NORMAL_LOW)
        self.assertEqual(OPENSTAX_CI_NORMAL_HIGH, MEDSCAPE_CI_NORMAL_HIGH)
        recovered = cardiac_output_from_index(
            got["cardiac_index_l_min_m2"], LEMONE_FIRST_BSA_M2
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(recovered["cardiac_output_l_min"], LEMONE_CO_L_MIN)

    def test_fraction_strings_are_accepted(self):
        got = cardiac_index("4", "1.54")
        self.assertEqual(got["cardiac_index_l_min_m2"], Fraction(200, 77))
        halved = cardiac_index("5.5", "37/20")
        self.assertEqual(halved["cardiac_index_l_min_m2"], Fraction(110, 37))

    def test_bad_input_refused(self):
        with self.assertRaises(CardiacIndexError):
            cardiac_index(-4, "1.54")
        with self.assertRaises(CardiacIndexError):
            cardiac_index(4, 0)
        with self.assertRaises(CardiacIndexError):
            cardiac_index(4, -1)
        with self.assertRaises(CardiacIndexError):
            cardiac_index(4.0, "1.54")
        with self.assertRaises(CardiacIndexError):
            cardiac_index(True, "1.54")
        with self.assertRaises(CardiacIndexError):
            cardiac_index(None, "1.54")
        with self.assertRaises(CardiacIndexError):
            cardiac_index("4", "not-a-fraction")
        with self.assertRaises(CardiacIndexError):
            cardiac_output_from_index(-1, "1.54")
        with self.assertRaises(CardiacIndexError):
            cardiac_output_from_index("2.6", 0)


if __name__ == "__main__":
    unittest.main()
