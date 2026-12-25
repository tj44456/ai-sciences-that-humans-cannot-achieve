"""Nernst potential calculator tests. Standard library only."""
import math
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.nernst import (  # noqa: E402
    DEFAULT_TEMPERATURE_K,
    F_C_PER_MOL,
    NernstError,
    R_J_PER_MOL_K,
    nernst_potential,
)

# Kandel, Schwartz, Jessell, Principles of Neural Science, Chapter 7,
# Table 7-1 and the Nernst example: squid axon K+, [K]in = 400 mM,
# [K]out = 20 mM, E_K = -75 mV. The textbook uses the 20 °C shortcut
# E = (58 mV / z) log10([out]/[in]). This test checks that published
# -75 mV against the full (RT/zF) ln form, within 1.0 mV.
KANDEL_SQUID_K_OUT_MM = 20.0
KANDEL_SQUID_K_IN_MM = 400.0
KANDEL_SQUID_K_Z = 1
KANDEL_SQUID_K_EK_MV = -75.0
KANDEL_TOLERANCE_MV = 1.0


class TestNernstPotential(unittest.TestCase):
    def test_kandel_squid_potassium_reference(self):
        got = nernst_potential(
            KANDEL_SQUID_K_OUT_MM,
            KANDEL_SQUID_K_IN_MM,
            z=KANDEL_SQUID_K_Z,
            temperature_k=DEFAULT_TEMPERATURE_K,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["E_mV"],
            KANDEL_SQUID_K_EK_MV,
            delta=KANDEL_TOLERANCE_MV,
        )
        expected = (
            (R_J_PER_MOL_K * DEFAULT_TEMPERATURE_K)
            / (KANDEL_SQUID_K_Z * F_C_PER_MOL)
            * math.log(KANDEL_SQUID_K_OUT_MM / KANDEL_SQUID_K_IN_MM)
            * 1000.0
        )
        self.assertAlmostEqual(got["E_mV"], expected, places=12)

    def test_equal_concentrations_are_zero(self):
        got = nernst_potential(10.0, 10.0, z=1, temperature_k=DEFAULT_TEMPERATURE_K)
        self.assertEqual(got["E_mV"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(NernstError):
            nernst_potential(0, 400)
        with self.assertRaises(NernstError):
            nernst_potential(20, -1)
        with self.assertRaises(NernstError):
            nernst_potential(20, 400, z=0)
        with self.assertRaises(NernstError):
            nernst_potential(20, 400, temperature_k=0)
        with self.assertRaises(NernstError):
            nernst_potential(True, 400)
        with self.assertRaises(NernstError):
            nernst_potential("20", 400)


if __name__ == "__main__":
    unittest.main()
