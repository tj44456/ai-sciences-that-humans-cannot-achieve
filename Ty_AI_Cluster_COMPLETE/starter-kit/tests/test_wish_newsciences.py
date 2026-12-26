"""F033 records a cited research summary of sciences that create new sciences."""
import unittest

from tycluster.wish_newsciences import (
    CONVERGENCE_SOURCE,
    DESIGN_GUIDELINES,
    DESIGN_SOURCE,
    NASA_SE_SOURCE,
    SCISCI_SOURCE,
    WISH_ID,
    research_note,
    wish_done_from_output,
)


class TestWishNewSciences(unittest.TestCase):
    def test_f033_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(SCISCI_SOURCE, note["sources"])
        self.assertIn(CONVERGENCE_SOURCE, note["sources"])
        self.assertIn(DESIGN_SOURCE, note["sources"])
        self.assertIn(NASA_SE_SOURCE, note["sources"])
        self.assertIn("science of science", note["established"])
        self.assertIn("convergence", note["established"])
        self.assertIn("design science", note["established"])
        self.assertIn("systems engineering", note["established"])
        self.assertEqual(len(DESIGN_GUIDELINES), 7)
        self.assertEqual(note["design_guidelines"][0], "Design as an Artifact")
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f033_does_not_claim_a_new_science_was_created(self):
        note = research_note()
        self.assertFalse(note["creates_new_science"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])
        self.assertIn("does not create a new science", note["limits"])
        self.assertIn("does not claim that a new science has been created", note["open_question"])

    def test_f033_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F033-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
