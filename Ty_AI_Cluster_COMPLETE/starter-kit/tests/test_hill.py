"""Hill binding calculator tests.

Standard library only.
"""
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.hill import (  # noqa: E402
    BERG_HEMOGLOBIN_HILL_N,
    BERG_HEMOGLOBIN_P50_TORR,
    BERG_MYOGLOBIN_HILL_N,
    BERG_MYOGLOBIN_P50_TORR,
    HillError,
    hill_coefficient_from_points,
    hill_plot_ordinate,
    hill_saturation,
)

# Berg JM, Tymoczko JL, Gatto GJ Jr, Stryer L. Biochemistry.
# Chapter 7: hemoglobin in red blood cells has P50 = 26 torr.
# Half-saturation means Y = 0.5 at pO2 = P50. The Hill equation is
# Y = pO2^n / (pO2^n + P50^n). The Hill plot is approximately linear
# in the center with slope (Hill coefficient) 2.8.
# Checkable copies:
# https://www.ncbi.nlm.nih.gov/books/NBK22596/
# https://digfir-published.macmillanusa.com/berg8e/berg8e_ch07_3.html
BERG_HALF_SATURATION = 0.5
BERG_SATURATION_TOLERANCE = 1.0e-12
BERG_HILL_N_TOLERANCE = 1.0e-12

# Same chapter: myoglobin P50 = 2 torr, Hill plot slope 1.
# Older Stryer editions sometimes print myoglobin P50 as 1 torr;
# this kit uses the Berg 2 torr value from the cited chapter.


class TestHillCalculator(unittest.TestCase):
    def test_berg_hemoglobin_p50_reference(self):
        got = hill_saturation(
            BERG_HEMOGLOBIN_P50_TORR,
            BERG_HEMOGLOBIN_P50_TORR,
            BERG_HEMOGLOBIN_HILL_N,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["saturation"],
            BERG_HALF_SATURATION,
            delta=BERG_SATURATION_TOLERANCE,
        )
        self.assertEqual(got["p50"], 26.0)
        self.assertEqual(got["hill_n"], 2.8)

    def test_berg_myoglobin_p50_reference(self):
        got = hill_saturation(
            BERG_MYOGLOBIN_P50_TORR,
            BERG_MYOGLOBIN_P50_TORR,
            BERG_MYOGLOBIN_HILL_N,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["saturation"],
            BERG_HALF_SATURATION,
            delta=BERG_SATURATION_TOLERANCE,
        )
        # n = 1 is the hyperbolic curve Y = [L] / ([L] + P50).
        hyperbolic = BERG_MYOGLOBIN_P50_TORR / (
            BERG_MYOGLOBIN_P50_TORR + BERG_MYOGLOBIN_P50_TORR
        )
        self.assertAlmostEqual(got["saturation"], hyperbolic, places=12)

    def test_berg_hemoglobin_hill_coefficient_slope(self):
        left = hill_saturation(20.0, BERG_HEMOGLOBIN_P50_TORR, BERG_HEMOGLOBIN_HILL_N)
        right = hill_saturation(40.0, BERG_HEMOGLOBIN_P50_TORR, BERG_HEMOGLOBIN_HILL_N)
        got = hill_coefficient_from_points(
            20.0,
            left["saturation"],
            40.0,
            right["saturation"],
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["hill_n"],
            BERG_HEMOGLOBIN_HILL_N,
            delta=BERG_HILL_N_TOLERANCE,
        )
        mid = hill_plot_ordinate(BERG_HALF_SATURATION)
        self.assertAlmostEqual(mid["ordinate"], 0.0, places=12)

    def test_n_equals_one_matches_hyperbolic_binding(self):
        ligand = 6.0
        p50 = 2.0
        got = hill_saturation(ligand, p50, 1.0)
        expected = ligand / (ligand + p50)
        self.assertAlmostEqual(got["saturation"], expected, places=12)
        self.assertEqual(got["label"], "computed")

    def test_zero_ligand_gives_zero_saturation(self):
        got = hill_saturation(0.0, BERG_HEMOGLOBIN_P50_TORR, BERG_HEMOGLOBIN_HILL_N)
        self.assertEqual(got["saturation"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(HillError):
            hill_saturation(-1.0, 26.0, 2.8)
        with self.assertRaises(HillError):
            hill_saturation(26.0, 0.0, 2.8)
        with self.assertRaises(HillError):
            hill_saturation(26.0, 26.0, 0.0)
        with self.assertRaises(HillError):
            hill_saturation(True, 26.0, 2.8)
        with self.assertRaises(HillError):
            hill_saturation("26", 26.0, 2.8)
        with self.assertRaises(HillError):
            hill_plot_ordinate(0.0)
        with self.assertRaises(HillError):
            hill_plot_ordinate(1.0)
        with self.assertRaises(HillError):
            hill_coefficient_from_points(20.0, 0.4, 20.0, 0.6)


if __name__ == "__main__":
    unittest.main()
