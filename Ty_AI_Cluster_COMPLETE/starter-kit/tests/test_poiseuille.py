"""Poiseuille laminar-flow calculator tests.

Standard library only.
"""
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.poiseuille import (  # noqa: E402
    OPENSTAX_DOUBLE_RADIUS_RESISTANCE_FACTOR,
    OPENSTAX_HALF_FLOW_RADIUS_RATIO,
    OPENSTAX_IV_ENTRANCE_PRESSURE_PA,
    OPENSTAX_IV_FLOW_M3_S,
    OPENSTAX_IV_LENGTH_M,
    OPENSTAX_IV_RADIUS_M,
    OPENSTAX_RADIUS_95_FLOW_FACTOR,
    OPENSTAX_VEIN_PRESSURE_PA,
    OPENSTAX_WATER_VISCOSITY_PA_S,
    PoiseuilleError,
    poiseuille_flow_rate,
    poiseuille_pressure_drop,
    poiseuille_resistance,
    radius_ratio_for_flow_ratio,
)

# OpenStax College Physics 2e, section 12.4, Example 12.8.
# IV saline: Q = 0.120 cm^3/s, needle radius 0.150 mm, length 2.50 cm,
# viscosity of water 1.00e-3 N s/m^2, vein gauge pressure 8.00 mm Hg
# = 1.066e3 N/m^2. Published entrance pressure P2 = 1.62e4 N/m^2.
# Checkable copy:
# https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law
# The published value is rounded to three significant figures, so the
# stated tolerance is 50 N/m^2.
OPENSTAX_PRESSURE_TOLERANCE_PA = 50.0

# Same section: doubling the radius decreases resistance by 2^4 = 16.
OPENSTAX_RESISTANCE_FACTOR_TOLERANCE = 1.0e-12

# Example 12.7: half flow gives r2 = 0.841 r1. Published to three
# decimal places, so the stated tolerance is 0.001.
OPENSTAX_RADIUS_RATIO_TOLERANCE = 0.001

# Same section: a 5% radius decrease reduces flow to about 0.81.
# Published to two decimal places, so the stated tolerance is 0.01.
OPENSTAX_FLOW_FACTOR_TOLERANCE = 0.01


class TestPoiseuilleCalculator(unittest.TestCase):
    def test_openstax_iv_entrance_pressure_reference(self):
        drop = poiseuille_pressure_drop(
            OPENSTAX_IV_FLOW_M3_S,
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        entrance = drop["pressure_drop"] + OPENSTAX_VEIN_PRESSURE_PA
        self.assertEqual(drop["label"], "computed")
        self.assertEqual(drop["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            entrance,
            OPENSTAX_IV_ENTRANCE_PRESSURE_PA,
            delta=OPENSTAX_PRESSURE_TOLERANCE_PA,
        )
        recovered = poiseuille_flow_rate(
            drop["pressure_drop"],
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        self.assertAlmostEqual(
            recovered["flow"], OPENSTAX_IV_FLOW_M3_S, places=18
        )

    def test_openstax_doubling_radius_decreases_resistance_by_16(self):
        small = poiseuille_resistance(
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        large = poiseuille_resistance(
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            2.0 * OPENSTAX_IV_RADIUS_M,
        )
        self.assertEqual(small["label"], "computed")
        self.assertEqual(small["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            small["resistance"] / large["resistance"],
            OPENSTAX_DOUBLE_RADIUS_RESISTANCE_FACTOR,
            delta=OPENSTAX_RESISTANCE_FACTOR_TOLERANCE,
        )

    def test_openstax_half_flow_radius_ratio_reference(self):
        got = radius_ratio_for_flow_ratio(0.5)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["radius_ratio"],
            OPENSTAX_HALF_FLOW_RADIUS_RATIO,
            delta=OPENSTAX_RADIUS_RATIO_TOLERANCE,
        )

    def test_openstax_five_percent_radius_flow_factor_reference(self):
        baseline = poiseuille_flow_rate(
            1000.0,
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        narrowed = poiseuille_flow_rate(
            1000.0,
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            0.95 * OPENSTAX_IV_RADIUS_M,
        )
        self.assertEqual(narrowed["label"], "computed")
        self.assertAlmostEqual(
            narrowed["flow"] / baseline["flow"],
            OPENSTAX_RADIUS_95_FLOW_FACTOR,
            delta=OPENSTAX_FLOW_FACTOR_TOLERANCE,
        )

    def test_zero_flow_gives_zero_pressure_drop(self):
        got = poiseuille_pressure_drop(
            0.0,
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        self.assertEqual(got["pressure_drop"], 0.0)
        self.assertEqual(got["mean_velocity"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_zero_pressure_drop_gives_zero_flow(self):
        got = poiseuille_flow_rate(
            0.0,
            OPENSTAX_WATER_VISCOSITY_PA_S,
            OPENSTAX_IV_LENGTH_M,
            OPENSTAX_IV_RADIUS_M,
        )
        self.assertEqual(got["flow"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(PoiseuilleError):
            poiseuille_resistance(0.0, 0.025, 0.00015)
        with self.assertRaises(PoiseuilleError):
            poiseuille_resistance(0.001, 0.0, 0.00015)
        with self.assertRaises(PoiseuilleError):
            poiseuille_resistance(0.001, 0.025, 0.0)
        with self.assertRaises(PoiseuilleError):
            poiseuille_resistance(True, 0.025, 0.00015)
        with self.assertRaises(PoiseuilleError):
            poiseuille_resistance("0.001", 0.025, 0.00015)
        with self.assertRaises(PoiseuilleError):
            poiseuille_flow_rate(-1.0, 0.001, 0.025, 0.00015)
        with self.assertRaises(PoiseuilleError):
            poiseuille_pressure_drop(-1.0, 0.001, 0.025, 0.00015)
        with self.assertRaises(PoiseuilleError):
            radius_ratio_for_flow_ratio(0.0)


if __name__ == "__main__":
    unittest.main()
