"""Mean arterial pressure physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.mean_arterial_pressure import (  # noqa: E402
    BERKELEY_DIASTOLIC_MM_HG,
    BERKELEY_PULSE_PRESSURE_MM_HG,
    BERKELEY_SYSTOLIC_MM_HG,
    OPENSTAX_DIASTOLIC_MM_HG,
    OPENSTAX_MAP_MM_HG,
    OPENSTAX_PULSE_PRESSURE_MM_HG,
    OPENSTAX_SYSTOLIC_MM_HG,
    OREGON_DIASTOLIC_MM_HG,
    OREGON_MAP_MM_HG,
    OREGON_PULSE_PRESSURE_MM_HG,
    OREGON_SYSTOLIC_MM_HG,
    MeanArterialPressureError,
    mean_arterial_pressure,
    pulse_pressure,
)

# OpenStax Anatomy and Physiology 2e, section 20.2.
# Checkable copy:
# https://openstax.org/books/anatomy-and-physiology-2e/pages/20-2-blood-flow-blood-pressure-and-resistance
# Typical reading 120/80 mm Hg. Published pulse pressure 40 mm Hg.
# Published MAP approximately 80 + (120 - 80) / 3, or 93.33.
# Exact arithmetic gives 280/3 = 93.333... The published 93.33 is
# rounded to two decimals, so the stated tolerance is 0.005 mm Hg.
OPENSTAX_MAP_TOLERANCE_MM_HG = Fraction(5, 1000)

# Oregon State University OpenStax Anatomy and Physiology 2e,
# section 20.2, critical-thinking answer.
# Checkable copy:
# https://open.oregonstate.education/anatomy2e/chapter/blood-flow-pressure-resistance/
# Blood pressure 130/85. Published pulse pressure 45 mm Hg.
# Published MAP 85 + 1/3 (45) = 100. Both values are exact.
OREGON_MAP_TOLERANCE_MM_HG = Fraction(0)

# UC Berkeley Introduction to Bioengineering, chapter 2, The Heart.
# Checkable copy:
# https://ucb-bioe.github.io/textbook/chapters/01_measuring/02_heart.html
# Pulse pressure 120 - 80 = 40 mmHg.

# OpenStax Pharmacology for Nurses, section 16.1.
# Checkable copy:
# https://openstax.org/books/pharmacology/pages/16-1-introduction-to-the-heart-circulation-and-blood-flow
# MAP = (2/3) * diastolic + (1/3) * systolic. For 120/80 this is
# the same exact value 280/3 as the OpenStax 20.2 approximation.


class TestMeanArterialPressureCalculator(unittest.TestCase):
    def test_openstax_120_80_pulse_pressure_40_reference(self):
        got = pulse_pressure(OPENSTAX_SYSTOLIC_MM_HG, OPENSTAX_DIASTOLIC_MM_HG)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["pulse_pressure_mm_hg"], OPENSTAX_PULSE_PRESSURE_MM_HG)

    def test_openstax_120_80_map_93_33_reference(self):
        got = mean_arterial_pressure(
            OPENSTAX_SYSTOLIC_MM_HG, OPENSTAX_DIASTOLIC_MM_HG
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["mean_arterial_pressure_mm_hg"], Fraction(280, 3))
        self.assertLessEqual(
            abs(got["mean_arterial_pressure_mm_hg"] - OPENSTAX_MAP_MM_HG),
            OPENSTAX_MAP_TOLERANCE_MM_HG,
        )

    def test_oregonstate_130_85_pulse_pressure_and_map_reference(self):
        pulse = pulse_pressure(OREGON_SYSTOLIC_MM_HG, OREGON_DIASTOLIC_MM_HG)
        self.assertEqual(pulse["label"], "computed")
        self.assertEqual(pulse["pulse_pressure_mm_hg"], OREGON_PULSE_PRESSURE_MM_HG)
        got = mean_arterial_pressure(
            OREGON_SYSTOLIC_MM_HG, OREGON_DIASTOLIC_MM_HG
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["mean_arterial_pressure_mm_hg"], OREGON_MAP_MM_HG)
        self.assertLessEqual(
            abs(got["mean_arterial_pressure_mm_hg"] - OREGON_MAP_MM_HG),
            OREGON_MAP_TOLERANCE_MM_HG,
        )

    def test_pharmacology_weighted_formula_matches_120_80(self):
        got = mean_arterial_pressure(
            OPENSTAX_SYSTOLIC_MM_HG, OPENSTAX_DIASTOLIC_MM_HG
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(
            got["weighted_mean_arterial_pressure_mm_hg"],
            got["mean_arterial_pressure_mm_hg"],
        )
        self.assertEqual(
            got["weighted_mean_arterial_pressure_mm_hg"], Fraction(280, 3)
        )

    def test_berkeley_120_80_pulse_pressure_40_reference(self):
        got = pulse_pressure(BERKELEY_SYSTOLIC_MM_HG, BERKELEY_DIASTOLIC_MM_HG)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["pulse_pressure_mm_hg"], BERKELEY_PULSE_PRESSURE_MM_HG)

    def test_fraction_strings_are_accepted(self):
        pulse = pulse_pressure("120", "80")
        self.assertEqual(pulse["pulse_pressure_mm_hg"], Fraction(40))
        got = mean_arterial_pressure("130", "85")
        self.assertEqual(got["mean_arterial_pressure_mm_hg"], Fraction(100))
        self.assertEqual(got["weighted_mean_arterial_pressure_mm_hg"], Fraction(100))

    def test_bad_input_refused(self):
        with self.assertRaises(MeanArterialPressureError):
            pulse_pressure(-120, 80)
        with self.assertRaises(MeanArterialPressureError):
            pulse_pressure(120, 0)
        with self.assertRaises(MeanArterialPressureError):
            pulse_pressure(80, 120)
        with self.assertRaises(MeanArterialPressureError):
            mean_arterial_pressure(120.0, 80)
        with self.assertRaises(MeanArterialPressureError):
            mean_arterial_pressure(True, 80)
        with self.assertRaises(MeanArterialPressureError):
            pulse_pressure(None, 80)
        with self.assertRaises(MeanArterialPressureError):
            mean_arterial_pressure("120", "not-a-fraction")


if __name__ == "__main__":
    unittest.main()
