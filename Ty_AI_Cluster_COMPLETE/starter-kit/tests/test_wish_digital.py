"""F012 runs wish jobs as a small fully digital software system."""
import unittest

from tycluster.wish_digital import (
    WISH_ID,
    DigitalSystemError,
    refuse_build_computer,
    run_digital_system,
    wish_done_from_output,
)

WORKERS = [
    {"name": "planner", "kind": "cpu"},
    {"name": "batcher", "kind": "gpu"},
]
WISHES = [
    "queue one local wish job",
    "assign the next job to a software worker",
]


class TestWishDigital(unittest.TestCase):
    def test_f012_runs_jobs_on_cpu_and_gpu_analogies(self):
        report = run_digital_system(WISHES, WORKERS)
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertTrue(report["fully_digital"])
        self.assertFalse(report["hardware"])
        self.assertFalse(report["complete_computer"])
        self.assertFalse(report["done"])
        self.assertEqual(report["jobs"][0]["worker"], "planner")
        self.assertEqual(report["jobs"][0]["kind"], "cpu")
        self.assertEqual(report["jobs"][1]["worker"], "batcher")
        self.assertEqual(report["jobs"][1]["kind"], "gpu")
        self.assertEqual(report["jobs"][0]["pipeline"], ["fetch", "plan", "execute", "verify"])
        self.assertIn("F012", report["jobs"][0]["output"])

    def test_f012_refuses_building_a_complete_computer(self):
        with self.assertRaises(DigitalSystemError):
            refuse_build_computer()
        with self.assertRaises(DigitalSystemError):
            run_digital_system([], WORKERS)
        with self.assertRaises(DigitalSystemError):
            run_digital_system(WISHES, [{"name": "planner", "kind": "tpu"}])
        report = run_digital_system(WISHES, WORKERS)
        self.assertIn("does not build a complete computer", report["limits"])
        self.assertFalse(report["complete_computer"])

    def test_f012_mock_output_does_not_mark_done(self):
        report = run_digital_system(WISHES, WORKERS)
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F012-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
