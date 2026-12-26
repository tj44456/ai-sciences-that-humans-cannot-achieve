"""Systemic-vascular-resistance-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.systemic_vascular_resistance_index import (  # noqa: E402
    BD_SVRI_NORMAL_HIGH,
    BD_SVRI_NORMAL_LOW,
    DERANGED_SVRI_NORMAL_HIGH,
    DERANGED_SVRI_NORMAL_LOW,
    EDWARDS_SVRI_NORMAL_HIGH,
    EDWARDS_SVRI_NORMAL_LOW,
    CALCENGINES_BSA_M2,
    CALCENGINES_CI,
    CALCENGINES_CO_L_MIN,
    CALCENGINES_CVP_MM_HG,
    CALCENGINES_MAP_MM_HG,
    CALCENGINES_SVR_DYNES,
    CALCENGINES_SVRI_DYNES,
    ICUROOM_CI_L_MIN_M2,
    ICUROOM_CVP_MM_HG,
    ICUROOM_MAP_MM_HG,
    ICUROOM_SVRI_DYNES,
    LIDCO_SVRI_NORMAL_HIGH,
    LIDCO_SVRI_NORMAL_LOW,
    NEOCARDIO_CI_L_MIN_M2,
    NEOCARDIO_MAP_MM_HG,
    NEOCARDIO_RAP_MM_HG,
    NEOCARDIO_SVRI_DYNES,
    NEOCARDIO_SVRI_WOOD,
    PMC_SVRI_NORMAL_HIGH,
    PMC_SVRI_NORMAL_LOW,
    YALE_SVRI_NORMAL_HIGH,
    YALE_SVRI_NORMAL_LOW,
    SystemicVascularResistanceIndexError,
    cardiac_index_from_svri,
    systemic_vascular_resistance_index,
    systemic_vascular_resistance_index_from_svr,
)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# Checkable copy:
# https://www.bd.com/content/dam/bd-assets/na/advanced-patient-monitoring/web-published/us-education-assets/normal-hemodynamic-parameters-and-lab-values.pdf
# SVRI = [(MAP - RAP)/CI] x 80. Published normal range
# 1970-2390 dynes/sec/cm^-5/m^2.

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# Checkable copy:
# https://assets-us-01.kc-usercontent.com/6239a81e-8f0f-0040-a1df-b4932a10f6ae/7d18b032-db66-4576-8a6a-813f415b099b/Edwards%20Quick%20Guide%20-%205th%20edition.pdf
# SVRI = MAP-RAP x 80 / CI. Published normal range
# 1970-2390 dynes/sec/cm^-5/m^2.

# LiDCO, Normal Hemodynamic Parameters.
# Checkable copy:
# https://www.lidco.com/education/normal-hemodynamic-parameters/
# SVRI = 80 x (MAP - RAP)/CI. Published normal range
# 1970-2390 dynes sec/cm^5/m^2.

# Deranged Physiology, derived values from cardiac output
# measurement devices.
# Checkable copy:
# https://derangedphysiology.com/main/cicm-primary-exam/cardiovascular-system/Chapter-812/derived-values-cardiac-output-measurement-devices
# SVRI = 80 x (MAP - CVP) / CI. Published normal range
# 1970-2390 dynes.sec.cm^-5.m^2.

# Am J Cardiovasc Dis, right heart catheterization review.
# Checkable copy:
# https://pmc.ncbi.nlm.nih.gov/articles/PMC10352814/
# SVRI = 80 x (MAP-RAP)/CI. Published normal range
# 1970-2390 dynes sec/cm^5/m^2.

# Yale School of Medicine PICU hemodynamic table.
# Checkable copy:
# https://medicine.yale.edu/download-file/a534bf80-29c0-4422-ac9f-5c8899d24686/
# SVRI = [(MAP-CVP)(80)]/CI. Published adult range 1500-2400.

# NeoCardio Lab, Physiology Definitions.
# Checkable copy:
# https://www.neocardiolab.com/tnecho-and-neonatal-hemodynamics/physiology-definitions
# Published MAP 30 mm Hg, RAP 5 mm Hg, CI 3.5 L/min/m^2.
# Published SVRI (30-5)/3.5 x 80 ~= 571 dyn s cm^-5 m^2
# and ~= 7 Wood Units m^2. Exact arithmetic gives 4000/7.
# The published 571 is rounded to the nearest integer, so
# the stated dynes tolerance is 0.5. The published Wood
# value 7 is rounded to the nearest integer, so the stated
# Wood tolerance is 0.2.
NEOCARDIO_SVRI_DYNES_TOLERANCE = Fraction(1, 2)
NEOCARDIO_SVRI_WOOD_TOLERANCE = Fraction(2, 10)

# ICU Room / icupearls.org archive, 12 October 2007.
# Checkable copy:
# http://october-2007-icuroom.blogspot.com/2007/10/friday-october-12-2007-scenario-nurse.html
# Published MAP 80 mm Hg, CVP 10 mm Hg, CI 4.0 L/min/m^2.
# Published SVRI (80-10)/4 x 80 = 1400.

# CalcEngines, Systemic Vascular Resistance calculator.
# Checkable copy:
# https://calcengines.com/medical/haemodynamics/systemic-vascular-resistance-calculator/
# Published MAP 85 mm Hg, CVP 6 mm Hg, CO 5.5 L/min,
# BSA 1.9 m^2. Published CI 2.89, published SVR 1149,
# published SVRI 2183, also 1149 x 1.9. Exact CI is
# 55/19. Exact SVR is 12640/11. Exact SVRI is 120080/55.
# The published CI 2.89 is rounded to two decimals, so
# the stated CI tolerance is 0.005. The published SVR
# 1149 is rounded to the nearest dyne, so the stated
# SVR tolerance is 0.1. The published SVRI 2183 is
# rounded to the nearest integer, so the stated SVRI
# tolerance is 0.3.
CALCENGINES_CI_TOLERANCE = Fraction(5, 1000)
CALCENGINES_SVR_TOLERANCE = Fraction(1, 10)
CALCENGINES_SVRI_TOLERANCE = Fraction(3, 10)


class TestSystemicVascularResistanceIndexCalculator(unittest.TestCase):
    def test_neocardio_30_5_3_5_svri_571_reference(self):
        got = systemic_vascular_resistance_index(
            NEOCARDIO_MAP_MM_HG,
            NEOCARDIO_CI_L_MIN_M2,
            NEOCARDIO_RAP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["svri_dynes_m2"], Fraction(4000, 7))
        self.assertEqual(got["svri_wood_units_m2"], Fraction(50, 7))
        self.assertLessEqual(
            abs(got["svri_dynes_m2"] - NEOCARDIO_SVRI_DYNES),
            NEOCARDIO_SVRI_DYNES_TOLERANCE,
        )
        self.assertLessEqual(
            abs(got["svri_wood_units_m2"] - NEOCARDIO_SVRI_WOOD),
            NEOCARDIO_SVRI_WOOD_TOLERANCE,
        )

    def test_icuroom_80_10_4_svri_1400_reference(self):
        got = systemic_vascular_resistance_index(
            ICUROOM_MAP_MM_HG,
            ICUROOM_CI_L_MIN_M2,
            ICUROOM_CVP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["svri_dynes_m2"], ICUROOM_SVRI_DYNES)
        self.assertEqual(got["svri_wood_units_m2"], Fraction(35, 2))
        self.assertEqual(
            got["formula"], "SVRI = 80 * (MAP - RAP) / CI"
        )

    def test_bd_edwards_lidco_deranged_pmc_svri_formula(self):
        got = systemic_vascular_resistance_index("30", "3.5", "5")
        bd = Fraction(80) * (Fraction(30) - Fraction(5)) / Fraction("3.5")
        self.assertEqual(got["svri_dynes_m2"], bd)
        self.assertEqual(BD_SVRI_NORMAL_LOW, EDWARDS_SVRI_NORMAL_LOW)
        self.assertEqual(BD_SVRI_NORMAL_HIGH, EDWARDS_SVRI_NORMAL_HIGH)
        self.assertEqual(BD_SVRI_NORMAL_LOW, LIDCO_SVRI_NORMAL_LOW)
        self.assertEqual(BD_SVRI_NORMAL_HIGH, LIDCO_SVRI_NORMAL_HIGH)
        self.assertEqual(BD_SVRI_NORMAL_LOW, DERANGED_SVRI_NORMAL_LOW)
        self.assertEqual(BD_SVRI_NORMAL_HIGH, DERANGED_SVRI_NORMAL_HIGH)
        self.assertEqual(BD_SVRI_NORMAL_LOW, PMC_SVRI_NORMAL_LOW)
        self.assertEqual(BD_SVRI_NORMAL_HIGH, PMC_SVRI_NORMAL_HIGH)
        self.assertEqual(YALE_SVRI_NORMAL_LOW, Fraction(1500))
        self.assertEqual(YALE_SVRI_NORMAL_HIGH, Fraction(2400))

    def test_calcengines_85_6_5_5_1_9_svri_2183_reference(self):
        cardiac_index = CALCENGINES_CO_L_MIN / CALCENGINES_BSA_M2
        self.assertEqual(cardiac_index, Fraction(55, 19))
        self.assertLessEqual(
            abs(cardiac_index - CALCENGINES_CI),
            CALCENGINES_CI_TOLERANCE,
        )
        svr_dynes = (
            Fraction(80)
            * (CALCENGINES_MAP_MM_HG - CALCENGINES_CVP_MM_HG)
            / CALCENGINES_CO_L_MIN
        )
        self.assertEqual(svr_dynes, Fraction(12640, 11))
        self.assertLessEqual(
            abs(svr_dynes - CALCENGINES_SVR_DYNES),
            CALCENGINES_SVR_TOLERANCE,
        )
        from_ci = systemic_vascular_resistance_index(
            CALCENGINES_MAP_MM_HG,
            cardiac_index,
            CALCENGINES_CVP_MM_HG,
        )
        from_svr = systemic_vascular_resistance_index_from_svr(
            svr_dynes, CALCENGINES_BSA_M2
        )
        published_product = systemic_vascular_resistance_index_from_svr(
            CALCENGINES_SVR_DYNES, CALCENGINES_BSA_M2
        )
        self.assertEqual(from_ci["label"], "computed")
        self.assertEqual(from_svr["label"], "computed")
        self.assertEqual(from_svr["evidence_ladder_max"], "simulated")
        self.assertEqual(from_ci["svri_dynes_m2"], Fraction(120080, 55))
        self.assertEqual(from_svr["svri_dynes_m2"], from_ci["svri_dynes_m2"])
        self.assertEqual(from_svr["formula"], "SVRI = SVR * BSA")
        self.assertLessEqual(
            abs(from_ci["svri_dynes_m2"] - CALCENGINES_SVRI_DYNES),
            CALCENGINES_SVRI_TOLERANCE,
        )
        self.assertEqual(
            published_product["svri_dynes_m2"], Fraction(21831, 10)
        )

    def test_recovered_cardiac_index_matches_published_ci(self):
        got = systemic_vascular_resistance_index(
            ICUROOM_MAP_MM_HG,
            ICUROOM_CI_L_MIN_M2,
            ICUROOM_CVP_MM_HG,
        )
        recovered = cardiac_index_from_svri(
            ICUROOM_MAP_MM_HG,
            got["svri_dynes_m2"],
            ICUROOM_CVP_MM_HG,
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(
            recovered["cardiac_index_l_min_m2"], ICUROOM_CI_L_MIN_M2
        )
        self.assertEqual(
            recovered["formula"], "CI = 80 * (MAP - RAP) / SVRI"
        )

    def test_fraction_strings_are_accepted(self):
        got = systemic_vascular_resistance_index("30", "7/2", "5")
        self.assertEqual(got["svri_dynes_m2"], Fraction(4000, 7))
        classroom = systemic_vascular_resistance_index("80", "4", "10")
        self.assertEqual(classroom["svri_dynes_m2"], Fraction(1400))

    def test_bad_input_refused(self):
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(-30, "3.5", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(30, 0, 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(30, "3.5", -1)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(5, "3.5", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(30.0, "3.5", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(True, "3.5", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index(None, "3.5", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index("30", "not-a-fraction", 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index_from_svr(-1, "1.64")
        with self.assertRaises(SystemicVascularResistanceIndexError):
            systemic_vascular_resistance_index_from_svr("571", 0)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            cardiac_index_from_svri(30, 0, 5)
        with self.assertRaises(SystemicVascularResistanceIndexError):
            cardiac_index_from_svri(5, "571", 5)


if __name__ == "__main__":
    unittest.main()
