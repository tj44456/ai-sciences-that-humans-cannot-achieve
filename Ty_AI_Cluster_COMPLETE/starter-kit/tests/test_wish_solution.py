"""F162 checks that a proposed solution lists the required parts."""
import unittest

from tycluster.wish_solution import (
    REQUIRED_FIELDS,
    SolutionError,
    WISH_ID,
    check_proposed_solution,
    wish_done_from_output,
)


COMPLETE = {
    "conditions": "The kit is running locally.",
    "steps": ["Write the checklist.", "Run the tests."],
    "verification": "The checklist refuses a missing field.",
    "failure_detection": "A missing field raises SolutionError.",
    "feedback": "The report names the missing field.",
}


class TestWishSolution(unittest.TestCase):
    def test_f162_accepts_a_complete_proposed_solution(self):
        report = check_proposed_solution(COMPLETE)
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertEqual(report["label"], "checked")
        self.assertTrue(report["complete"])
        self.assertEqual(report["fields"], list(REQUIRED_FIELDS))
        self.assertFalse(report["done"])
        self.assertFalse(report["mock_output_accepted"])

    def test_f162_refuses_a_proposal_missing_a_required_part(self):
        incomplete = dict(COMPLETE)
        incomplete["failure_detection"] = "  "
        with self.assertRaises(SolutionError) as raised:
            check_proposed_solution(incomplete)
        self.assertIn("failure_detection", str(raised.exception))
        with self.assertRaises(SolutionError):
            check_proposed_solution({"conditions": "only this"})
        with self.assertRaises(SolutionError):
            check_proposed_solution("not a proposal")

    def test_mock_output_does_not_mark_f162_done(self):
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F162-1"))
        report = check_proposed_solution(COMPLETE)
        self.assertFalse(report["done"])
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
