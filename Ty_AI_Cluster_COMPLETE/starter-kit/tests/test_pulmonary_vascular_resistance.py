"""Pulmonary vascular resistance physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.pulmonary_vascular_resistance import (  # noqa: E402
    BEACHEY_CO_L_MIN,
    BEACHEY_MEAN_PAP_MM_HG,
    BEACHEY_PCWP_MM_HG,
    BEACHEY_PVR_DYNES,
    BEACHEY_PVR_WOOD,
    DES_JARDINS_CO_L_MIN,
    DES_JARDINS_PA_MM_HG,
    DES_JARDINS_PCWP_MM_HG,
    DES_JARDINS_PVR_DYNES,
    DES_JARDINS_PVR_NORMAL_HIGH_DYNES,
    DES_JARDINS_PVR_NORMAL_LOW_DYNES,
    PulmonaryVascularResistanceError,
    STATPEARLS_PVR_NORMAL_HIGH_DYNES,
    STATPEARLS_PVR_NORMAL_HIGH_WOOD,
    STATPEARLS_PVR_NORMAL_LOW_DYNES,
    STATPEARLS_PVR_NORMAL_LOW_WOOD,
    pap_from_cardiac_output_pvr_and_pvp,
    pulmonary_vascular_resistance,
    vascular_resistance,
)

# OpenStax Anatomy and Physiology 2e, section 20.2.
# Checkable copy:
# https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance
# Resistance = delta_P / blood_flow.

# Beachey, Respiratory Care Anatomy and Physiology, Chapter 6,
# Pulmonary Blood Flow.
# Checkable copy:
# https://clinicalgate.com/2015/06/12/pulmonary-blood-flow/
# CO 5 L/min, mean PAP 14 mm Hg, PCWP 8 mm Hg. Published PVR
# 1.2 mm Hg/(L/min) = 96 dynes s cm^-5.

# Des Jardins, Cardiopulmonary Anatomy and Physiology, 5th ed.,
# Chapter 15.
# Checkable course copy:
# https://quizlet.com/14862329/rt-3005-cardiopulmonary-a-p-hemodynamic-measurements-flash-cards/
# PA 15 mm Hg, PCWP 5 mm Hg, CO 5 L/min. Published PVR
# 160 dynes s cm^-5. Table 15-2 normal PVR 20-120 dynes.

# Medscape, Cardiac Formulas.
# Checkable copy:
# https://emedicine.medscape.com/article/2172353-overview
# PVR = (mean PAP - mean PCWP) * 80 / CO.

# StatPearls, Physiology, Pulmonary Vascular Resistance.
# Checkable copy:
# https://www.ncbi.nlm.nih.gov/books/NBK554380/
# Ohm's-law model. Normal 0.25-1.6 Wood units and 37-250 dynes.

# Klabunde, CV Pharmacology, Pulmonary Arterial Pressure.
# Checkable copy:
# https://cvpharmacology.com/clinical-topics/pulmonary-hypertension
# PAP = (CO * PVR) + PVP. PVP is estimated by PCWP.

# McGraw Hill Critical Care, Chapter 114, Formulas.
# Checkable copy:
# https://accessanesthesiology.mhmedical.com/content.aspx?bookid=1944&sectionid=143523327
# PVR = (MPAP - PAWP) / CO * 80. Published normal <250 dynes.


class TestPulmonaryVascularResistanceCalculator(unittest.TestCase):
    def test_beachey_14_8_5_pvr_1_2_and_96_reference(self):
        got = pulmonary_vascular_resistance(
            BEACHEY_MEAN_PAP_MM_HG,
            BEACHEY_CO_L_MIN,
            BEACHEY_PCWP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["pvr_wood_units"], BEACHEY_PVR_WOOD)
        self.assertEqual(got["pvr_dynes"], BEACHEY_PVR_DYNES)
        self.assertEqual(got["pvr_wood_units"], Fraction(6, 5))
        self.assertGreaterEqual(
            got["pvr_dynes"], DES_JARDINS_PVR_NORMAL_LOW_DYNES
        )
        self.assertLessEqual(
            got["pvr_dynes"], DES_JARDINS_PVR_NORMAL_HIGH_DYNES
        )
        self.assertGreaterEqual(
            got["pvr_wood_units"], STATPEARLS_PVR_NORMAL_LOW_WOOD
        )
        self.assertLessEqual(
            got["pvr_wood_units"], STATPEARLS_PVR_NORMAL_HIGH_WOOD
        )
        self.assertGreaterEqual(
            got["pvr_dynes"], STATPEARLS_PVR_NORMAL_LOW_DYNES
        )
        self.assertLessEqual(
            got["pvr_dynes"], STATPEARLS_PVR_NORMAL_HIGH_DYNES
        )

    def test_des_jardins_15_5_5_pvr_160_reference(self):
        got = pulmonary_vascular_resistance(
            DES_JARDINS_PA_MM_HG,
            DES_JARDINS_CO_L_MIN,
            DES_JARDINS_PCWP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["pvr_wood_units"], Fraction(2))
        self.assertEqual(got["pvr_dynes"], DES_JARDINS_PVR_DYNES)

    def test_openstax_resistance_equals_delta_p_over_flow(self):
        got = vascular_resistance(
            BEACHEY_MEAN_PAP_MM_HG - BEACHEY_PCWP_MM_HG,
            BEACHEY_CO_L_MIN,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["resistance_wood_units"], BEACHEY_PVR_WOOD)
        self.assertEqual(got["resistance_dynes"], BEACHEY_PVR_DYNES)

    def test_klabunde_pap_equals_co_times_pvr_plus_pvp(self):
        pvr = pulmonary_vascular_resistance(
            BEACHEY_MEAN_PAP_MM_HG,
            BEACHEY_CO_L_MIN,
            BEACHEY_PCWP_MM_HG,
        )
        recovered = pap_from_cardiac_output_pvr_and_pvp(
            BEACHEY_CO_L_MIN, pvr["pvr_wood_units"], BEACHEY_PCWP_MM_HG
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(recovered["mean_pap_mm_hg"], BEACHEY_MEAN_PAP_MM_HG)

    def test_medscape_dynes_formula_matches_beachey(self):
        got = pulmonary_vascular_resistance("14", "5", "8")
        medscape = (
            (Fraction(14) - Fraction(8)) * Fraction(80) / Fraction(5)
        )
        self.assertEqual(got["pvr_dynes"], medscape)
        self.assertEqual(got["pvr_dynes"], Fraction(96))
        mcgraw = (
            Fraction(80)
            * (Fraction(15) - Fraction(5))
            / Fraction(5)
        )
        des = pulmonary_vascular_resistance(15, 5, 5)
        self.assertEqual(des["pvr_dynes"], mcgraw)
        self.assertEqual(des["pvr_dynes"], Fraction(160))

    def test_fraction_strings_are_accepted(self):
        got = pulmonary_vascular_resistance("14", "5", "8")
        self.assertEqual(got["pvr_wood_units"], Fraction(6, 5))
        halved = pulmonary_vascular_resistance("15", "5/1", "5")
        self.assertEqual(halved["pvr_dynes"], Fraction(160))

    def test_bad_input_refused(self):
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(-14, 5, 8)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(14, 0, 8)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(14, 5, -1)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(8, 5, 8)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(14.0, 5, 8)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance(True, 5, 8)
        with self.assertRaises(PulmonaryVascularResistanceError):
            vascular_resistance(None, 5)
        with self.assertRaises(PulmonaryVascularResistanceError):
            pulmonary_vascular_resistance("14", "not-a-fraction", 8)


if __name__ == "__main__":
    unittest.main()
