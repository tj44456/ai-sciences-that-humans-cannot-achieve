"""F025 measures fixture sizes so scale and proportions can be checked."""
import unittest

from tycluster.wish_scale import (
    FEMALE_HEIGHT_CM,
    HEIGHT_SOURCE,
    MALE_HEIGHT_CM,
    PPM_SOURCE,
    WATER_HH_CARTESIAN_ANGSTROM,
    WATER_OH_CARTESIAN_ANGSTROM,
    WATER_OH_RE_ANGSTROM,
    WATER_SOURCE,
    WISH_ID,
    ScaleCheckError,
    pixel_distance,
    proportion_ok,
    refuse_screen_capture,
    scale_check,
    scaled_length,
    wish_done_from_output,
)

WATER_PPM = (
    "P3\n11 1\n255\n"
    + " ".join(["255 255 255"] * 11)
    + "\n"
)


class TestWishScale(unittest.TestCase):
    def test_f025_measures_fixture_scale_against_published_values(self):
        report = scale_check()
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertEqual(report["water_pixels"], 10.0)
        self.assertAlmostEqual(report["water_length_angstrom"], WATER_OH_RE_ANGSTROM)
        self.assertEqual(report["people_pixels"], 10.0)
        self.assertAlmostEqual(report["people_length_cm"], MALE_HEIGHT_CM)
        self.assertTrue(report["water_proportion_ok"])
        self.assertTrue(report["height_proportion_ok"])
        self.assertTrue(
            proportion_ok(
                WATER_HH_CARTESIAN_ANGSTROM,
                WATER_OH_CARTESIAN_ANGSTROM,
                WATER_HH_CARTESIAN_ANGSTROM / WATER_OH_CARTESIAN_ANGSTROM,
            )
        )
        self.assertTrue(
            proportion_ok(
                MALE_HEIGHT_CM,
                FEMALE_HEIGHT_CM,
                MALE_HEIGHT_CM / FEMALE_HEIGHT_CM,
            )
        )
        self.assertIn(PPM_SOURCE, report["sources"])
        self.assertIn(WATER_SOURCE, report["sources"])
        self.assertIn(HEIGHT_SOURCE, report["sources"])
        self.assertFalse(report["done"])
        self.assertFalse(report["scale_looks_right"])

    def test_f025_refuses_screen_capture_and_bad_fixtures(self):
        report = scale_check()
        self.assertFalse(report["captures_screen"])
        self.assertFalse(report["changes_display"])
        self.assertIn("waits for Ty", report["limits"])
        with self.assertRaises(ScaleCheckError):
            refuse_screen_capture()
        with self.assertRaises(ScaleCheckError):
            pixel_distance(WATER_PPM, (0, 0), (20, 0))
        with self.assertRaises(ScaleCheckError):
            scaled_length(10, 0)
        with self.assertRaises(ScaleCheckError):
            proportion_ok(1, 0, 1)
        self.assertEqual(pixel_distance(WATER_PPM, (0, 0), (3, 0)), 3.0)
        self.assertFalse(report["done"])

    def test_f025_mock_output_does_not_mark_done(self):
        report = scale_check()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F025-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
