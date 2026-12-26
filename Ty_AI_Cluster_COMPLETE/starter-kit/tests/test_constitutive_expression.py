"""Constitutive gene-expression ODE calculator tests.

Standard library only.
"""
import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.constitutive_expression import (  # noqa: E402
    RECIPY_PRODUCTION,
    RECIPY_REMOVAL,
    RECIPY_STEADY_STATE,
    RECIPY_X0,
    SYNTH_ANALYTIC_T1,
    SYNTH_ANALYTIC_T2,
    SYNTH_ANALYTIC_T3,
    SYNTH_ANALYTIC_T4,
    SYNTH_DT,
    SYNTH_EULER_T1,
    SYNTH_EULER_T2,
    SYNTH_EULER_T3,
    SYNTH_EULER_T4,
    SYNTH_PRODUCTION,
    SYNTH_REMOVAL,
    SYNTH_STEADY_STATE,
    SYNTH_X0,
    ConstitutiveExpressionError,
    analytic,
    euler_step,
    euler_steps,
    rate,
    response_time,
    steady_state,
)

# Lu, Numerical ReciPy, section 2A.1.
# Checkable copy:
# https://lusystemsbio.github.io/numericalReciPy/02-odes/02a-modeling-gene-circuits.html
# g = 50 nM/min, k = 0.1 /min. Published steady state g/k = 500 nM.
# The kit test uses an exact Fraction check and a stated 1e-12
# tolerance on the published decimal print.
RECIPY_STEADY_TOLERANCE = 1e-12

# Python for Synthetic Biology, chapter 10.
# Checkable copy:
# https://gonza10v.github.io/Python_for_Synthetic_Biology/chapters/07-modeling-gene-expression.html
# Euler dt = 0.1 from P = 0 with beta = 4.0 and gamma = 0.5.
# Published Euler prints: 0.40000, 0.78000, 1.14100, 1.48395.
# Those five-decimal Euler prints match the exact fractions.
# Published analytic prints: 0.390165, 0.761301, 1.114336, 1.450154.
# The kit test uses exact Fraction checks for Euler and a stated
# 1e-6 tolerance on the six-decimal analytic prints.
SYNTH_EULER_TOLERANCE = 1e-12
SYNTH_ANALYTIC_TOLERANCE = 1e-6

# Alon, An Introduction to Systems Biology, section 1.4.
# Response time T_1/2 = ln(2) / removal. For the ReciPy removal
# rate 0.1 /min that is ln(2)/0.1. The kit test accepts that
# identity within a stated 1e-12 tolerance.
ALON_RESPONSE_TOLERANCE = 1e-12


class TestConstitutiveExpressionCalculator(unittest.TestCase):
    def test_recipy_steady_state_500_nm_reference(self):
        got = steady_state(RECIPY_PRODUCTION, RECIPY_REMOVAL)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["concentration"], RECIPY_STEADY_STATE)
        self.assertEqual(got["rate"], 0)
        self.assertAlmostEqual(
            float(got["concentration"]), 500.0, delta=RECIPY_STEADY_TOLERANCE
        )
        at_start = rate(RECIPY_X0, RECIPY_PRODUCTION, RECIPY_REMOVAL)
        self.assertEqual(at_start["rate"], Fraction(20))

    def test_synthbio_euler_steps_reference(self):
        first = euler_step(SYNTH_X0, SYNTH_PRODUCTION, SYNTH_REMOVAL, SYNTH_DT)
        got = euler_steps(
            SYNTH_X0, SYNTH_PRODUCTION, SYNTH_REMOVAL, SYNTH_DT, 4
        )
        self.assertEqual(first["label"], "computed")
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(first["next_concentration"], SYNTH_EULER_T1)
        self.assertEqual(got["history"][1], SYNTH_EULER_T1)
        self.assertEqual(got["history"][2], SYNTH_EULER_T2)
        self.assertEqual(got["history"][3], SYNTH_EULER_T3)
        self.assertEqual(got["history"][4], SYNTH_EULER_T4)
        self.assertEqual(got["concentration"], SYNTH_EULER_T4)
        self.assertAlmostEqual(float(SYNTH_EULER_T1), 0.40000, delta=SYNTH_EULER_TOLERANCE)
        self.assertAlmostEqual(float(SYNTH_EULER_T2), 0.78000, delta=SYNTH_EULER_TOLERANCE)
        self.assertAlmostEqual(float(SYNTH_EULER_T3), 1.14100, delta=SYNTH_EULER_TOLERANCE)
        self.assertAlmostEqual(float(SYNTH_EULER_T4), 1.48395, delta=SYNTH_EULER_TOLERANCE)
        rest = steady_state(SYNTH_PRODUCTION, SYNTH_REMOVAL)
        self.assertEqual(rest["concentration"], SYNTH_STEADY_STATE)

    def test_synthbio_analytic_trajectory_reference(self):
        checks = (
            (Fraction(1, 10), SYNTH_ANALYTIC_T1),
            (Fraction(1, 5), SYNTH_ANALYTIC_T2),
            (Fraction(3, 10), SYNTH_ANALYTIC_T3),
            (Fraction(2, 5), SYNTH_ANALYTIC_T4),
        )
        for t, published in checks:
            got = analytic(SYNTH_X0, SYNTH_PRODUCTION, SYNTH_REMOVAL, t)
            self.assertEqual(got["label"], "computed")
            self.assertEqual(got["evidence_ladder_max"], "simulated")
            self.assertAlmostEqual(
                got["concentration"], published, delta=SYNTH_ANALYTIC_TOLERANCE
            )

    def test_alon_response_time_reference(self):
        got = response_time(RECIPY_REMOVAL)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["response_time"],
            math.log(2.0) / 0.1,
            delta=ALON_RESPONSE_TOLERANCE,
        )
        halfway = analytic(0, RECIPY_PRODUCTION, RECIPY_REMOVAL, got["response_time"])
        self.assertAlmostEqual(
            halfway["concentration"], 250.0, delta=ALON_RESPONSE_TOLERANCE
        )

    def test_fraction_strings_are_accepted(self):
        got = euler_step("0", "4", "1/2", "1/10")
        self.assertEqual(got["next_concentration"], Fraction(2, 5))
        rest = steady_state("50", "1/10")
        self.assertEqual(rest["concentration"], Fraction(500))

    def test_bad_input_refused(self):
        with self.assertRaises(ConstitutiveExpressionError):
            rate(-1, 50, "1/10")
        with self.assertRaises(ConstitutiveExpressionError):
            rate(300, -1, "1/10")
        with self.assertRaises(ConstitutiveExpressionError):
            rate(300.0, 50, "1/10")
        with self.assertRaises(ConstitutiveExpressionError):
            euler_step(0, 4, "1/2", 0)
        with self.assertRaises(ConstitutiveExpressionError):
            euler_steps(0, 4, "1/2", "1/10", -1)
        with self.assertRaises(ConstitutiveExpressionError):
            euler_steps(0, 4, "1/2", "1/10", 1.5)
        with self.assertRaises(ConstitutiveExpressionError):
            steady_state(50, 0)
        with self.assertRaises(ConstitutiveExpressionError):
            analytic(0, 4, "1/2", -1)
        with self.assertRaises(ConstitutiveExpressionError):
            response_time(0)
        with self.assertRaises(ConstitutiveExpressionError):
            rate(True, 50, "1/10")
        with self.assertRaises(ConstitutiveExpressionError):
            rate(300, None, "1/10")


if __name__ == "__main__":
    unittest.main()
