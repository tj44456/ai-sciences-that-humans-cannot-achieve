"""Lotka-Volterra predator-prey ecology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.lotka_volterra import (  # noqa: E402
    BB512_ATTACK_RATE,
    BB512_CONVERSION,
    BB512_DT,
    BB512_EQUILIBRIUM_PREDATOR,
    BB512_EQUILIBRIUM_PREY,
    BB512_PREDATOR0,
    BB512_PREDATOR_DEATH,
    BB512_PREY0,
    BB512_PREY_GROWTH,
    BB512_TIME1_PREDATOR,
    BB512_TIME1_PREY,
    BB512_TIME2_PREDATOR_PUBLISHED,
    BB512_TIME2_PREY,
    UMD_ATTACK_RATE,
    UMD_CONVERSION,
    UMD_DT,
    UMD_PREDATOR0,
    UMD_PREDATOR_DEATH,
    UMD_PREDATOR_SLOPE,
    UMD_PREY0,
    UMD_PREY_GROWTH,
    UMD_PREY_SLOPE,
    UMD_TIME_H_PREDATOR,
    UMD_TIME_H_PREY,
    LotkaVolterraError,
    equilibrium,
    euler_step,
    euler_steps,
    rates,
)

# Jones, BB512 Population Biology and Evolution, chapter 22.
# Checkable copy:
# https://jonesor.github.io/BB512_Book/lotka-volterra-predator-prey-dynamics.html
# Time 1: H = 1050, P = 19.6. Time 2: H = 1106.7, P = 19.286.
# The published time-2 predator value is rounded to three decimals.
# Exact Euler arithmetic gives 19.2864. The kit test uses an exact
# Fraction check for the unrounded values and a stated 0.001
# tolerance on the published 19.286 print.
BB512_TIME2_PREDATOR_TOLERANCE = 0.001

# Nam Sun Wang, University of Maryland CHBE 250, Predator-Prey Dynamics.
# Checkable copy:
# https://user.eng.umd.edu/~nsw/chbe250/predator.htm
# Euler h = 0.1 from r(0) = 3, f(0) = 2 gives r(0.1) = 2.4 and
# f(0.1) = 2.4. Those published one-decimal values match the exact
# fractions. The kit test uses an exact Fraction check and a stated
# 1e-12 tolerance on the published decimal prints.
UMD_EULER_TOLERANCE = 1e-12


class TestLotkaVolterraCalculator(unittest.TestCase):
    def test_bb512_time1_euler_step_reference(self):
        got = euler_step(
            BB512_PREY0,
            BB512_PREDATOR0,
            BB512_PREY_GROWTH,
            BB512_ATTACK_RATE,
            BB512_CONVERSION,
            BB512_PREDATOR_DEATH,
            BB512_DT,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["next_prey"], BB512_TIME1_PREY)
        self.assertEqual(got["next_predator"], BB512_TIME1_PREDATOR)
        self.assertEqual(got["prey_rate"], Fraction(50))
        self.assertEqual(got["predator_rate"], Fraction(-2, 5))

    def test_bb512_time2_euler_steps_reference(self):
        got = euler_steps(
            BB512_PREY0,
            BB512_PREDATOR0,
            BB512_PREY_GROWTH,
            BB512_ATTACK_RATE,
            BB512_CONVERSION,
            BB512_PREDATOR_DEATH,
            BB512_DT,
            2,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["prey"], BB512_TIME2_PREY)
        self.assertEqual(got["predator"], Fraction(12054, 625))
        self.assertAlmostEqual(float(got["prey"]), 1106.7, delta=1e-12)
        self.assertAlmostEqual(
            float(got["predator"]),
            float(BB512_TIME2_PREDATOR_PUBLISHED),
            delta=BB512_TIME2_PREDATOR_TOLERANCE,
        )

    def test_bb512_equilibrium_reference(self):
        got = equilibrium(
            BB512_PREY_GROWTH,
            BB512_ATTACK_RATE,
            BB512_CONVERSION,
            BB512_PREDATOR_DEATH,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["prey"], BB512_EQUILIBRIUM_PREY)
        self.assertEqual(got["predator"], BB512_EQUILIBRIUM_PREDATOR)
        self.assertEqual(got["prey_rate"], 0)
        self.assertEqual(got["predator_rate"], 0)

    def test_umd_euler_step_reference(self):
        slopes = rates(
            UMD_PREY0,
            UMD_PREDATOR0,
            UMD_PREY_GROWTH,
            UMD_ATTACK_RATE,
            UMD_CONVERSION,
            UMD_PREDATOR_DEATH,
        )
        got = euler_step(
            UMD_PREY0,
            UMD_PREDATOR0,
            UMD_PREY_GROWTH,
            UMD_ATTACK_RATE,
            UMD_CONVERSION,
            UMD_PREDATOR_DEATH,
            UMD_DT,
        )
        self.assertEqual(slopes["label"], "computed")
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(slopes["prey_rate"], UMD_PREY_SLOPE)
        self.assertEqual(slopes["predator_rate"], UMD_PREDATOR_SLOPE)
        self.assertEqual(got["next_prey"], UMD_TIME_H_PREY)
        self.assertEqual(got["next_predator"], UMD_TIME_H_PREDATOR)
        self.assertAlmostEqual(
            float(got["next_prey"]), 2.4, delta=UMD_EULER_TOLERANCE
        )
        self.assertAlmostEqual(
            float(got["next_predator"]), 2.4, delta=UMD_EULER_TOLERANCE
        )

    def test_fraction_strings_are_accepted(self):
        got = euler_step("1000", "20", "1/4", "1/100", "8/100000", "1/10", "1")
        self.assertEqual(got["next_prey"], Fraction(1050))
        self.assertEqual(got["next_predator"], Fraction(196, 10))

    def test_bad_input_refused(self):
        with self.assertRaises(LotkaVolterraError):
            rates(-1, 20, "1/4", "1/100", "8/100000", "1/10")
        with self.assertRaises(LotkaVolterraError):
            rates(1000, -1, "1/4", "1/100", "8/100000", "1/10")
        with self.assertRaises(LotkaVolterraError):
            rates(1000.0, 20, "1/4", "1/100", "8/100000", "1/10")
        with self.assertRaises(LotkaVolterraError):
            euler_step(1000, 20, "1/4", "1/100", "8/100000", "1/10", 0)
        with self.assertRaises(LotkaVolterraError):
            euler_steps(1000, 20, "1/4", "1/100", "8/100000", "1/10", 1, -1)
        with self.assertRaises(LotkaVolterraError):
            euler_steps(1000, 20, "1/4", "1/100", "8/100000", "1/10", 1, 1.5)
        with self.assertRaises(LotkaVolterraError):
            equilibrium("1/4", 0, "8/100000", "1/10")
        with self.assertRaises(LotkaVolterraError):
            equilibrium("1/4", "1/100", 0, "1/10")
        with self.assertRaises(LotkaVolterraError):
            rates(True, 20, "1/4", "1/100", "8/100000", "1/10")
        with self.assertRaises(LotkaVolterraError):
            rates(1000, None, "1/4", "1/100", "8/100000", "1/10")


if __name__ == "__main__":
    unittest.main()
