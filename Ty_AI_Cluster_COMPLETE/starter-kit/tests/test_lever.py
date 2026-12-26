"""Biomechanics lever calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.lever import (  # noqa: E402
    BODY_PHYSICS_BICEPS_LB,
    BODY_PHYSICS_EFFORT_ARM_IN,
    BODY_PHYSICS_LOAD_ARM_IN,
    BODY_PHYSICS_LOAD_LB,
    BODY_PHYSICS_MECHANICAL_ADVANTAGE,
    OPENSTAX_BICEPS_ARM_M,
    OPENSTAX_BICEPS_FORCE_N,
    OPENSTAX_COMBINED_WEIGHT_N,
    OPENSTAX_ELBOW_FORCE_N,
    OPENSTAX_FORCE_RATIO,
    OPENSTAX_FOREARM_ARM_M,
    OPENSTAX_FOREARM_MASS_KG,
    OPENSTAX_G,
    OPENSTAX_LOAD_ARM_M,
    OPENSTAX_LOAD_MASS_KG,
    LeverError,
    effort_from_load,
    joint_force,
    mechanical_advantage,
    torque,
    two_load_effort,
    weight_from_mass,
)

# OpenStax College Physics 2e, section 9.6, Example 9.4.
# Checkable copy:
# https://openstax.org/books/college-physics-2e/pages/9-6-forces-and-torques-in-muscles-and-joints
# r1 = 0.0400 m, r2 = 0.160 m, r3 = 0.380 m, forearm 2.50 kg,
# load 4.00 kg, g = 9.80 m/s^2. Published F_B = 470 N, combined
# weight 63.7 N, ratio 7.38, elbow force 407 N.
# Exact arithmetic gives F_B = 470.4 N and F_E = 406.7 N.
# The published forces are rounded to three significant figures,
# so the stated force tolerance is 0.5 N. The published ratio
# 7.38 is rounded to three significant figures, so the stated
# ratio tolerance is 0.005. Combined weight 63.7 N is exact.
OPENSTAX_FORCE_TOLERANCE_N = Fraction(1, 2)
OPENSTAX_RATIO_TOLERANCE = Fraction(5, 1000)

# Body Physics 2.0, Body Levers.
# Checkable copy:
# https://openoregon.pressbooks.pub/bodyphysics2ed/chapter/body-levers/
# Effort arm 1.5 in, load arm 13.0 in, load 50 lb. Published
# biceps tension 433 lb. Exact arithmetic gives 433.333... lb.
# The published 433 lb is rounded to the nearest pound, so the
# stated tolerance is 0.5 lb. Mechanical advantage 1.5/13.0 is
# exact.
BODY_PHYSICS_FORCE_TOLERANCE_LB = Fraction(1, 2)


def _openstax_biceps():
    forearm_weight = weight_from_mass(OPENSTAX_FOREARM_MASS_KG, OPENSTAX_G)
    load_weight = weight_from_mass(OPENSTAX_LOAD_MASS_KG, OPENSTAX_G)
    return two_load_effort(
        OPENSTAX_BICEPS_ARM_M,
        OPENSTAX_FOREARM_ARM_M,
        forearm_weight["weight"],
        OPENSTAX_LOAD_ARM_M,
        load_weight["weight"],
    ), forearm_weight["weight"] + load_weight["weight"]


class TestLeverCalculator(unittest.TestCase):
    def test_openstax_biceps_force_470_n_reference(self):
        got, combined = _openstax_biceps()
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["effort_force"], Fraction(4704, 10))
        self.assertEqual(combined, OPENSTAX_COMBINED_WEIGHT_N)
        self.assertLessEqual(
            abs(got["effort_force"] - OPENSTAX_BICEPS_FORCE_N),
            OPENSTAX_FORCE_TOLERANCE_N,
        )
        ratio = got["effort_force"] / combined
        self.assertLessEqual(
            abs(ratio - OPENSTAX_FORCE_RATIO),
            OPENSTAX_RATIO_TOLERANCE,
        )

    def test_openstax_elbow_force_407_n_reference(self):
        biceps, combined = _openstax_biceps()
        got = joint_force(biceps["effort_force"], combined)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["joint_force"], Fraction(4067, 10))
        self.assertLessEqual(
            abs(got["joint_force"] - OPENSTAX_ELBOW_FORCE_N),
            OPENSTAX_FORCE_TOLERANCE_N,
        )

    def test_body_physics_biceps_433_lb_reference(self):
        got = effort_from_load(
            BODY_PHYSICS_LOAD_LB,
            BODY_PHYSICS_EFFORT_ARM_IN,
            BODY_PHYSICS_LOAD_ARM_IN,
        )
        advantage = mechanical_advantage(
            BODY_PHYSICS_EFFORT_ARM_IN, BODY_PHYSICS_LOAD_ARM_IN
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["effort_force"], Fraction(1300, 3))
        self.assertEqual(
            advantage["mechanical_advantage"],
            BODY_PHYSICS_MECHANICAL_ADVANTAGE,
        )
        self.assertLessEqual(
            abs(got["effort_force"] - BODY_PHYSICS_BICEPS_LB),
            BODY_PHYSICS_FORCE_TOLERANCE_LB,
        )

    def test_openstax_right_angle_torque(self):
        forearm_weight = weight_from_mass(OPENSTAX_FOREARM_MASS_KG, OPENSTAX_G)
        got = torque(OPENSTAX_FOREARM_ARM_M, forearm_weight["weight"], 1)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["torque"], Fraction(392, 100))

    def test_fraction_strings_are_accepted(self):
        got = effort_from_load("50", "3/2", "13")
        self.assertEqual(got["effort_force"], Fraction(1300, 3))
        two = two_load_effort("1/25", "4/25", "49/2", "19/50", "196/5")
        self.assertEqual(two["effort_force"], Fraction(4704, 10))

    def test_bad_input_refused(self):
        with self.assertRaises(LeverError):
            torque(-1, 10)
        with self.assertRaises(LeverError):
            torque(1, -10)
        with self.assertRaises(LeverError):
            torque(1.0, 10)
        with self.assertRaises(LeverError):
            torque(1, 10, 2)
        with self.assertRaises(LeverError):
            mechanical_advantage(0, 13)
        with self.assertRaises(LeverError):
            mechanical_advantage("3/2", 0)
        with self.assertRaises(LeverError):
            effort_from_load(-1, "3/2", 13)
        with self.assertRaises(LeverError):
            two_load_effort(0, "4/25", "49/2", "19/50", "196/5")
        with self.assertRaises(LeverError):
            joint_force(10, 20)
        with self.assertRaises(LeverError):
            weight_from_mass(2, 0)
        with self.assertRaises(LeverError):
            torque(True, 10)
        with self.assertRaises(LeverError):
            effort_from_load(50, None, 13)


if __name__ == "__main__":
    unittest.main()
