"""F011 runs a local learn-plan-test-correct-act goal loop."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_goal import (
    ACTION_NAME,
    LESSONS_NAME,
    WISH_ID,
    GoalLoopError,
    refuse_real_world_action,
    resume_goal,
    run_one_step,
    start_goal,
    wish_done_from_output,
)


class TestWishGoal(unittest.TestCase):
    def test_f011_learns_plans_tests_corrects_acts_and_pauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            started = start_goal(store)
            self.assertEqual(started["wish_id"], WISH_ID)
            self.assertFalse(started["done"])
            self.assertFalse(started["forever"])
            self.assertTrue(started["approval_gated"])
            learn = run_one_step(store)
            plan = run_one_step(store)
            test = run_one_step(store)
            correct = run_one_step(store)
            act = run_one_step(store)
            paused = run_one_step(store)
            self.assertEqual(learn["step"], "learn")
            self.assertEqual(plan["step"], "plan")
            self.assertEqual(test["step"], "test")
            self.assertTrue(test["grade"]["passed"])
            self.assertEqual(correct["step"], "correct")
            self.assertEqual(act["step"], "act")
            self.assertFalse(act["real_world_action"])
            self.assertEqual(paused["label"], "paused")
            self.assertFalse(paused["done"])
            self.assertEqual(
                paused["steps_done"],
                ["learn", "plan", "test", "correct", "act"],
            )
            lessons = (store / "knowledge" / LESSONS_NAME).read_text(encoding="utf-8")
            self.assertIn("F011 passed", lessons)
            action = (store / ACTION_NAME).read_text(encoding="utf-8")
            self.assertIn("Real-world action waits for Ty", action)

    def test_f011_resumes_and_refuses_real_world_action(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            start_goal(store)
            run_one_step(store)
            resumed = resume_goal(store)
            self.assertEqual(resumed["label"], "resumed")
            self.assertEqual(resumed["steps_done"], ["learn"])
            self.assertEqual(resumed["next"]["step"], "plan")
            self.assertFalse(resumed["done"])
            self.assertFalse(resumed["forever"])
            with self.assertRaises(GoalLoopError):
                refuse_real_world_action()
            with self.assertRaises(GoalLoopError):
                start_goal(store, "   ")

    def test_f011_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            started = start_goal(store)
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F011-1"))
            self.assertFalse(wish_done_from_output(started["note"]))
            self.assertFalse(started["done"])
            self.assertIn("Mock output does not make it done", started["note"])
            with self.assertRaises(GoalLoopError):
                resume_goal(Path(tmp) / "missing")


if __name__ == "__main__":
    unittest.main()
