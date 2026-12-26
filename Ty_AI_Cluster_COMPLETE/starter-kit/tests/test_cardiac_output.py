"""Cardiac-output physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.cardiac_output import (  # noqa: E402
    BERKELEY_EDV_ML,
    BERKELEY_EJECTION_FRACTION,
    BERKELEY_ESV_ML,
    BERKELEY_HR_BPM,
    BERKELEY_RESTING_CO_ML_MIN,
    BERKELEY_SV_ML,
    OPENSTAX_EDV_ML,
    OPENSTAX_EJECTION_FRACTION_PERCENT,
    OPENSTAX_ESV_ML,
    OPENSTAX_EXERCISE_CO_L_MIN,
    OPENSTAX_EXERCISE_HR_BPM,
    OPENSTAX_EXERCISE_SV_ML,
    OPENSTAX_RESTING_CO_L_MIN,
    OPENSTAX_RESTING_HR_BPM,
    OPENSTAX_RESTING_SV_ML,
    CardiacOutputError,
    cardiac_output,
    cardiac_reserve,
    ejection_fraction,
    stroke_volume,
)

# OpenStax Anatomy and Physiology 2e, section 19.4.
# Checkable copy:
# https://openstax.org/books/anatomy-and-physiology-2e/pages/19-4-cardiac-physiology
# Resting HR 75 bpm, SV 70 mL. Published mean CO 5.25 L/min.
# Exercise HR 150 bpm, SV 130 mL. Published CO approximately
# 19.5 L/min. Both published CO values match exact arithmetic.
OPENSTAX_CO_TOLERANCE_L_MIN = Fraction(0)

# Oregon State University OpenStax Anatomy and Physiology 2e,
# section 19.4.
# Checkable copy:
# https://open.oregonstate.education/anatomy2e/chapter/cardiac-physiology/
# Typical EDV 120 mL, ESV 50 mL, SV 70 mL. Published ejection
# fraction 58 percent from (70/120)*100. Exact arithmetic gives
# 58.333... percent. The published 58 percent is rounded to the
# nearest percent, so the stated tolerance is 0.5 percentage points.
OPENSTAX_EF_TOLERANCE_PERCENT = Fraction(1, 2)

# UC Berkeley Introduction to Bioengineering, chapter 2, The Heart.
# Checkable copy:
# https://ucb-bioe.github.io/textbook/chapters/01_measuring/02_heart.html
# Resting CO = 75 * 70 = 5250 mL/min = 5.25 L/min.
# Problem 2: EDV 130 mL, ESV 60 mL, SV 70 mL, EF 0.54 = 54 percent,
# HR 75 bpm, CO 5.25 L/min. SV and CO are exact. Published EF 0.54
# is rounded from 70/130 = 0.53846..., so the stated EF tolerance
# is 0.002, and the stated percent tolerance is 0.2.
BERKELEY_EF_TOLERANCE = Fraction(2, 1000)
BERKELEY_EF_PERCENT_TOLERANCE = Fraction(1, 5)


class TestCardiacOutputCalculator(unittest.TestCase):
    def test_openstax_resting_co_5_25_l_min_reference(self):
        got = cardiac_output(OPENSTAX_RESTING_HR_BPM, OPENSTAX_RESTING_SV_ML)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_output_ml_min"], Fraction(5250))
        self.assertEqual(got["cardiac_output_l_min"], OPENSTAX_RESTING_CO_L_MIN)
        self.assertLessEqual(
            abs(got["cardiac_output_l_min"] - OPENSTAX_RESTING_CO_L_MIN),
            OPENSTAX_CO_TOLERANCE_L_MIN,
        )

    def test_openstax_exercise_co_19_5_l_min_reference(self):
        got = cardiac_output(OPENSTAX_EXERCISE_HR_BPM, OPENSTAX_EXERCISE_SV_ML)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["cardiac_output_l_min"], OPENSTAX_EXERCISE_CO_L_MIN)
        rest = cardiac_output(OPENSTAX_RESTING_HR_BPM, OPENSTAX_RESTING_SV_ML)
        reserve = cardiac_reserve(
            got["cardiac_output_l_min"], rest["cardiac_output_l_min"]
        )
        self.assertEqual(reserve["label"], "computed")
        self.assertEqual(reserve["cardiac_reserve_l_min"], Fraction(57, 4))

    def test_openstax_stroke_volume_and_ejection_fraction_reference(self):
        sv = stroke_volume(OPENSTAX_EDV_ML, OPENSTAX_ESV_ML)
        self.assertEqual(sv["label"], "computed")
        self.assertEqual(sv["stroke_volume_ml"], OPENSTAX_RESTING_SV_ML)
        ef = ejection_fraction(sv["stroke_volume_ml"], OPENSTAX_EDV_ML)
        self.assertEqual(ef["label"], "computed")
        self.assertEqual(ef["ejection_fraction"], Fraction(7, 12))
        self.assertLessEqual(
            abs(ef["ejection_fraction_percent"] - OPENSTAX_EJECTION_FRACTION_PERCENT),
            OPENSTAX_EF_TOLERANCE_PERCENT,
        )

    def test_berkeley_resting_co_5250_ml_min_reference(self):
        got = cardiac_output(BERKELEY_HR_BPM, BERKELEY_SV_ML)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["cardiac_output_ml_min"], BERKELEY_RESTING_CO_ML_MIN)
        self.assertEqual(got["cardiac_output_l_min"], OPENSTAX_RESTING_CO_L_MIN)

    def test_berkeley_problem_2_sv_ef_and_co_reference(self):
        sv = stroke_volume(BERKELEY_EDV_ML, BERKELEY_ESV_ML)
        self.assertEqual(sv["stroke_volume_ml"], BERKELEY_SV_ML)
        ef = ejection_fraction(sv["stroke_volume_ml"], BERKELEY_EDV_ML)
        self.assertEqual(ef["ejection_fraction"], Fraction(7, 13))
        self.assertLessEqual(
            abs(ef["ejection_fraction"] - BERKELEY_EJECTION_FRACTION),
            BERKELEY_EF_TOLERANCE,
        )
        self.assertLessEqual(
            abs(ef["ejection_fraction_percent"] - Fraction(54)),
            BERKELEY_EF_PERCENT_TOLERANCE,
        )
        got = cardiac_output(BERKELEY_HR_BPM, sv["stroke_volume_ml"])
        self.assertEqual(got["cardiac_output_l_min"], OPENSTAX_RESTING_CO_L_MIN)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")

    def test_fraction_strings_are_accepted(self):
        got = cardiac_output("75", "70")
        self.assertEqual(got["cardiac_output_l_min"], Fraction(21, 4))
        sv = stroke_volume("120", "50")
        self.assertEqual(sv["stroke_volume_ml"], Fraction(70))
        ef = ejection_fraction("70", "120")
        self.assertEqual(ef["ejection_fraction"], Fraction(7, 12))

    def test_bad_input_refused(self):
        with self.assertRaises(CardiacOutputError):
            cardiac_output(-1, 70)
        with self.assertRaises(CardiacOutputError):
            cardiac_output(75, -70)
        with self.assertRaises(CardiacOutputError):
            cardiac_output(75.0, 70)
        with self.assertRaises(CardiacOutputError):
            stroke_volume(0, 0)
        with self.assertRaises(CardiacOutputError):
            stroke_volume(50, 70)
        with self.assertRaises(CardiacOutputError):
            stroke_volume(120, -1)
        with self.assertRaises(CardiacOutputError):
            ejection_fraction(70, 0)
        with self.assertRaises(CardiacOutputError):
            ejection_fraction(130, 120)
        with self.assertRaises(CardiacOutputError):
            cardiac_reserve("21/4", "39/2")
        with self.assertRaises(CardiacOutputError):
            cardiac_output(True, 70)
        with self.assertRaises(CardiacOutputError):
            stroke_volume(None, 50)


if __name__ == "__main__":
    unittest.main()
