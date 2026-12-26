"""F238 resumes wish work from saved checkpoints. Mock output is not completion."""
import json
import tempfile
import unittest
from pathlib import Path

from tycluster.eventlog import EventLog
from tycluster.scheduler import Scheduler
from tycluster.schema import add_checkpoint
from tycluster.store import Store
from tycluster.wish_resume import WISH_ID, resume_wish_work, wish_done_from_output
from tycluster.worker import SimulatedCrash, Worker
from tycluster.endpoints import MockEndpoint


class TestWishResume(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.store = Store(self.tmp)
        self.store.init()
        self.log = EventLog(self.tmp)

    def test_f238_resumes_from_saved_checkpoint_after_interruption(self):
        sched = Scheduler(self.store, self.log)
        wish = sched.submit_wish("Write a short poem about rain")
        unit, worker = sched.assign_next(wish["id"])
        with self.assertRaises(SimulatedCrash):
            Worker(self.store, self.log, MockEndpoint(), worker).run_unit(
                unit["id"], crash_after="planned"
            )
        crashed = self.store.load_unit(unit["id"])
        self.assertEqual(crashed["status"], "working")
        self.assertIn("planned", [item["step"] for item in crashed["checkpoints"]])
        lock = self.tmp / "locks" / f"{unit['id']}.lock"
        lock.write_text(json.dumps({"owner": worker, "pid": 999999999}), encoding="utf-8")

        report = resume_wish_work(self.tmp)
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertEqual(report["label"], "resumed")
        self.assertFalse(report["done"])
        self.assertFalse(report["mock_output_accepted"])
        self.assertEqual(len(report["recovered"]), 1)
        recovered = report["recovered"][0]
        self.assertEqual(recovered["unit_id"], unit["id"])
        self.assertEqual(recovered["status"], "ready")
        self.assertIn("planned", recovered["checkpoint_steps"])
        self.assertIn("recovered", recovered["checkpoint_steps"])
        saved = self.store.load_unit(unit["id"])
        self.assertEqual(saved["status"], "ready")
        self.assertIn("planned", [item["step"] for item in saved["checkpoints"]])

    def test_mock_output_does_not_mark_f238_done(self):
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F238-1"))
        self.assertFalse(wish_done_from_output(""))
        report = resume_wish_work(self.tmp)
        self.assertEqual(report["label"], "idle")
        self.assertFalse(report["done"])
        self.assertFalse(report["mock_output_accepted"])
        self.assertIn("mock output does not make it done", report["note"])
        self.assertFalse(wish_done_from_output(report["note"]))

    def test_f238_keeps_an_existing_checkpoint_when_recovering(self):
        sched = Scheduler(self.store, self.log)
        wish = sched.submit_wish("List three garden chores")
        unit, worker = sched.assign_next(wish["id"])
        loaded = self.store.load_unit(unit["id"])
        loaded["status"] = "working"
        add_checkpoint(loaded, "planned", "inputs gathered")
        self.store.save_unit(loaded)
        report = resume_wish_work(self.tmp)
        self.assertEqual(report["recovered"][0]["unit_id"], unit["id"])
        self.assertIn("planned", report["recovered"][0]["checkpoint_steps"])
        self.assertFalse(report["done"])


if __name__ == "__main__":
    unittest.main()
