"""F003 runs a local plan-work-grade loop and a small topic grouping."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_local_loop import (
    LocalLoopError,
    WISH_ID,
    group_topics,
    resume_loop,
    run_one_step,
    start_loop,
    wish_done_from_output,
)


class TestWishLocalLoop(unittest.TestCase):
    def test_f003_plans_works_grades_and_pauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            started = start_loop(store)
            self.assertEqual(started["wish_id"], WISH_ID)
            self.assertFalse(started["done"])
            self.assertFalse(started["ceaseless"])
            plan = run_one_step(store)
            work = run_one_step(store)
            grade = run_one_step(store)
            paused = run_one_step(store)
            self.assertEqual(plan["step"], "plan")
            self.assertEqual(work["step"], "work")
            self.assertEqual(grade["step"], "grade")
            self.assertTrue(grade["grade"]["passed"])
            self.assertEqual(paused["label"], "paused")
            self.assertFalse(paused["done"])
            self.assertEqual(paused["steps_done"], ["plan", "work", "grade"])

    def test_f003_resumes_from_a_checkpoint_and_groups_topics(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            start_loop(store)
            run_one_step(store)
            resumed = resume_loop(store)
            self.assertEqual(resumed["label"], "resumed")
            self.assertEqual(resumed["steps_done"], ["plan"])
            self.assertEqual(resumed["next"]["step"], "work")
            grouped = group_topics([
                "wish units split wish work",
                "wish units keep wish records",
                "exact rational interval arithmetic",
            ])
            self.assertFalse(grouped["bertopic"])
            self.assertEqual(grouped["method"], "stdlib word counts")
            self.assertEqual(grouped["labels"][0], "wish")
            self.assertEqual(grouped["labels"][1], "wish")
            self.assertEqual(grouped["groups"]["wish"], [0, 1])
            self.assertNotEqual(grouped["labels"][2], "wish")

    def test_f003_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            started = start_loop(store)
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F003-1"))
            self.assertFalse(wish_done_from_output(started["note"]))
            self.assertFalse(started["done"])
            self.assertIn("Mock output does not make it done", started["note"])
            with self.assertRaises(LocalLoopError):
                group_topics([])
            with self.assertRaises(LocalLoopError):
                start_loop(store, "   ")


if __name__ == "__main__":
    unittest.main()
