"""Exact Hardy-Weinberg calculator tests. Standard library only."""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.hardy_weinberg import HardyWeinbergError, from_counts, from_p, from_q  # noqa: E402


class TestHardyWeinbergExact(unittest.TestCase):
    def test_q_one_fifth(self):
        got = from_q(Fraction(1, 5))
        self.assertEqual(got["p"], Fraction(4, 5))
        self.assertEqual(got["p2"], Fraction(16, 25))
        self.assertEqual(got["two_pq"], Fraction(8, 25))
        self.assertEqual(got["q2"], Fraction(1, 25))
        self.assertEqual(got["sum"], 1)
        self.assertEqual(got["label"], "computed")

    def test_counts_36_48_16_chi_square_zero(self):
        got = from_counts(36, 48, 16)
        self.assertEqual(got["p"], Fraction(3, 5))
        self.assertEqual(got["q"], Fraction(2, 5))
        self.assertEqual(got["expected"]["AA"], 36)
        self.assertEqual(got["expected"]["Aa"], 48)
        self.assertEqual(got["expected"]["aa"], 16)
        self.assertEqual(got["chi_square"], 0)
        self.assertEqual(got["label"], "computed")

    def test_p_three_fifths(self):
        got = from_p(Fraction(3, 5))
        self.assertEqual(got["p2"], Fraction(9, 25))
        self.assertEqual(got["two_pq"], Fraction(12, 25))
        self.assertEqual(got["q2"], Fraction(4, 25))
        self.assertEqual(got["p2"] + got["two_pq"] + got["q2"], 1)
        self.assertEqual(got["sum"], 1)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(HardyWeinbergError):
            from_q(Fraction(6, 5))
        with self.assertRaises(HardyWeinbergError):
            from_q(Fraction(-1, 5))
        with self.assertRaises(HardyWeinbergError):
            from_p(1.5)
        with self.assertRaises(HardyWeinbergError):
            from_counts(-1, 48, 16)
        with self.assertRaises(HardyWeinbergError):
            from_counts(0, 0, 0)
        with self.assertRaises(HardyWeinbergError):
            from_counts(36.0, 48, 16)


if __name__ == "__main__":
    unittest.main()
