"""Biostatistics mean and sample-variance calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.biostatistics import (  # noqa: E402
    OPENSTAX_NICK_HEIGHTS,
    OPENSTAX_NICK_MEAN,
    OPENSTAX_NICK_VARIANCE,
    OPENSTAX_TARA_HEIGHTS,
    OPENSTAX_TARA_MEAN,
    OPENSTAX_TARA_VARIANCE,
    OPENSTAX_TOMMY_HEIGHTS,
    OPENSTAX_TOMMY_MEAN,
    OPENSTAX_TOMMY_VARIANCE,
    BiostatisticsError,
    sample_mean,
    sample_variance,
    summarize,
)

# OpenStax, Introductory Statistics 2e, section 13.3, Example 13.4.
# Illowsky and Dean. Bean-plant heights in inches, Table 13.9.
# Table 13.10 publishes the sample mean and sample variance of each group.
# Checkable copy:
# https://openstax.org/books/introductory-statistics-2e/pages/13-3-facts-about-the-f-distribution
# The published one-decimal values match the exact Fraction results.
# The kit test uses an exact Fraction check and a stated 1e-12
# tolerance on the published decimal prints.
OPENSTAX_MEAN_TOLERANCE = 1e-12
OPENSTAX_VARIANCE_TOLERANCE = 1e-12


class TestBiostatisticsCalculator(unittest.TestCase):
    def test_openstax_tommy_bean_plant_mean_and_variance_reference(self):
        got = summarize(OPENSTAX_TOMMY_HEIGHTS)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["n"], 5)
        self.assertEqual(got["mean"], OPENSTAX_TOMMY_MEAN)
        self.assertEqual(got["sample_variance"], OPENSTAX_TOMMY_VARIANCE)
        self.assertAlmostEqual(
            float(got["mean"]), 24.2, delta=OPENSTAX_MEAN_TOLERANCE
        )
        self.assertAlmostEqual(
            float(got["sample_variance"]),
            11.7,
            delta=OPENSTAX_VARIANCE_TOLERANCE,
        )

    def test_openstax_tara_bean_plant_mean_and_variance_reference(self):
        got = summarize(OPENSTAX_TARA_HEIGHTS)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["n"], 5)
        self.assertEqual(got["mean"], OPENSTAX_TARA_MEAN)
        self.assertEqual(got["sample_variance"], OPENSTAX_TARA_VARIANCE)
        self.assertAlmostEqual(
            float(got["mean"]), 25.4, delta=OPENSTAX_MEAN_TOLERANCE
        )
        self.assertAlmostEqual(
            float(got["sample_variance"]),
            18.3,
            delta=OPENSTAX_VARIANCE_TOLERANCE,
        )

    def test_openstax_nick_bean_plant_mean_and_variance_reference(self):
        got = summarize(OPENSTAX_NICK_HEIGHTS)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["n"], 5)
        self.assertEqual(got["mean"], OPENSTAX_NICK_MEAN)
        self.assertEqual(got["sample_variance"], OPENSTAX_NICK_VARIANCE)
        self.assertAlmostEqual(
            float(got["mean"]), 24.4, delta=OPENSTAX_MEAN_TOLERANCE
        )
        self.assertAlmostEqual(
            float(got["sample_variance"]),
            16.3,
            delta=OPENSTAX_VARIANCE_TOLERANCE,
        )

    def test_mean_and_variance_match_separate_calls(self):
        mean = sample_mean(OPENSTAX_TOMMY_HEIGHTS)
        variance = sample_variance(OPENSTAX_TOMMY_HEIGHTS)
        both = summarize(OPENSTAX_TOMMY_HEIGHTS)
        self.assertEqual(mean["mean"], both["mean"])
        self.assertEqual(variance["sample_variance"], both["sample_variance"])
        self.assertEqual(mean["label"], "computed")
        self.assertEqual(variance["label"], "computed")
        self.assertEqual(variance["sum_squares"], Fraction(234, 5))

    def test_fraction_strings_are_accepted(self):
        got = summarize(["24", "21", "23", "30", "23"])
        self.assertEqual(got["mean"], Fraction(121, 5))
        self.assertEqual(got["sample_variance"], Fraction(117, 10))

    def test_bad_input_refused(self):
        with self.assertRaises(BiostatisticsError):
            sample_mean([])
        with self.assertRaises(BiostatisticsError):
            sample_variance([24])
        with self.assertRaises(BiostatisticsError):
            sample_mean("24 21 23")
        with self.assertRaises(BiostatisticsError):
            sample_variance([24, 21.0, 23, 30, 23])
        with self.assertRaises(BiostatisticsError):
            summarize([24, True, 23, 30, 23])
        with self.assertRaises(BiostatisticsError):
            sample_mean([24, None, 23])
        with self.assertRaises(BiostatisticsError):
            sample_variance(None)


if __name__ == "__main__":
    unittest.main()
