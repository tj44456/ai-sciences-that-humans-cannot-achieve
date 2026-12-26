"""F135 divides a wish into units among components. Mock output is not completion."""
import unittest

from tycluster.wish_workload import (
    WISH_ID,
    WorkloadError,
    divide_wish_workload,
    wish_done_from_output,
)


class TestWishWorkload(unittest.TestCase):
    def test_f135_splits_a_wish_across_components(self):
        plan = divide_wish_workload(
            "Plan a garden; list the plants; write a watering schedule.",
            ["alpha-1", "alpha-2", "omega-checker"],
        )
        self.assertEqual(plan["wish_id"], WISH_ID)
        self.assertEqual(plan["label"], "planned")
        self.assertFalse(plan["done"])
        self.assertFalse(plan["mock_output_accepted"])
        self.assertGreaterEqual(len(plan["units"]), 2)
        assigned = [unit["component"] for unit in plan["units"]]
        self.assertEqual(assigned[0], "alpha-1")
        self.assertEqual(assigned[1], "alpha-2")
        self.assertTrue(set(assigned) <= {"alpha-1", "alpha-2", "omega-checker"})
        for unit in plan["units"]:
            self.assertEqual(unit["status"], "planned")
            self.assertNotIn("MOCK OUTPUT", unit["goal"])

    def test_f135_refuses_missing_components_and_does_not_claim_done(self):
        with self.assertRaises(WorkloadError):
            divide_wish_workload("Plan a garden; list the plants.", [])
        with self.assertRaises(WorkloadError):
            divide_wish_workload("   ", ["alpha-1"])
        plan = divide_wish_workload("Plan a garden.", ["alpha-1"])
        self.assertFalse(plan["done"])
        self.assertIn("mock output does not make it done", plan["note"])

    def test_mock_output_does_not_mark_f135_done(self):
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F135-1"))
        self.assertFalse(wish_done_from_output(""))
        plan = divide_wish_workload(
            "Divide the workloads of the wishes into units among components, Folding@home style.",
            ["alpha-1", "omega-checker"],
        )
        self.assertFalse(plan["done"])
        self.assertFalse(plan["mock_output_accepted"])
        self.assertFalse(wish_done_from_output(plan["note"]))


if __name__ == "__main__":
    unittest.main()
