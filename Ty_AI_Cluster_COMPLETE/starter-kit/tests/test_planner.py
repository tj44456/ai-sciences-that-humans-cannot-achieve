"""Tests for the M-007 local wish planner."""
import unittest

from tycluster.planner import plan_wish, planned_units
from tycluster.schema import validate_unit
from tycluster.scheduler import split_wish

WISH = (
    "Make me a one-page plan for learning basic electronics this month, "
    "with a weekly schedule, a parts list with rough costs, and sources."
)


class ScriptedPlanner:
    def __init__(self, reply=None, error=None):
        self.reply = reply
        self.error = error

    def chat(self, system, user):
        if self.error:
            raise self.error
        return self.reply


class TestPlannerOutput(unittest.TestCase):
    def test_existing_split_tests_still_match_fallback_goals(self):
        parts = split_wish(WISH)
        plan = plan_wish(WISH)
        self.assertEqual([u["goal"] for u in plan["units"]], parts)
        self.assertEqual(plan["planner"], "rule-based-fallback")

    def test_plan_keeps_wish_text_exactly_and_emits_acceptance(self):
        plan = plan_wish(WISH)
        self.assertEqual(plan["wish_text"], WISH)
        self.assertGreaterEqual(len(plan["units"]), 1)
        self.assertLessEqual(len(plan["units"]), 6)
        for item in plan["units"]:
            self.assertTrue(item["goal"])
            self.assertIn("output is not empty", item["acceptance"])
            self.assertIn("the original wish text is preserved exactly", item["acceptance"])

    def test_planned_units_are_schema_compatible(self):
        units = planned_units("W-test", WISH)
        self.assertTrue(units)
        for unit in units:
            self.assertEqual(validate_unit(unit), [])
            self.assertEqual(unit["parent_wish"]["text"], WISH)

    def test_fallback_when_no_model_is_available(self):
        plan = plan_wish(WISH, endpoint=None)
        self.assertEqual(plan["planner"], "rule-based-fallback")
        self.assertEqual(plan["wish_text"], WISH)

    def test_fallback_when_model_reply_is_unusable(self):
        plan = plan_wish(WISH, endpoint=ScriptedPlanner(reply="not json"))
        self.assertEqual(plan["planner"], "rule-based-fallback")
        self.assertEqual([u["goal"] for u in plan["units"]], split_wish(WISH))

    def test_model_goals_are_used_when_the_reply_is_valid(self):
        endpoint = ScriptedPlanner(reply='{"goals": ["draft the weekly schedule", "list parts"]}')
        plan = plan_wish(WISH, endpoint=endpoint)
        self.assertEqual(plan["planner"], "model")
        self.assertEqual(plan["wish_text"], WISH)
        self.assertEqual([u["goal"] for u in plan["units"]],
                         ["draft the weekly schedule", "list parts"])
