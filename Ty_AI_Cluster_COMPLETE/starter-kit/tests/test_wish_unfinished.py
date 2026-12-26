"""F017 records a cited research summary of unfinished scientific work."""
import unittest

from tycluster.wish_unfinished import (
    CLAY_RULES_SOURCE,
    CLAY_SOURCE,
    CLAY_UPDATE_SOURCE,
    HILBERT_SOURCE,
    PAIS_SOURCE,
    WISH_ID,
    research_note,
    wish_done_from_output,
)


class TestWishUnfinished(unittest.TestCase):
    def test_f017_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(HILBERT_SOURCE, note["sources"])
        self.assertIn(CLAY_SOURCE, note["sources"])
        self.assertIn(CLAY_UPDATE_SOURCE, note["sources"])
        self.assertIn(CLAY_RULES_SOURCE, note["sources"])
        self.assertIn(PAIS_SOURCE, note["sources"])
        self.assertIn("Hilbert's 1900 Paris lecture", note["established"])
        self.assertIn("unfinished", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f017_keeps_claimed_proofs_open(self):
        note = research_note()
        self.assertIn("independent replication", note["open_question"])
        self.assertIn("general acceptance", note["open_question"])
        self.assertIn("does not mark a claimed proof as proven", note["limits"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f017_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F017-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
