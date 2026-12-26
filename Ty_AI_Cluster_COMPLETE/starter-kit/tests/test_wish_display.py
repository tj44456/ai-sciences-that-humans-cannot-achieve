"""F010 checks local display and graphics settings against a fixture."""
import unittest

from tycluster.wish_display import (
    D3D12_SOURCE,
    ITU_SOURCE,
    WISH_ID,
    DisplayCheckError,
    check_settings,
    refuse_apply,
    wish_done_from_output,
)

INTENDED = {
    "hdr_mode": "PQ",
    "directx": "12",
    "texture_filter": "anisotropic",
}


class TestWishDisplay(unittest.TestCase):
    def test_f010_matching_fixture_stays_unfinished(self):
        report = check_settings(INTENDED, dict(INTENDED))
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertTrue(report["matched"])
        self.assertEqual(report["mismatches"], [])
        self.assertFalse(report["done"])
        self.assertFalse(report["held"])
        self.assertFalse(report["changes_display"])
        self.assertFalse(report["hdr_looks_like_real_light"])
        self.assertIn(ITU_SOURCE, report["sources"])
        self.assertIn(D3D12_SOURCE, report["sources"])
        self.assertIn("PQ or HLG", report["guide"])

    def test_f010_reports_mismatches_and_refuses_apply(self):
        actual = {
            "hdr_mode": "SDR",
            "directx": "9",
            "texture_filter": "linear",
        }
        report = check_settings(INTENDED, actual)
        self.assertFalse(report["matched"])
        settings = {item["setting"] for item in report["mismatches"]}
        self.assertEqual(settings, {"hdr_mode", "directx", "texture_filter"})
        self.assertFalse(report["changes_display"])
        self.assertFalse(report["changes_others_content"])
        self.assertIn("does not claim that HDR looks like real light", report["limits"])
        with self.assertRaises(DisplayCheckError):
            refuse_apply()
        with self.assertRaises(DisplayCheckError):
            check_settings(INTENDED, {"hdr_mode": "PQ", "directx": "12"})

    def test_f010_mock_output_does_not_mark_done(self):
        report = check_settings(INTENDED, dict(INTENDED))
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F010-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
