"""F030 records a cited study of how an ordinary sink faucet works."""
import unittest

from tycluster.wish_reverse import (
    CHIKOFSKY_SOURCE,
    FAUCET_SOURCE,
    FEDERAL_MAX_GPM,
    LEAK_GALLONS_PER_MONTH,
    WATERSENSE_MAX_GPM,
    WATERSENSE_MAX_PSI,
    WATERSENSE_MIN_GPM,
    WATERSENSE_MIN_PSI,
    WATERSENSE_SOURCE,
    WISH_ID,
    ReverseStudyError,
    refuse_software_reverse,
    research_note,
    wish_done_from_output,
)


class TestWishReverse(unittest.TestCase):
    def test_f030_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(CHIKOFSKY_SOURCE, note["sources"])
        self.assertIn(FAUCET_SOURCE, note["sources"])
        self.assertIn(WATERSENSE_SOURCE, note["sources"])
        self.assertIn("examination", note["established"])
        self.assertIn("rubber washer", note["established"])
        self.assertIn("faucet seat", note["established"])
        self.assertEqual(note["watersense_max_gpm"], WATERSENSE_MAX_GPM)
        self.assertEqual(note["watersense_max_psi"], WATERSENSE_MAX_PSI)
        self.assertEqual(note["watersense_min_gpm"], WATERSENSE_MIN_GPM)
        self.assertEqual(note["watersense_min_psi"], WATERSENSE_MIN_PSI)
        self.assertEqual(note["federal_max_gpm"], FEDERAL_MAX_GPM)
        self.assertEqual(note["leak_gallons_per_month"], LEAK_GALLONS_PER_MONTH)
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f030_refuses_software_reverse_engineering(self):
        note = research_note()
        self.assertFalse(note["software_reverse_engineering"])
        self.assertFalse(note["decompiles"])
        self.assertFalse(note["bypasses_security"])
        self.assertFalse(note["takes_faucet_apart"])
        self.assertIn("does not reverse engineer software", note["limits"])
        self.assertIn("does not decompile", note["limits"])
        self.assertIn("does not bypass security", note["limits"])
        self.assertIn("waits for Ty", note["limits"])
        with self.assertRaises(ReverseStudyError):
            refuse_software_reverse()
        self.assertFalse(note["proven"])
        self.assertFalse(note["done"])

    def test_f030_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F030-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
