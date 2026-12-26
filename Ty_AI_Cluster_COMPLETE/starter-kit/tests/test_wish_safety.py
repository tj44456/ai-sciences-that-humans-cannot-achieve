"""F005 records a cited research summary on AI safety."""
import unittest

from tycluster.wish_safety import (
    NIST_GAI_SOURCE,
    NIST_RMF_SOURCE,
    RMF_FUNCTIONS,
    WISH_ID,
    research_note,
    wish_done_from_output,
)


class TestWishSafety(unittest.TestCase):
    def test_f005_research_note_cites_nist_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertEqual(tuple(note["rmf_functions"]), RMF_FUNCTIONS)
        self.assertIn(NIST_RMF_SOURCE, note["sources"])
        self.assertIn(NIST_GAI_SOURCE, note["sources"])
        self.assertIn("Govern, Map, Measure, and Manage", note["established"])
        self.assertIn("voluntary", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f005_does_not_monitor_other_peoples_systems(self):
        note = research_note()
        self.assertIn("does not monitor other people's systems", note["limits"])
        self.assertIn("does not weaken safety limits", note["limits"])
        self.assertIn(
            "does not give methods for building a more capable AI",
            note["limits"],
        )
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f005_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F005-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
