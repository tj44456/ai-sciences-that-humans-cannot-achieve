"""Exact population-growth calculator tests. Standard library only."""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.population_growth import (  # noqa: E402
    PopulationGrowthError,
    exponential,
    logistic,
    logistic_step,
)


class TestPopulationGrowthExact(unittest.TestCase):
    def test_exponential_doubling(self):
        got = exponential(100, 2, 3)
        self.assertEqual(got["size"], 800)
        self.assertEqual(got["label"], "computed")

    def test_logistic_one_step(self):
        got = logistic_step(10, Fraction(1, 2), 100)
        self.assertEqual(got["size"], Fraction(29, 2))
        self.assertEqual(got["label"], "computed")

    def test_logistic_stays_at_carrying_capacity(self):
        got = logistic(100, Fraction(1, 2), 100, 4)
        self.assertEqual(got["size"], 100)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(PopulationGrowthError):
            exponential(-1, 2, 3)
        with self.assertRaises(PopulationGrowthError):
            exponential(100, 0, 3)
        with self.assertRaises(PopulationGrowthError):
            exponential(100, 2, -1)
        with self.assertRaises(PopulationGrowthError):
            exponential(100.0, 2, 3)
        with self.assertRaises(PopulationGrowthError):
            logistic_step(10, Fraction(1, 2), 0)
        with self.assertRaises(PopulationGrowthError):
            logistic(10, Fraction(1, 2), 100, 1.5)


if __name__ == "__main__":
    unittest.main()
