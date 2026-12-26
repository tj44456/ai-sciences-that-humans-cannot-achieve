"""Pulmonary-vascular-resistance-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.pulmonary_vascular_resistance_index import (  # noqa: E402
    ACADEMY_BSA_M2,
    ACADEMY_CI_L_MIN_M2,
    ACADEMY_CO_L_MIN,
    ACADEMY_MPAP_MM_HG,
    ACADEMY_PAWP_MM_HG,
    ACADEMY_PVR_WOOD,
    ACADEMY_PVRI_DYNES,
    ACADEMY_PVRI_WOOD,
    BD_PVRI_NORMAL_HIGH,
    BD_PVRI_NORMAL_LOW,
    CALCENGINES_BSA_M2,
    CALCENGINES_CO_L_MIN,
    CALCENGINES_MPAP_MM_HG,
    CALCENGINES_PAWP_MM_HG,
    CALCENGINES_PVR_DYNES,
    CALCENGINES_PVR_WOOD,
    CALCENGINES_PVRI_DYNES,
    CALCENGINES_PVRI_WOOD,
    EDWARDS_PVRI_NORMAL_HIGH,
    EDWARDS_PVRI_NORMAL_LOW,
    LIDCO_PVRI_NORMAL_HIGH,
    LIDCO_PVRI_NORMAL_LOW,
    NEOCARDIO_CI_L_MIN_M2,
    NEOCARDIO_LAP_MM_HG,
    NEOCARDIO_MPAP_MM_HG,
    NEOCARDIO_PVRI_DYNES,
    NEOCARDIO_PVRI_WOOD,
    PMC_PVRI_NORMAL_HIGH,
    PMC_PVRI_NORMAL_LOW,
    YALE_PVRI_NORMAL_HIGH,
    YALE_PVRI_NORMAL_LOW,
    PulmonaryVascularResistanceIndexError,
    cardiac_index_from_pvri,
    pulmonary_vascular_resistance_index,
    pulmonary_vascular_resistance_index_from_pvr,
)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# Checkable copy:
# https://www.bd.com/content/dam/bd-assets/na/advanced-patient-monitoring/web-published/us-education-assets/normal-hemodynamic-parameters-and-lab-values.pdf
# PVRI = [(MPAP - PAOP)/CI] x 80. Published normal range
# 255-285 dynes/sec/cm^-5/m^2.

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# Checkable copy:
# https://assets-us-01.kc-usercontent.com/6239a81e-8f0f-0040-a1df-b4932a10f6ae/7d18b032-db66-4576-8a6a-813f415b099b/Edwards%20Quick%20Guide%20-%205th%20edition.pdf
# PVRI = MPAP-PAOP x 80 / CI. Published normal range
# 255-285 dynes/sec/cm^-5/m^2.

# LiDCO, Normal Hemodynamic Parameters.
# Checkable copy:
# https://www.lidco.com/education/normal-hemodynamic-parameters/
# PVRI = 80 x (MPAP - PAWP)/CI. Published normal range
# 255-285 dynes sec/cm^5/m^2.

# Deranged Physiology, derived values from cardiac output
# measurement devices.
# Checkable copy:
# https://derangedphysiology.com/main/cicm-primary-exam/cardiovascular-system/Chapter-812/derived-values-cardiac-output-measurement-devices
# PVRI = 80 x (MPAP - PAWP) / CI.

# Am J Cardiovasc Dis, right heart catheterization review.
# Checkable copy:
# https://pmc.ncbi.nlm.nih.gov/articles/PMC10352814/
# PVRI = 80 x (MPAP-PCWP)/CI. Published normal range
# 255-285 dynes sec/cm^5/m^2.

# Yale School of Medicine PICU hemodynamic table.
# Checkable copy:
# https://medicine.yale.edu/download-file/a534bf80-29c0-4422-ac9f-5c8899d24686/
# PVRI = [(PAP-PAOP)(80)]/CI. Published adult range 250-400.

# Cardiovascular Diagnosis and Therapy, hemodynamic indices
# in pulmonary hypertension.
# Checkable copy:
# https://pmc.ncbi.nlm.nih.gov/articles/PMC9622402/
# PVRI = (mPAP - PAWP)/CI or PVRI = PVR x BSA.

# NeoCardio Lab, Physiology Definitions.
# Checkable copy:
# https://www.neocardiolab.com/tnecho-and-neonatal-hemodynamics/physiology-definitions
# Published mPAP 15 mm Hg, LAP 5 mm Hg, CI 3.5 L/min/m^2.
# Published PVRI (15-5)/3.5 x 80 ~= 229 dyn s cm^-5 m^2
# and ~= 2.9 Wood Units m^2. Exact arithmetic gives 1600/7
# dynes and 20/7 Wood units. The published 229 is rounded
# to the nearest integer, so the stated dynes tolerance is
# 0.5. The published Wood value 2.9 is rounded to one
# decimal, so the stated Wood tolerance is 0.05.
NEOCARDIO_PVRI_DYNES_TOLERANCE = Fraction(1, 2)
NEOCARDIO_PVRI_WOOD_TOLERANCE = Fraction(5, 100)

# Calculator Academy, Pulmonary Vascular Resistance calculator.
# Checkable copy:
# https://calculator.academy/pulmonary-vascular-resistance-calculator/
# Published mPAP 25 mm Hg, PAWP 10 mm Hg, CI 2.5 L/min/m^2.
# Published PVRI 6 WU m^2, or 480 dyn s cm^-5 m^2. Same
# result from CO 5 L/min and BSA 2 m^2, also PVR 3 x BSA 2.

# CalcEngines, Pulmonary Vascular Resistance calculator.
# Checkable copy:
# https://calcengines.com/medical/haemodynamics/pulmonary-vascular-resistance-calculator/
# Published mPAP 32 mm Hg, PAWP 10 mm Hg, CO 4.5 L/min,
# BSA 1.9 m^2. Published PVR 4.89 Wood units and 391 dynes.
# Published PVRI 9.29 Wood units m^2 and 743 dynes m^2.
# Exact CI is 45/19. Exact PVR is 44/9 Wood units and
# 3520/9 dynes. Exact PVRI is 418/45 Wood units m^2 and
# 6688/9 dynes m^2. The published PVR 4.89 is rounded to
# two decimals, so the stated Wood tolerance is 0.005.
# The published 391 is rounded to the nearest dyne, so
# the stated PVR dynes tolerance is 0.2. The published
# PVRI 9.29 is rounded to two decimals, so the stated
# PVRI Wood tolerance is 0.005. The published 743 is
# rounded to the nearest integer, so the stated PVRI
# dynes tolerance is 0.2.
CALCENGINES_PVR_WOOD_TOLERANCE = Fraction(5, 1000)
CALCENGINES_PVR_DYNES_TOLERANCE = Fraction(2, 10)
CALCENGINES_PVRI_WOOD_TOLERANCE = Fraction(5, 1000)
CALCENGINES_PVRI_DYNES_TOLERANCE = Fraction(2, 10)


class TestPulmonaryVascularResistanceIndexCalculator(unittest.TestCase):
    def test_neocardio_15_5_3_5_pvri_229_reference(self):
        got = pulmonary_vascular_resistance_index(
            NEOCARDIO_MPAP_MM_HG,
            NEOCARDIO_CI_L_MIN_M2,
            NEOCARDIO_LAP_MM_HG,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["pvri_dynes_m2"], Fraction(1600, 7))
        self.assertEqual(got["pvri_wood_units_m2"], Fraction(20, 7))
        self.assertLessEqual(
            abs(got["pvri_dynes_m2"] - NEOCARDIO_PVRI_DYNES),
            NEOCARDIO_PVRI_DYNES_TOLERANCE,
        )
        self.assertLessEqual(
            abs(got["pvri_wood_units_m2"] - NEOCARDIO_PVRI_WOOD),
            NEOCARDIO_PVRI_WOOD_TOLERANCE,
        )

    def test_academy_25_10_2_5_pvri_6_and_480_reference(self):
        got = pulmonary_vascular_resistance_index(
            ACADEMY_MPAP_MM_HG,
            ACADEMY_CI_L_MIN_M2,
            ACADEMY_PAWP_MM_HG,
        )
        cardiac_index = ACADEMY_CO_L_MIN / ACADEMY_BSA_M2
        from_co_bsa = pulmonary_vascular_resistance_index(
            ACADEMY_MPAP_MM_HG,
            cardiac_index,
            ACADEMY_PAWP_MM_HG,
        )
        pvr_dynes = Fraction(80) * ACADEMY_PVR_WOOD
        from_pvr = pulmonary_vascular_resistance_index_from_pvr(
            pvr_dynes, ACADEMY_BSA_M2
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(cardiac_index, ACADEMY_CI_L_MIN_M2)
        self.assertEqual(got["pvri_wood_units_m2"], ACADEMY_PVRI_WOOD)
        self.assertEqual(got["pvri_dynes_m2"], ACADEMY_PVRI_DYNES)
        self.assertEqual(from_co_bsa["pvri_dynes_m2"], ACADEMY_PVRI_DYNES)
        self.assertEqual(from_pvr["pvri_dynes_m2"], ACADEMY_PVRI_DYNES)
        self.assertEqual(from_pvr["formula"], "PVRI = PVR * BSA")
        self.assertEqual(
            got["formula"], "PVRI = 80 * (mean PAP - PAWP) / CI"
        )

    def test_bd_edwards_lidco_pmc_pvri_formula(self):
        got = pulmonary_vascular_resistance_index("15", "3.5", "5")
        bd = Fraction(80) * (Fraction(15) - Fraction(5)) / Fraction("3.5")
        self.assertEqual(got["pvri_dynes_m2"], bd)
        self.assertEqual(BD_PVRI_NORMAL_LOW, EDWARDS_PVRI_NORMAL_LOW)
        self.assertEqual(BD_PVRI_NORMAL_HIGH, EDWARDS_PVRI_NORMAL_HIGH)
        self.assertEqual(BD_PVRI_NORMAL_LOW, LIDCO_PVRI_NORMAL_LOW)
        self.assertEqual(BD_PVRI_NORMAL_HIGH, LIDCO_PVRI_NORMAL_HIGH)
        self.assertEqual(BD_PVRI_NORMAL_LOW, PMC_PVRI_NORMAL_LOW)
        self.assertEqual(BD_PVRI_NORMAL_HIGH, PMC_PVRI_NORMAL_HIGH)
        self.assertEqual(YALE_PVRI_NORMAL_LOW, Fraction(250))
        self.assertEqual(YALE_PVRI_NORMAL_HIGH, Fraction(400))

    def test_calcengines_32_10_4_5_1_9_pvri_743_reference(self):
        cardiac_index = CALCENGINES_CO_L_MIN / CALCENGINES_BSA_M2
        self.assertEqual(cardiac_index, Fraction(45, 19))
        pvr_wood = (
            CALCENGINES_MPAP_MM_HG - CALCENGINES_PAWP_MM_HG
        ) / CALCENGINES_CO_L_MIN
        pvr_dynes = Fraction(80) * pvr_wood
        self.assertEqual(pvr_wood, Fraction(44, 9))
        self.assertEqual(pvr_dynes, Fraction(3520, 9))
        self.assertLessEqual(
            abs(pvr_wood - CALCENGINES_PVR_WOOD),
            CALCENGINES_PVR_WOOD_TOLERANCE,
        )
        self.assertLessEqual(
            abs(pvr_dynes - CALCENGINES_PVR_DYNES),
            CALCENGINES_PVR_DYNES_TOLERANCE,
        )
        from_ci = pulmonary_vascular_resistance_index(
            CALCENGINES_MPAP_MM_HG,
            cardiac_index,
            CALCENGINES_PAWP_MM_HG,
        )
        from_pvr = pulmonary_vascular_resistance_index_from_pvr(
            pvr_dynes, CALCENGINES_BSA_M2
        )
        published_product = pulmonary_vascular_resistance_index_from_pvr(
            CALCENGINES_PVR_DYNES, CALCENGINES_BSA_M2
        )
        self.assertEqual(from_ci["label"], "computed")
        self.assertEqual(from_pvr["label"], "computed")
        self.assertEqual(from_pvr["evidence_ladder_max"], "simulated")
        self.assertEqual(from_ci["pvri_wood_units_m2"], Fraction(418, 45))
        self.assertEqual(from_ci["pvri_dynes_m2"], Fraction(6688, 9))
        self.assertEqual(from_pvr["pvri_dynes_m2"], from_ci["pvri_dynes_m2"])
        self.assertEqual(from_pvr["formula"], "PVRI = PVR * BSA")
        self.assertLessEqual(
            abs(from_ci["pvri_wood_units_m2"] - CALCENGINES_PVRI_WOOD),
            CALCENGINES_PVRI_WOOD_TOLERANCE,
        )
        self.assertLessEqual(
            abs(from_ci["pvri_dynes_m2"] - CALCENGINES_PVRI_DYNES),
            CALCENGINES_PVRI_DYNES_TOLERANCE,
        )
        self.assertEqual(
            published_product["pvri_dynes_m2"], Fraction(7429, 10)
        )

    def test_recovered_cardiac_index_matches_published_ci(self):
        got = pulmonary_vascular_resistance_index(
            ACADEMY_MPAP_MM_HG,
            ACADEMY_CI_L_MIN_M2,
            ACADEMY_PAWP_MM_HG,
        )
        recovered = cardiac_index_from_pvri(
            ACADEMY_MPAP_MM_HG,
            got["pvri_dynes_m2"],
            ACADEMY_PAWP_MM_HG,
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(
            recovered["cardiac_index_l_min_m2"], ACADEMY_CI_L_MIN_M2
        )
        self.assertEqual(
            recovered["formula"], "CI = 80 * (mean PAP - PAWP) / PVRI"
        )

    def test_fraction_strings_are_accepted(self):
        got = pulmonary_vascular_resistance_index("15", "7/2", "5")
        self.assertEqual(got["pvri_dynes_m2"], Fraction(1600, 7))
        classroom = pulmonary_vascular_resistance_index("25", "5/2", "10")
        self.assertEqual(classroom["pvri_dynes_m2"], Fraction(480))

    def test_bad_input_refused(self):
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(-15, "3.5", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(15, 0, 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(15, "3.5", -1)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(5, "3.5", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(15.0, "3.5", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(True, "3.5", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index(None, "3.5", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index("15", "not-a-fraction", 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index_from_pvr(-1, "1.64")
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            pulmonary_vascular_resistance_index_from_pvr("229", 0)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            cardiac_index_from_pvri(15, 0, 5)
        with self.assertRaises(PulmonaryVascularResistanceIndexError):
            cardiac_index_from_pvri(5, "229", 5)


if __name__ == "__main__":
    unittest.main()
