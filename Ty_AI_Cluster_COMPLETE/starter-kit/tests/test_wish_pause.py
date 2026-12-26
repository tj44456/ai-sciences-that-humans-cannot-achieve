"""F225 pauses and resumes a computation, and important work keeps priority."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_pause import (
    PauseError,
    WISH_ID,
    order_by_priority,
    pause_computation,
    resume_computation,
    wish_done_from_output,
)


class TestWishPause(unittest.TestCase):
    def test_f225_pauses_and_resumes_from_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paused.json"
            paused = pause_computation(path, {"step": 4, "partial": "half done"})
            self.assertEqual(paused["wish_id"], WISH_ID)
            self.assertEqual(paused["label"], "paused")
            self.assertFalse(paused["done"])
            self.assertFalse(paused["mock_output_accepted"])
            resumed = resume_computation(path)
            self.assertEqual(resumed["label"], "resumed")
            self.assertEqual(resumed["state"], {"step": 4, "partial": "half done"})
            self.assertFalse(resumed["done"])
            self.assertFalse(resumed["mock_output_accepted"])

    def test_f225_keeps_important_work_first(self):
        ordered = order_by_priority([
            {"id": "low-1", "priority": "low"},
            {"id": "normal-1", "priority": "normal"},
            {"id": "important-1", "priority": "important"},
            {"id": "important-2", "priority": "important"},
        ])
        self.assertEqual(
            [item["id"] for item in ordered],
            ["important-1", "important-2", "normal-1", "low-1"],
        )
        with self.assertRaises(PauseError):
            order_by_priority([{"id": "bad", "priority": "urgent"}])

    def test_mock_output_does_not_mark_f225_done(self):
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F225-1"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paused.json"
            paused = pause_computation(path, {"step": 1})
            self.assertFalse(wish_done_from_output(paused["note"]))
            self.assertIn("mock output does not make it done", paused["note"])
        with self.assertRaises(PauseError):
            resume_computation(Path(tempfile.mkdtemp()) / "missing.json")


if __name__ == "__main__":
    unittest.main()
