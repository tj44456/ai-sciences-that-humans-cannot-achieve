"""Stroke-volume-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.stroke_volume_index import (  # noqa: E402
    BD_SVI_NORMAL_HIGH,
    BD_SVI_NORMAL_LOW,
    CLASSROOM_BSA_M2,
    CLASSROOM_CO_L_MIN,
    CLASSROOM_HR_BPM,
    CLASSROOM_SECOND_BSA_M2,
    CLASSROOM_SECOND_CO_L_MIN,
    CLASSROOM_SECOND_HR_BPM,
    CLASSROOM_SECOND_SI,
    CLASSROOM_SI,
    CLASSROOM_SV_ML,
    EDWARDS_SVI_NORMAL_HIGH,
    EDWARDS_SVI_NORMAL_LOW,
    PMC_SVI_NORMAL_HIGH,
    PMC_SVI_NORMAL_LOW,
    SRAMEK_SI_NORMAL_HIGH,
    SRAMEK_SI_NORMAL_LOW,
    USCOM_BSA_M2,
    USCOM_SV_ML,
    USCOM_SVI,
    UTHSCSA_BSA_M2,
    UTHSCSA_CI,
    UTHSCSA_HR_BPM,
    UTHSCSA_SV_ML,
    YALE_SVI_NORMAL_HIGH,
    YALE_SVI_NORMAL_LOW,
    StrokeVolumeIndexError,
    stroke_volume_from_index,
    stroke_volume_index,
    stroke_volume_index_from_cardiac_index,
)

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# Checkable copy:
# https://assets-us-01.kc-usercontent.com/6239a81e-8f0f-0040-a1df-b4932a10f6ae/7d18b032-db66-4576-8a6a-813f415b099b/Edwards%20Quick%20Guide%20-%205th%20edition.pdf
# SVI = SV/BSA. Published normal range 33 to 47 mL/m^2/beat.
# Table also publishes SVI = CI/HR x 1000.

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# Checkable copy:
# https://www.bd.com/content/dam/bd-assets/na/advanced-patient-monitoring/web-published/us-education-assets/normal-hemodynamic-parameters-and-lab-values.pdf
# SVI = SV/BSA. Published normal range 33-47 mL/m^2/beat.

# Yale School of Medicine PICU hemodynamic table.
# Checkable copy:
# https://medicine.yale.edu/download-file/a534bf80-29c0-4422-ac9f-5c8899d24686/
# SVI = SV/BSA. Published adult range 30-65 mL/beat/m^2.

# Sramek, Hemodynamic Management.
# Checkable copy:
# http://ihs-global.org/HemodynamicManagement.html
# SI = SV / BSA. Published normal range 35 to 65 mL/beat/m^2.

# Smith, USCOM - What the numbers mean.
# Checkable copy:
# https://learnhemodynamics.com/The_USCOM_and_What_The_Numbers_Mean.pdf
# Published SV 95 mL and BSA 1.64 m^2 give published
# SVI 95/1.64 = 58 mL/m^2. Exact arithmetic gives 2375/41.
# The published 58 is rounded to the nearest integer, so the
# stated tolerance is 0.1.
USCOM_SVI_TOLERANCE = Fraction(1, 10)

# Classroom hemodynamic calculation published in respiratory-care
# course reviews.
# Checkable copies:
# https://quizlet.com/924509057/equations-for-chapter-11-and-12-flash-cards/
# https://quizlet.com/416274627/mv-ch-11-flash-cards/
# CO 4.5 L/min, HR 110 beats/min, BSA 1.3 m^2 give published
# SV 41 mL and SI 31.5 mL/m^2. Exact SV is 450/11. The published
# 41 mL is rounded to the nearest millilitre. SI from that
# published SV is 410/13. The published 31.5 is rounded to one
# decimal, so the stated tolerance is 0.05.
CLASSROOM_SI_TOLERANCE = Fraction(5, 100)

# Second classroom item from the same chapter-11/12 review.
# CO 3.7 L/min, HR 90 beats/min, BSA 1.7 m^2 give published
# stroke index 24 mL/m^2. Exact arithmetic gives 3700/153.
# The published 24 is rounded to the nearest integer, so the
# stated tolerance is 0.2.
CLASSROOM_SECOND_SI_TOLERANCE = Fraction(2, 10)

# UT Health San Antonio, Left and Right Ventricular Systolic
# Function.
# Checkable copy:
# https://lsom.uthscsa.edu/pulmonary-diseases/wp-content/uploads/sites/50/2022/11/1.1-LV-Function.pdf
# Published SV 46 mL, HR 88 bpm, BSA 1.62 m^2, and CI 2.50.
# The chapter publishes CI, not SVI. The identity uses those
# published inputs.

# Am J Cardiovasc Dis, right heart catheterization review.
# Checkable copy:
# https://pmc.ncbi.nlm.nih.gov/articles/PMC10352814/
# SVI = CI/HR x 1000. Published normal range 33-47.

# Deranged Physiology, derived values from cardiac output
# measurement devices.
# Checkable copy:
# https://derangedphysiology.com/main/cicm-primary-exam/cardiovascular-system/Chapter-812/derived-values-cardiac-output-measurement-devices
# SVI = CI / HR x 1000. Published normal range 33-47.


class TestStrokeVolumeIndexCalculator(unittest.TestCase):
    def test_uscom_95_over_1_64_svi_58_reference(self):
        got = stroke_volume_index(USCOM_SV_ML, USCOM_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(
            got["stroke_volume_index_ml_beat_m2"], Fraction(2375, 41)
        )
        self.assertLessEqual(
            abs(got["stroke_volume_index_ml_beat_m2"] - USCOM_SVI),
            USCOM_SVI_TOLERANCE,
        )

    def test_classroom_4_5_110_1_3_si_31_5_reference(self):
        stroke_volume_ml = CLASSROOM_CO_L_MIN * 1000 / CLASSROOM_HR_BPM
        self.assertEqual(stroke_volume_ml, Fraction(450, 11))
        got = stroke_volume_index(CLASSROOM_SV_ML, CLASSROOM_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(
            got["stroke_volume_index_ml_beat_m2"], Fraction(410, 13)
        )
        self.assertLessEqual(
            abs(got["stroke_volume_index_ml_beat_m2"] - CLASSROOM_SI),
            CLASSROOM_SI_TOLERANCE,
        )

    def test_classroom_3_7_90_1_7_si_24_reference(self):
        stroke_volume_ml = (
            CLASSROOM_SECOND_CO_L_MIN * 1000 / CLASSROOM_SECOND_HR_BPM
        )
        self.assertEqual(stroke_volume_ml, Fraction(370, 9))
        got = stroke_volume_index(stroke_volume_ml, CLASSROOM_SECOND_BSA_M2)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(
            got["stroke_volume_index_ml_beat_m2"], Fraction(3700, 153)
        )
        self.assertLessEqual(
            abs(got["stroke_volume_index_ml_beat_m2"] - CLASSROOM_SECOND_SI),
            CLASSROOM_SECOND_SI_TOLERANCE,
        )

    def test_edwards_bd_yale_sramek_svi_equals_sv_over_bsa(self):
        got = stroke_volume_index("95", "164/100")
        edwards = Fraction(95) / Fraction(164, 100)
        bd = Fraction(95) / Fraction("1.64")
        self.assertEqual(got["stroke_volume_index_ml_beat_m2"], edwards)
        self.assertEqual(got["stroke_volume_index_ml_beat_m2"], bd)
        self.assertEqual(got["formula"], "SVI = SV / BSA")
        self.assertEqual(EDWARDS_SVI_NORMAL_LOW, BD_SVI_NORMAL_LOW)
        self.assertEqual(EDWARDS_SVI_NORMAL_HIGH, BD_SVI_NORMAL_HIGH)
        self.assertEqual(YALE_SVI_NORMAL_LOW, Fraction(30))
        self.assertEqual(YALE_SVI_NORMAL_HIGH, Fraction(65))
        self.assertEqual(SRAMEK_SI_NORMAL_LOW, Fraction(35))
        self.assertEqual(SRAMEK_SI_NORMAL_HIGH, Fraction(65))
        recovered = stroke_volume_from_index(
            got["stroke_volume_index_ml_beat_m2"], USCOM_BSA_M2
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(recovered["stroke_volume_ml"], USCOM_SV_ML)

    def test_pmc_and_edwards_svi_equals_ci_times_1000_over_hr(self):
        cardiac_index = CLASSROOM_CO_L_MIN / CLASSROOM_BSA_M2
        got = stroke_volume_index_from_cardiac_index(
            cardiac_index, CLASSROOM_HR_BPM
        )
        exact = CLASSROOM_CO_L_MIN * 1000 / (
            CLASSROOM_HR_BPM * CLASSROOM_BSA_M2
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["stroke_volume_index_ml_beat_m2"], exact)
        self.assertEqual(got["stroke_volume_index_ml_beat_m2"], Fraction(4500, 143))
        self.assertEqual(got["formula"], "SVI = CI * 1000 / HR")
        self.assertEqual(PMC_SVI_NORMAL_LOW, EDWARDS_SVI_NORMAL_LOW)
        self.assertEqual(PMC_SVI_NORMAL_HIGH, EDWARDS_SVI_NORMAL_HIGH)
        self.assertLessEqual(
            abs(got["stroke_volume_index_ml_beat_m2"] - CLASSROOM_SI),
            CLASSROOM_SI_TOLERANCE,
        )

    def test_uthscsa_published_sv_46_bsa_1_62_identity(self):
        got = stroke_volume_index(UTHSCSA_SV_ML, UTHSCSA_BSA_M2)
        from_ci = stroke_volume_index_from_cardiac_index(
            UTHSCSA_CI, UTHSCSA_HR_BPM
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(
            got["stroke_volume_index_ml_beat_m2"], Fraction(2300, 81)
        )
        self.assertEqual(
            from_ci["stroke_volume_index_ml_beat_m2"], Fraction(625, 22)
        )

    def test_fraction_strings_are_accepted(self):
        got = stroke_volume_index("95", "1.64")
        self.assertEqual(
            got["stroke_volume_index_ml_beat_m2"], Fraction(2375, 41)
        )
        halved = stroke_volume_index("41", "13/10")
        self.assertEqual(
            halved["stroke_volume_index_ml_beat_m2"], Fraction(410, 13)
        )

    def test_bad_input_refused(self):
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(-95, "1.64")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(95, 0)
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(95, -1)
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(95.0, "1.64")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(True, "1.64")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index(None, "1.64")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index("95", "not-a-fraction")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_from_index(-1, "1.64")
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_from_index("58", 0)
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index_from_cardiac_index("2.5", 0)
        with self.assertRaises(StrokeVolumeIndexError):
            stroke_volume_index_from_cardiac_index(-1, 88)


if __name__ == "__main__":
    unittest.main()
