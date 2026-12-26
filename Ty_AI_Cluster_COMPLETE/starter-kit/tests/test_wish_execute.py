"""F034 records a cited explainer of how code is executed."""
import unittest

from tycluster.wish_execute import (
    DEEP_LEARNING_SOURCE,
    EDVAC_SOURCE,
    FIXTURE_SUM,
    PYTHON_DIS_SOURCE,
    PYTHON_EXEC_SOURCE,
    WISH_ID,
    fixture_run,
    research_note,
    wish_done_from_output,
)


class TestWishExecute(unittest.TestCase):
    def test_f034_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(EDVAC_SOURCE, note["sources"])
        self.assertIn(PYTHON_EXEC_SOURCE, note["sources"])
        self.assertIn(PYTHON_DIS_SOURCE, note["sources"])
        self.assertIn(DEEP_LEARNING_SOURCE, note["sources"])
        self.assertIn("stored-program", note["established"])
        self.assertIn("execution frame", note["established"])
        self.assertIn("CPython bytecode", note["established"])
        self.assertIn("deep learning", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f034_fixture_runs_locally_and_refuses_decompile(self):
        fixture = fixture_run()
        note = research_note()
        self.assertEqual(fixture["result"], FIXTURE_SUM)
        self.assertTrue(fixture["matches"])
        self.assertTrue(fixture["own_fixture_only"])
        self.assertTrue(fixture["opnames"])
        self.assertFalse(fixture["decompiles_third_party"])
        self.assertFalse(fixture["software_reverse_engineering"])
        self.assertFalse(fixture["bypasses_security"])
        self.assertFalse(note["decompiles_third_party"])
        self.assertFalse(note["software_reverse_engineering"])
        self.assertFalse(note["bypasses_security"])
        self.assertIn("does not decompile third-party software", note["limits"])
        self.assertIn("does not reverse engineer software", note["limits"])
        self.assertIn("does not bypass security", note["limits"])

    def test_f034_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F034-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
