"""F037 records a cited study summary of sciences, methods, and the Urantia Book."""
import unittest

from tycluster.wish_urantia_methods import (
    FOUNDATION_SOURCE,
    METHOD_SOURCE,
    URANTIA_SOURCE,
    WISH_ID,
    research_note,
    wish_done_from_output,
)


class TestWishUrantiaMethods(unittest.TestCase):
    def test_f037_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertTrue(note["text_treated_as_text"])
        self.assertIn(URANTIA_SOURCE, note["sources"])
        self.assertIn(FOUNDATION_SOURCE, note["sources"])
        self.assertIn(METHOD_SOURCE, note["sources"])
        self.assertIn("12 October 1955", note["established"])
        self.assertIn("scientific method", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f037_treats_belief_as_belief(self):
        note = research_note()
        self.assertFalse(note["develops_science_from_belief"])
        self.assertIn("recorded as belief content", note["belief"])
        self.assertIn("not treated as measured science", note["belief"])
        self.assertIn("does not present belief claims as measured science", note["limits"])
        self.assertIn("does not develop a science from that belief content", note["limits"])
        self.assertIn("F016 stays a separate unfinished wish", note["limits"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f037_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F037-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
