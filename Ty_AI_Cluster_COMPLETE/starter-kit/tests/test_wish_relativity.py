"""F008 records a cited research summary on theory-building science."""
import unittest

from tycluster.wish_relativity import (
    ASHBY_SOURCE,
    EINSTEIN_1905_SOURCE,
    EINSTEIN_1916_SOURCE,
    WISH_ID,
    desk_gamma,
    research_note,
    wish_done_from_output,
)


class TestWishRelativity(unittest.TestCase):
    def test_f008_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(EINSTEIN_1905_SOURCE, note["sources"])
        self.assertIn(EINSTEIN_1916_SOURCE, note["sources"])
        self.assertIn(ASHBY_SOURCE, note["sources"])
        self.assertIn("special relativity", note["established"])
        self.assertIn("general relativity", note["established"])
        self.assertIn("GPS", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f008_keeps_forward_dilation_and_open_time_travel_apart(self):
        note = research_note()
        calc = desk_gamma(0.6)
        self.assertAlmostEqual(calc["gamma"], 1.25, places=12)
        self.assertEqual(calc["c_m_s"], 299792458)
        self.assertIn("Forward time dilation only", calc["note"])
        self.assertAlmostEqual(note["desk_calculation"]["gamma"], 1.25, places=12)
        self.assertIn("Backward time travel stays open", note["open_question"])
        self.assertIn("does not claim that a time machine works", note["limits"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f008_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F008-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
