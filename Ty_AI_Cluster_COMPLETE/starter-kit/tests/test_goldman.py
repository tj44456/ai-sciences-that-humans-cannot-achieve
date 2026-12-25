"""Goldman membrane-potential calculator tests. Standard library only."""
import math
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.goldman import GoldmanError, goldman_potential  # noqa: E402
from tycluster.nernst import (  # noqa: E402
    DEFAULT_TEMPERATURE_K,
    F_C_PER_MOL,
    R_J_PER_MOL_K,
    nernst_potential,
)

# Kandel, Schwartz, Jessell, Principles of Neural Science, Chapter 7.
# Table 7-1 squid giant axon concentrations (mM) and the resting
# permeability ratios P_K : P_Na : P_Cl = 1.0 : 0.04 : 0.45.
# The chapter states that the resting balance point is usually -60 mV.
# Checkable course copy of that chapter:
# http://www.columbia.edu/cu/biology/courses/w3008/2004/Week_03_22/chapter_7_KS.pdf
# A worked classroom evaluation of the same Table 7-1 numbers and ratios
# prints V_m = -59.9 mV:
# https://hsmuniversity.org/ca/course/biol-350-animal-physiology/lesson-4-excitable-membranes-and-the-action-potential
KANDEL_SQUID_K_OUT_MM = 20.0
KANDEL_SQUID_K_IN_MM = 400.0
KANDEL_SQUID_NA_OUT_MM = 440.0
KANDEL_SQUID_NA_IN_MM = 50.0
KANDEL_SQUID_CL_OUT_MM = 560.0
KANDEL_SQUID_CL_IN_MM = 52.0
KANDEL_REST_P_K = 1.0
KANDEL_REST_P_NA = 0.04
KANDEL_REST_P_CL = 0.45
KANDEL_RESTING_VM_MV = -60.0
KANDEL_TOLERANCE_MV = 1.0
CLASSROOM_RESTING_VM_MV = -59.9


def _kandel_rest(**overrides):
    args = dict(
        k_out=KANDEL_SQUID_K_OUT_MM,
        k_in=KANDEL_SQUID_K_IN_MM,
        na_out=KANDEL_SQUID_NA_OUT_MM,
        na_in=KANDEL_SQUID_NA_IN_MM,
        cl_out=KANDEL_SQUID_CL_OUT_MM,
        cl_in=KANDEL_SQUID_CL_IN_MM,
        p_k=KANDEL_REST_P_K,
        p_na=KANDEL_REST_P_NA,
        p_cl=KANDEL_REST_P_CL,
        temperature_k=DEFAULT_TEMPERATURE_K,
    )
    args.update(overrides)
    return goldman_potential(**args)


class TestGoldmanPotential(unittest.TestCase):
    def test_kandel_squid_resting_reference(self):
        got = _kandel_rest()
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["V_mV"],
            KANDEL_RESTING_VM_MV,
            delta=KANDEL_TOLERANCE_MV,
        )
        self.assertAlmostEqual(
            got["V_mV"],
            CLASSROOM_RESTING_VM_MV,
            delta=KANDEL_TOLERANCE_MV,
        )
        expected = (
            (R_J_PER_MOL_K * DEFAULT_TEMPERATURE_K)
            / F_C_PER_MOL
            * math.log(got["numerator"] / got["denominator"])
            * 1000.0
        )
        self.assertAlmostEqual(got["V_mV"], expected, places=12)
        self.assertGreater(got["V_mV"], -75.0)
        self.assertLess(got["V_mV"], 55.0)

    def test_potassium_only_matches_nernst(self):
        goldman = goldman_potential(
            KANDEL_SQUID_K_OUT_MM,
            KANDEL_SQUID_K_IN_MM,
            KANDEL_SQUID_NA_OUT_MM,
            KANDEL_SQUID_NA_IN_MM,
            KANDEL_SQUID_CL_OUT_MM,
            KANDEL_SQUID_CL_IN_MM,
            p_k=1.0,
            p_na=0.0,
            p_cl=0.0,
            temperature_k=DEFAULT_TEMPERATURE_K,
        )
        nernst = nernst_potential(
            KANDEL_SQUID_K_OUT_MM,
            KANDEL_SQUID_K_IN_MM,
            z=1,
            temperature_k=DEFAULT_TEMPERATURE_K,
        )
        self.assertAlmostEqual(goldman["V_mV"], nernst["E_mV"], places=12)
        self.assertEqual(goldman["label"], "computed")

    def test_equal_weighted_sums_are_zero(self):
        got = goldman_potential(
            10.0,
            10.0,
            10.0,
            10.0,
            10.0,
            10.0,
            p_k=1.0,
            p_na=0.04,
            p_cl=0.45,
            temperature_k=DEFAULT_TEMPERATURE_K,
        )
        self.assertEqual(got["V_mV"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(GoldmanError):
            _kandel_rest(k_out=0)
        with self.assertRaises(GoldmanError):
            _kandel_rest(k_in=-1)
        with self.assertRaises(GoldmanError):
            _kandel_rest(p_k=-0.1)
        with self.assertRaises(GoldmanError):
            _kandel_rest(p_k=0.0, p_na=0.0, p_cl=0.0)
        with self.assertRaises(GoldmanError):
            _kandel_rest(temperature_k=0)
        with self.assertRaises(GoldmanError):
            _kandel_rest(k_out=True)
        with self.assertRaises(GoldmanError):
            _kandel_rest(k_out="20")


if __name__ == "__main__":
    unittest.main()
