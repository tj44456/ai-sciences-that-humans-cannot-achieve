"""Right-ventricular-stroke-work-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.right_ventricular_stroke_work_index import (  # noqa: E402
    BD_RVSWI_NORMAL_HIGH,
    BD_RVSWI_NORMAL_LOW,
    CIVETTA_RVSWI_NORMAL_HIGH,
    CIVETTA_RVSWI_NORMAL_LOW,
    EDWARDS_RVSWI_NORMAL_HIGH,
    EDWARDS_RVSWI_NORMAL_LOW,
    GUIDE_CI_L_MIN_M2,
    GUIDE_HR_BPM,
    GUIDE_MPAP_MM_HG,
    GUIDE_RAP_MM_HG,
    GUIDE_RVSWI,
    GUIDE_RVSWI_MMHG_ML_M2,
    GUIDE_SVI_ML_M2,
    LIDCO_RVSWI_NORMAL_HIGH,
    LIDCO_RVSWI_NORMAL_LOW,
    MCGRAW_RVSWI_NORMAL_HIGH,
    MCGRAW_RVSWI_NORMAL_LOW,
    MENDEL_HIGH_G_M,
    MENDEL_HIGH_MMHG_L,
    MENDEL_LOW_G_M,
    MENDEL_LOW_MMHG_L,
    WORK_FACTOR,
    YALE_RVSWI_NORMAL_HIGH,
    YALE_RVSWI_NORMAL_LOW,
    RightVentricularStrokeWorkIndexError,
    right_ventricular_stroke_work,
    right_ventricular_stroke_work_index,
    right_ventricular_stroke_work_index_from_work,
    rvswi_g_m_from_mmhg_l,
    stroke_volume_index_from_ci_hr,
    stroke_volume_index_from_rvswi,
)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# Checkable copy:
# https://www.bd.com/content/dam/bd-assets/na/advanced-patient-monitoring/web-published/us-education-assets/normal-hemodynamic-parameters-and-lab-values.pdf
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 g-m/m^2/beat.

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# Checkable copy:
# https://assets-us-01.kc-usercontent.com/6239a81e-8f0f-0040-a1df-b4932a10f6ae/7d18b032-db66-4576-8a6a-813f415b099b/Edwards%20Quick%20Guide%20-%205th%20edition.pdf
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 g-m/m^2/beat.

# LiDCO, Normal Hemodynamic Parameters.
# Checkable copy:
# https://www.lidco.com/education/normal-hemodynamic-parameters/
# RVSWI = SVI x (MPAP - RAP) x 0.0136. Published normal
# range 5-10 gm-m/m^2/beat. RVSW = SV x (MPAP - RAP) x
# 0.0136, range 8-16 gm-m/beat.

# Deranged Physiology, derived values from cardiac output
# measurement devices.
# Checkable copy:
# https://derangedphysiology.com/main/cicm-primary-exam/cardiovascular-system/Chapter-812/derived-values-cardiac-output-measurement-devices
# RVSWI = SVI x (MPAP - CVP) x 0.0136.

# Edwards HemoSphere operator manual, calculated parameters.
# Checkable copy:
# https://eifu.edwards.com/eifu/5970f1b346e0fb00015e5f4d/DOC-0167253A.pdf
# RVSWI = SVI x (MPAP - CVP) x 0.0136.

# Yale School of Medicine PICU hemodynamic table.
# Checkable copy:
# https://medicine.yale.edu/download-file/a534bf80-29c0-4422-ac9f-5c8899d24686/
# RVSWI = [1.36(PAP-CVP)(SVI)]/100. Published adult
# range 5-10.

# Civetta, Taylor, and Kirby, Critical Care, 4th edition,
# Chapter 18.
# Checkable copy:
# https://doctorlib.org/therapy/critical/18.html
# RVSWI = SVI x (MPAP - CVP) x 0.0136. Published normal
# range 7-12 g m/m^2.

# McGraw Hill, Critical Care, Chapter 114, Formulas.
# Checkable copy from the AccessMedicine listing:
# https://accessmedicine.mhmedical.com/content.aspx?bookid=1944&sectionid=143523327
# Right ventricular stroke work index
# SVI x (MPAP - RAP) x 0.0136, range 5-10 g m/m^2/beat.

# Cardiology Guide, Right Heart Cath and Hemodynamics.
# Checkable copy:
# https://cardiology.guide/library/guides/hemodynamics-waveforms/
# Synthetic case, not a personal measurement. Published
# PA 38/24, RA 16 mm Hg, CI 1.8 L/min/m^2, HR 90, SVI
# 20 mL/m^2, mPAP 29 mm Hg. Published RVSWI
# 260 mm Hg mL/m^2/beat, or 3.54 g-m/m^2/beat.
# Exact arithmetic gives 442/125. The published 3.54 is
# rounded to two decimals, so the stated tolerance is
# 0.005. The calculator uses the published SVI, mPAP,
# and RA values. It does not take height or weight.
GUIDE_RVSWI_TOLERANCE = Fraction(5, 1000)

# MendelMD, RVSWI Calculator.
# Checkable copy:
# https://www.mendelmd.com/calculators/rvswi
# Published low-value references 0.15-0.33 mm Hg L/m^2/beat
# correspond to 2.04-4.49 g-m/m^2/beat. Exact 0.15 * 13.6
# is 2.04. Exact 0.33 * 13.6 is 4.488. The published 4.49
# is rounded to two decimals, so the stated tolerance is
# 0.005.
MENDEL_HIGH_TOLERANCE = Fraction(5, 1000)


class TestRightVentricularStrokeWorkIndexCalculator(unittest.TestCase):
    def test_guide_20_29_16_rvswi_260_and_3_54_reference(self):
        got = right_ventricular_stroke_work_index(
            GUIDE_SVI_ML_M2, GUIDE_MPAP_MM_HG, GUIDE_RAP_MM_HG
        )
        svi = stroke_volume_index_from_ci_hr(
            GUIDE_CI_L_MIN_M2, GUIDE_HR_BPM
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(svi["stroke_volume_index_ml_m2"], GUIDE_SVI_ML_M2)
        self.assertEqual(got["rvswi_mmhg_ml_m2"], GUIDE_RVSWI_MMHG_ML_M2)
        self.assertEqual(got["rvswi_g_m_m2"], Fraction(442, 125))
        self.assertLessEqual(
            abs(got["rvswi_g_m_m2"] - GUIDE_RVSWI),
            GUIDE_RVSWI_TOLERANCE,
        )
        self.assertEqual(
            got["formula"], "RVSWI = SVI * (MPAP - RAP) * 0.0136"
        )

    def test_mendel_0_15_and_0_33_conversion_reference(self):
        low = rvswi_g_m_from_mmhg_l(MENDEL_LOW_MMHG_L)
        high = rvswi_g_m_from_mmhg_l(MENDEL_HIGH_MMHG_L)
        self.assertEqual(low["label"], "computed")
        self.assertEqual(low["evidence_ladder_max"], "simulated")
        self.assertEqual(low["rvswi_g_m_m2"], MENDEL_LOW_G_M)
        self.assertEqual(high["rvswi_g_m_m2"], Fraction(561, 125))
        self.assertLessEqual(
            abs(high["rvswi_g_m_m2"] - MENDEL_HIGH_G_M),
            MENDEL_HIGH_TOLERANCE,
        )
        self.assertEqual(
            low["formula"], "RVSWI_g = RVSWI_mmHg_L * 13.6"
        )

    def test_bd_edwards_lidco_yale_rvswi_formula(self):
        got = right_ventricular_stroke_work_index(20, 29, 16)
        yale = (
            Fraction(136, 100)
            * (Fraction(29) - Fraction(16))
            * Fraction(20)
            / 100
        )
        bd = Fraction(20) * (Fraction(29) - Fraction(16)) * WORK_FACTOR
        self.assertEqual(got["rvswi_g_m_m2"], bd)
        self.assertEqual(got["rvswi_g_m_m2"], yale)
        self.assertEqual(BD_RVSWI_NORMAL_LOW, EDWARDS_RVSWI_NORMAL_LOW)
        self.assertEqual(BD_RVSWI_NORMAL_HIGH, EDWARDS_RVSWI_NORMAL_HIGH)
        self.assertEqual(BD_RVSWI_NORMAL_LOW, LIDCO_RVSWI_NORMAL_LOW)
        self.assertEqual(BD_RVSWI_NORMAL_HIGH, LIDCO_RVSWI_NORMAL_HIGH)
        self.assertEqual(BD_RVSWI_NORMAL_LOW, MCGRAW_RVSWI_NORMAL_LOW)
        self.assertEqual(BD_RVSWI_NORMAL_HIGH, MCGRAW_RVSWI_NORMAL_HIGH)
        self.assertEqual(YALE_RVSWI_NORMAL_LOW, Fraction(5))
        self.assertEqual(YALE_RVSWI_NORMAL_HIGH, Fraction(10))
        self.assertEqual(CIVETTA_RVSWI_NORMAL_LOW, Fraction(7))
        self.assertEqual(CIVETTA_RVSWI_NORMAL_HIGH, Fraction(12))

    def test_lidco_rvsw_matches_indexed_identity(self):
        work = right_ventricular_stroke_work(40, 29, 16)
        indexed = right_ventricular_stroke_work_index(20, 29, 16)
        recovered = right_ventricular_stroke_work_index_from_work(
            work["rvsw_g_m"], 2
        )
        self.assertEqual(work["formula"], "RVSW = SV * (MPAP - RAP) * 0.0136")
        self.assertEqual(recovered["formula"], "RVSWI = RVSW / BSA")
        self.assertEqual(recovered["rvswi_g_m_m2"], indexed["rvswi_g_m_m2"])
        self.assertEqual(recovered["label"], "computed")

    def test_recovered_stroke_volume_index_matches_published_svi(self):
        got = right_ventricular_stroke_work_index(
            GUIDE_SVI_ML_M2, GUIDE_MPAP_MM_HG, GUIDE_RAP_MM_HG
        )
        recovered = stroke_volume_index_from_rvswi(
            got["rvswi_g_m_m2"], GUIDE_MPAP_MM_HG, GUIDE_RAP_MM_HG
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(
            recovered["stroke_volume_index_ml_m2"], GUIDE_SVI_ML_M2
        )
        self.assertEqual(
            recovered["formula"],
            "SVI = RVSWI / ((MPAP - RAP) * 0.0136)",
        )

    def test_fraction_strings_are_accepted(self):
        got = right_ventricular_stroke_work_index("20", "29", "16")
        self.assertEqual(got["rvswi_g_m_m2"], Fraction(442, 125))
        classroom = right_ventricular_stroke_work_index("40", "20", "5")
        self.assertEqual(classroom["rvswi_g_m_m2"], Fraction(816, 100))

    def test_bad_input_refused(self):
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(-20, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(20, 0, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(20, 29, -1)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(20, 16, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(20.0, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(True, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index(None, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index("20", "not-a-fraction", 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work(-40, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index_from_work(-1, "1.64")
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            right_ventricular_stroke_work_index_from_work("8", 0)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            stroke_volume_index_from_rvswi(0, 29, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            stroke_volume_index_from_rvswi("3.54", 16, 16)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            stroke_volume_index_from_ci_hr(0, 90)
        with self.assertRaises(RightVentricularStrokeWorkIndexError):
            rvswi_g_m_from_mmhg_l(-1)


if __name__ == "__main__":
    unittest.main()
