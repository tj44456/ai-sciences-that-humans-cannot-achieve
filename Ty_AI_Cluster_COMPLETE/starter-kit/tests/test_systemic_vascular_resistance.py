"""Systemic vascular resistance physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.systemic_vascular_resistance import (  # noqa: E402
    NURSINGCENTER_CO_L_MIN,
    NURSINGCENTER_CVP_MM_HG,
    NURSINGCENTER_MAP_MM_HG,
    NURSINGCENTER_SVR_DYNES,
    OPENSTAX_CO_L_MIN,
    OPENSTAX_MAP_MM_HG,
    OPENSTAX_SVR_NORMAL_HIGH_DYNES,
    OPENSTAX_SVR_NORMAL_LOW_DYNES,
    SystemicVascularResistanceError,
    map_from_cardiac_output_and_svr,
    systemic_vascular_resistance,
    vascular_resistance,
)

# OpenStax Anatomy and Physiology 2e, section 20.2.
# Checkable copy:
# https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance
# Resistance = delta_P / blood_flow.
# Typical MAP approximation for 120/80 is 93.33 mm Hg.

# OpenStax Anatomy and Physiology 2e, section 19.4.
# Checkable copy:
# https://openstax.org/books/anatomy-and-physiology-2e/pages/19-4-cardiac-physiology
# Resting cardiac output 5.25 L/min.

# OpenStax Pharmacology for Nurses, section 16.2.
# Checkable copy:
# https://openstax.org/books/pharmacology/pages/16-2-pumping-action-of-the-heart
# MAP = cardiac output * systemic vascular resistance.

# Klabunde, CV Physiology, Systemic Vascular Resistance.
# Checkable copy:
# https://cvphysiology.com/blood-pressure/bp021
# SVR = (MAP - CVP) / CO. Simplified SVR ~= MAP / CO when CVP
# is near 0 mm Hg.

# NursingCenter, Systemic Vascular Resistance.
# Checkable copy:
# https://www.nursingcenter.com/blogs-plus/blogs/blogs-post/systemic-vascular-resistance
# MAP 68 mm Hg, CVP 12 mm Hg, CO 4.3 L/min. Published SVR
# 1042 dynes/sec/cm^-5. Exact arithmetic gives 44800/43 =
# 1041.860... The published 1042 is rounded to the nearest
# dyne, so the stated tolerance is 0.5 dynes.

# Medscape, Cardiac Formulas.
# Checkable copy:
# https://emedicine.medscape.com/article/2172353-overview
# SVR = (MAP - mean right atrial pressure) * 80 / CO.

# OpenStax Medical-Surgical Nursing, section 35.2, Table 35.2.
# Checkable copy:
# https://openstax.org/books/medical-surgical-nursing/pages/35-2-cardiovascular-concerns
# Published normal SVR range 800-1200 dynes/sec/cm^-5.
# Right atrial pressure and central venous pressure are
# interchangeable terms.

NURSINGCENTER_SVR_TOLERANCE_DYNES = Fraction(1, 2)


class TestSystemicVascularResistanceCalculator(unittest.TestCase):
    def test_nursingcenter_68_12_4_3_svr_1042_reference(self):
        got = systemic_vascular_resistance(
            NURSINGCENTER_MAP_MM_HG,
            NURSINGCENTER_CO_L_MIN,
            NURSINGCENTER_CVP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["svr_dynes"], Fraction(44800, 43))
        self.assertLessEqual(
            abs(got["svr_dynes"] - NURSINGCENTER_SVR_DYNES),
            NURSINGCENTER_SVR_TOLERANCE_DYNES,
        )
        self.assertGreaterEqual(
            got["svr_dynes"], OPENSTAX_SVR_NORMAL_LOW_DYNES
        )
        self.assertLessEqual(
            got["svr_dynes"], OPENSTAX_SVR_NORMAL_HIGH_DYNES
        )

    def test_openstax_resistance_equals_delta_p_over_flow(self):
        got = vascular_resistance(OPENSTAX_MAP_MM_HG, OPENSTAX_CO_L_MIN)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(
            got["resistance_wood_units"],
            OPENSTAX_MAP_MM_HG / OPENSTAX_CO_L_MIN,
        )
        self.assertEqual(
            got["resistance_dynes"],
            Fraction(80) * OPENSTAX_MAP_MM_HG / OPENSTAX_CO_L_MIN,
        )

    def test_klabunde_cvp_zero_matches_simplified_map_over_co(self):
        got = systemic_vascular_resistance(
            OPENSTAX_MAP_MM_HG, OPENSTAX_CO_L_MIN, 0
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(
            got["svr_wood_units"], got["simplified_svr_wood_units"]
        )
        self.assertEqual(
            got["svr_wood_units"], OPENSTAX_MAP_MM_HG / OPENSTAX_CO_L_MIN
        )

    def test_pharmacology_map_equals_co_times_svr(self):
        svr = systemic_vascular_resistance(
            OPENSTAX_MAP_MM_HG, OPENSTAX_CO_L_MIN
        )
        recovered = map_from_cardiac_output_and_svr(
            OPENSTAX_CO_L_MIN, svr["svr_wood_units"]
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(recovered["map_mm_hg"], OPENSTAX_MAP_MM_HG)

    def test_medscape_dynes_formula_matches_nursingcenter(self):
        got = systemic_vascular_resistance("68", "4.3", "12")
        medscape = (
            Fraction(80)
            * (Fraction(68) - Fraction(12))
            / Fraction("4.3")
        )
        self.assertEqual(got["svr_dynes"], medscape)
        self.assertEqual(got["svr_wood_units"], Fraction(56, 1) / Fraction("4.3"))

    def test_fraction_strings_are_accepted(self):
        got = systemic_vascular_resistance("68", "43/10", "12")
        self.assertEqual(got["svr_dynes"], Fraction(44800, 43))
        simplified = systemic_vascular_resistance("280/3", "21/4")
        self.assertEqual(
            simplified["svr_wood_units"], Fraction(280, 3) / Fraction(21, 4)
        )

    def test_bad_input_refused(self):
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(-68, "4.3", 12)
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(68, 0, 12)
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(68, "4.3", -1)
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(12, "4.3", 12)
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(68.0, "4.3", 12)
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance(True, "4.3", 12)
        with self.assertRaises(SystemicVascularResistanceError):
            vascular_resistance(None, "5.25")
        with self.assertRaises(SystemicVascularResistanceError):
            systemic_vascular_resistance("68", "not-a-fraction", 12)


if __name__ == "__main__":
    unittest.main()
