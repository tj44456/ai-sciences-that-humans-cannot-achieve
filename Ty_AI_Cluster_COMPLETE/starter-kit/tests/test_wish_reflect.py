"""F029 builds a local reflection demo from a fixture environment map."""
import math
import unittest

from tycluster.wish_reflect import (
    BEHIND_COLOR,
    EQUIRECT_SOURCE,
    FIXTURE_MAP,
    GREENE_SOURCE,
    NIST_MAP_SOURCE,
    PPM_SOURCE,
    PRIVATE_COLOR,
    PUBLISHED_INCIDENCE_DEG,
    REFLECTION_SOURCE,
    WISH_ID,
    ReflectionDemoError,
    angle_from_normal_deg,
    demo,
    reflect,
    refuse_apply,
    sample_map,
    wish_done_from_output,
)


class TestWishReflect(unittest.TestCase):
    def test_f029_demo_matches_law_of_reflection_and_behind_sample(self):
        report = demo()
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertAlmostEqual(report["incidence_deg"], PUBLISHED_INCIDENCE_DEG)
        self.assertAlmostEqual(report["reflection_deg"], PUBLISHED_INCIDENCE_DEG)
        self.assertAlmostEqual(report["incidence_deg"], report["reflection_deg"])
        self.assertEqual(report["behind_color"], BEHIND_COLOR)
        self.assertTrue(report["aligned_with_surroundings"])
        self.assertIn(PPM_SOURCE, report["sources"])
        self.assertIn(REFLECTION_SOURCE, report["sources"])
        self.assertIn(EQUIRECT_SOURCE, report["sources"])
        self.assertIn(NIST_MAP_SOURCE, report["sources"])
        self.assertIn(GREENE_SOURCE, report["sources"])
        self.assertFalse(report["done"])
        self.assertFalse(report["shows_behind_real_objects"])

    def test_f029_privacy_skips_alignment_and_refuses_real_apply(self):
        report = demo(privacy=True)
        self.assertTrue(report["privacy"])
        self.assertFalse(report["aligned_with_surroundings"])
        self.assertEqual(report["behind_color"], PRIVATE_COLOR)
        self.assertEqual(
            sample_map(FIXTURE_MAP, (0.0, 0.0, -1.0), privacy=True),
            PRIVATE_COLOR,
        )
        self.assertFalse(report["changes_display"])
        self.assertFalse(report["captures_surroundings"])
        self.assertIn("waits for Ty", report["limits"])
        with self.assertRaises(ReflectionDemoError):
            refuse_apply()
        with self.assertRaises(ReflectionDemoError):
            sample_map("P3\n2 2\n255\n0 0 0\n", (0.0, 0.0, -1.0))
        with self.assertRaises(ReflectionDemoError):
            reflect((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        bounced = reflect((0.0, -1.0, 0.0), (0.0, 1.0, 0.0))
        self.assertAlmostEqual(bounced[1], 1.0)
        self.assertAlmostEqual(
            angle_from_normal_deg((0.0, -1.0, 0.0), (0.0, 1.0, 0.0)),
            0.0,
        )
        self.assertFalse(report["done"])

    def test_f029_mock_output_does_not_mark_done(self):
        report = demo()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F029-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])
        self.assertTrue(math.isfinite(report["reflection_deg"]))


if __name__ == "__main__":
    unittest.main()
