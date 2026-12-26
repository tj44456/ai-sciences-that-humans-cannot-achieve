"""F018 records a cited spacetime research summary and a small simulation."""
import unittest

from tycluster.wish_spacetime import (
    EINSTEIN_1905_SOURCE,
    HAFELE_OBSERVED_SOURCE,
    HAFELE_PREDICTED_SOURCE,
    HAWKING_SOURCE,
    WISH_ID,
    SpacetimeError,
    refuse_backward_traversal,
    research_note,
    simulate_forward,
    wish_done_from_output,
)


class TestWishSpacetime(unittest.TestCase):
    def test_f018_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(EINSTEIN_1905_SOURCE, note["sources"])
        self.assertIn(HAFELE_PREDICTED_SOURCE, note["sources"])
        self.assertIn(HAFELE_OBSERVED_SOURCE, note["sources"])
        self.assertIn(HAWKING_SOURCE, note["sources"])
        self.assertIn("time dilation", note["established"])
        self.assertIn("59 plus or minus 10 nanoseconds", note["established"])
        self.assertIn("273 plus or minus 7 nanoseconds", note["established"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f018_simulates_forward_and_refuses_backward(self):
        sim = simulate_forward(0.6, 1.25)
        self.assertAlmostEqual(sim["gamma"], 1.25, places=12)
        self.assertAlmostEqual(sim["proper_time_s"], 1.0, places=12)
        self.assertEqual(sim["c_m_s"], 299792458)
        self.assertEqual(sim["direction"], "forward")
        note = research_note()
        self.assertAlmostEqual(note["forward_simulation"]["gamma"], 1.25, places=12)
        self.assertFalse(note["backward_traversal"])
        with self.assertRaises(SpacetimeError):
            refuse_backward_traversal()
        with self.assertRaises(SpacetimeError):
            simulate_forward(1.0, 1.0)
        self.assertIn("does not claim that a time machine works", note["limits"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f018_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F018-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
