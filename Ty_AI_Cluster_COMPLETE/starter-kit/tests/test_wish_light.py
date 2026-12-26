"""F004 records a cited research note on wavelength, frequency, and HDR."""
import unittest
from fractions import Fraction

from tycluster.wish_light import (
    ITU_SOURCE,
    NIST_SOURCE,
    SPEED_OF_LIGHT_M_S,
    WISH_ID,
    LightError,
    frequency_hz,
    research_note,
    wavelength_m,
    wish_done_from_output,
)


class TestWishLight(unittest.TestCase):
    def test_f004_converts_wavelength_and_frequency_exactly(self):
        # 500 nm light: f = c / lambda, using the exact SI speed of light.
        result = frequency_hz(Fraction(500, 1_000_000_000))
        expected = Fraction(SPEED_OF_LIGHT_M_S) / Fraction(500, 1_000_000_000)
        self.assertEqual(result["wish_id"], WISH_ID)
        self.assertEqual(result["frequency_hz"], str(expected))
        self.assertEqual(result["speed_of_light_m_s"], 299_792_458)
        back = wavelength_m(expected)
        self.assertEqual(back["wavelength_m"], str(Fraction(500, 1_000_000_000)))
        with self.assertRaises(LightError):
            frequency_hz(0.5)
        with self.assertRaises(LightError):
            frequency_hz(0)

    def test_f004_research_note_cites_sources_and_missing_simulator(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["proven"])
        self.assertFalse(note["simulator_file_present"])
        self.assertIn("not present in this repository", note["simulator_note"])
        self.assertIn(NIST_SOURCE, note["sources"])
        self.assertIn(ITU_SOURCE, note["sources"])
        self.assertIn("299792458", note["established"])
        self.assertIn("630 nm", note["established"])
        self.assertEqual(note["evidence_status"], "literature")
        red = note["example_630_nm"]
        expected = Fraction(SPEED_OF_LIGHT_M_S) / Fraction(630, 1_000_000_000)
        self.assertEqual(red["frequency_hz"], str(expected))

    def test_f004_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F004-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
