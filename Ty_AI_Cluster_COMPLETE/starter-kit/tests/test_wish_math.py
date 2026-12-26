"""F020 records a cited research summary of mathematics in finished and unfinished work."""
import unittest

from tycluster.wish_math import (
    GAUSS_SOURCE,
    KEPLER_SOURCE,
    LAPLACE_SOURCE,
    NASA_FACT_SOURCE,
    NEWTON_SOURCE,
    RIEMANN_SOURCE,
    WISH_ID,
    MathNoteError,
    kepler_third_law_check,
    least_squares_mean,
    research_note,
    wish_done_from_output,
)


class TestWishMath(unittest.TestCase):
    def test_f020_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(KEPLER_SOURCE, note["sources"])
        self.assertIn(NEWTON_SOURCE, note["sources"])
        self.assertIn(GAUSS_SOURCE, note["sources"])
        self.assertIn(LAPLACE_SOURCE, note["sources"])
        self.assertIn(NASA_FACT_SOURCE, note["sources"])
        self.assertIn(RIEMANN_SOURCE, note["sources"])
        self.assertIn("Harmonices Mundi", note["finished_work"])
        self.assertIn("Principia Mathematica", note["finished_work"])
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f020_keeps_finished_and_unfinished_work_apart(self):
        note = research_note()
        kepler = kepler_third_law_check()
        squares = least_squares_mean([1.0, 2.0, 3.0])
        self.assertIn("Riemann's 1859 paper", note["unfinished_work"])
        self.assertIn("remains unproved", note["unfinished_work"])
        self.assertIn("stay apart", note["unfinished_work"])
        self.assertNotIn("Riemann", note["finished_work"])
        self.assertTrue(kepler["matches_within_table_rounding"])
        self.assertLessEqual(kepler["relative_difference"], 0.01)
        self.assertEqual(squares["mean"], 2.0)
        self.assertEqual(squares["residual_sum"], 2.0)
        with self.assertRaises(MathNoteError):
            least_squares_mean([])
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])
        self.assertIn("does not mark Riemann's hypothesis as proven", note["limits"])

    def test_f020_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F020-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
