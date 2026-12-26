"""Tissue heat-balance calculator tests.

Standard library only.
"""
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.tissue_heat import (  # noqa: E402
    OPENSTAX_BODY_AREA_M2,
    OPENSTAX_BODY_CONDUCTION_W,
    OPENSTAX_CORE_TEMP_C,
    OPENSTAX_EXERCISE_HEAT_LOSS_W,
    OPENSTAX_EXERCISE_MASS_KG,
    OPENSTAX_EXERCISE_METABOLIC_W,
    OPENSTAX_EXERCISE_T_END_C,
    OPENSTAX_EXERCISE_T_START_C,
    OPENSTAX_EXERCISE_TIME_S,
    OPENSTAX_FATTY_TISSUE_K_W_M_C,
    OPENSTAX_HUMAN_BODY_C_J_KG_C,
    OPENSTAX_PROBLEM44_AREA_M2,
    OPENSTAX_PROBLEM44_CONDUCTION_W,
    OPENSTAX_PROBLEM44_DELTA_T_C,
    OPENSTAX_PROBLEM44_INTAKE_KCAL_DAY,
    OPENSTAX_PROBLEM44_PERCENT,
    OPENSTAX_PROBLEM44_THICKNESS_M,
    OPENSTAX_SKIN_TEMP_C,
    OPENSTAX_TISSUE_THICKNESS_M,
    TissueHeatError,
    conduction_power,
    conduction_share_of_daily_intake,
    heat_balance,
    required_heat_loss_power,
    stored_heat,
)

# OpenStax College Physics 2e, Chapter 14 answer key, problem 32.
# Core 37.0 C, skin 34.0 C, tissue thickness 1.00 cm, area 1.40 m^2.
# Table 14.3 fatty-tissue conductivity 0.2 J/s m C.
# Published conduction rate 84.0 W.
# Checkable copies:
# https://openstax.org/books/college-physics-2e/pages/14-problems-exercises
# https://openstax.org/books/college-physics-2e/pages/chapter-14
# https://openstax.org/books/college-physics-2e/pages/14-5-conduction
# The published value is rounded to 0.1 W, so the stated tolerance
# is 0.05 W.
OPENSTAX_CONDUCTION_TOLERANCE_W = 0.05

# Same answer key, problem 44: 20.0 W and 17.2% of 2400 kcal/day.
# Published percent is rounded to 0.1 percentage point, so the
# stated tolerance is 0.05 percentage points.
OPENSTAX_PERCENT_TOLERANCE = 0.05

# Same answer key, problem 9: 617 W. Table 14.1 human-body specific
# heat 3500 J/(kg C). The published value is rounded to 1 W, so the
# stated tolerance is 0.5 W.
# https://openstax.org/books/college-physics-2e/pages/14-2-temperature-change-and-heat-capacity
OPENSTAX_HEAT_LOSS_TOLERANCE_W = 0.5


class TestTissueHeatCalculator(unittest.TestCase):
    def test_openstax_body_conduction_84w_reference(self):
        got = conduction_power(
            OPENSTAX_FATTY_TISSUE_K_W_M_C,
            OPENSTAX_BODY_AREA_M2,
            OPENSTAX_CORE_TEMP_C,
            OPENSTAX_SKIN_TEMP_C,
            OPENSTAX_TISSUE_THICKNESS_M,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["power"],
            OPENSTAX_BODY_CONDUCTION_W,
            delta=OPENSTAX_CONDUCTION_TOLERANCE_W,
        )

    def test_openstax_tissue_conduction_20w_reference(self):
        got = conduction_power(
            OPENSTAX_FATTY_TISSUE_K_W_M_C,
            OPENSTAX_PROBLEM44_AREA_M2,
            OPENSTAX_PROBLEM44_DELTA_T_C,
            0.0,
            OPENSTAX_PROBLEM44_THICKNESS_M,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["power"],
            OPENSTAX_PROBLEM44_CONDUCTION_W,
            delta=OPENSTAX_CONDUCTION_TOLERANCE_W,
        )
        share = conduction_share_of_daily_intake(
            got["power"], OPENSTAX_PROBLEM44_INTAKE_KCAL_DAY
        )
        self.assertEqual(share["label"], "computed")
        self.assertAlmostEqual(
            share["percent"],
            OPENSTAX_PROBLEM44_PERCENT,
            delta=OPENSTAX_PERCENT_TOLERANCE,
        )

    def test_openstax_exercise_cooling_617w_reference(self):
        got = required_heat_loss_power(
            OPENSTAX_EXERCISE_MASS_KG,
            OPENSTAX_HUMAN_BODY_C_J_KG_C,
            OPENSTAX_EXERCISE_T_START_C,
            OPENSTAX_EXERCISE_T_END_C,
            OPENSTAX_EXERCISE_TIME_S,
            OPENSTAX_EXERCISE_METABOLIC_W,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["heat_loss_power"],
            OPENSTAX_EXERCISE_HEAT_LOSS_W,
            delta=OPENSTAX_HEAT_LOSS_TOLERANCE_W,
        )
        stored = stored_heat(
            OPENSTAX_EXERCISE_MASS_KG,
            OPENSTAX_HUMAN_BODY_C_J_KG_C,
            OPENSTAX_EXERCISE_T_START_C - OPENSTAX_EXERCISE_T_END_C,
        )
        self.assertEqual(stored["heat"], 840000.0)

    def test_equal_temperatures_give_zero_conduction(self):
        got = conduction_power(
            OPENSTAX_FATTY_TISSUE_K_W_M_C,
            OPENSTAX_BODY_AREA_M2,
            37.0,
            37.0,
            OPENSTAX_TISSUE_THICKNESS_M,
        )
        self.assertEqual(got["power"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_balanced_heat_gives_zero_storage(self):
        got = heat_balance(
            150.0, 150.0, OPENSTAX_EXERCISE_MASS_KG, OPENSTAX_HUMAN_BODY_C_J_KG_C
        )
        self.assertEqual(got["storage_rate"], 0.0)
        self.assertEqual(got["temperature_rate"], 0.0)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")

    def test_bad_input_refused(self):
        with self.assertRaises(TissueHeatError):
            conduction_power(0.0, 1.40, 37.0, 34.0, 0.01)
        with self.assertRaises(TissueHeatError):
            conduction_power(0.2, 0.0, 37.0, 34.0, 0.01)
        with self.assertRaises(TissueHeatError):
            conduction_power(0.2, 1.40, 37.0, 34.0, 0.0)
        with self.assertRaises(TissueHeatError):
            conduction_power(True, 1.40, 37.0, 34.0, 0.01)
        with self.assertRaises(TissueHeatError):
            conduction_power("0.2", 1.40, 37.0, 34.0, 0.01)
        with self.assertRaises(TissueHeatError):
            stored_heat(0.0, 3500.0, 3.0)
        with self.assertRaises(TissueHeatError):
            stored_heat(80.0, 0.0, 3.0)
        with self.assertRaises(TissueHeatError):
            heat_balance(150.0, 150.0, 0.0, 3500.0)
        with self.assertRaises(TissueHeatError):
            required_heat_loss_power(80.0, 3500.0, 40.0, 37.0, 0.0, 150.0)
        with self.assertRaises(TissueHeatError):
            conduction_share_of_daily_intake(20.0, 0.0)


if __name__ == "__main__":
    unittest.main()
