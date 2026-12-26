"""F007 records a cited research summary on brain-inspired AI."""
import unittest

from tycluster.wish_brain import (
    HASSABIS_SOURCE,
    LECUN_SOURCE,
    WISH_ID,
    research_note,
    wish_done_from_output,
)


class TestWishBrain(unittest.TestCase):
    def test_f007_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(HASSABIS_SOURCE, note["sources"])
        self.assertIn(LECUN_SOURCE, note["sources"])
        self.assertIn("guide", note["established"])
        self.assertIn("backpropagation", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f007_notes_unsafe_comparison_and_has_no_drug_content(self):
        note = research_note()
        self.assertIn("noted only as unsafe", note["limits"])
        self.assertIn("no drug content", note["limits"])
        self.assertIn("does not claim that current AI works like a human brain", note["limits"])
        lowered = " ".join(
            str(note[key]) for key in ("established", "open_question", "speculation", "limits", "note")
        ).lower()
        self.assertNotIn("dose", lowered)
        self.assertNotIn("alkaloid", lowered)
        self.assertNotIn("ingest", lowered)
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f007_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F007-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
