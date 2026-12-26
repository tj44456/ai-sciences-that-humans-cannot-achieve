"""F026 records an Owl3D settings checklist and before/after fixture checks."""
import unittest

from tycluster.wish_owl3d import (
    AFTER_FULL_SBS_HEIGHT,
    AFTER_FULL_SBS_WIDTH,
    BEFORE_HEIGHT,
    BEFORE_WIDTH,
    OWL3D_CONVERTER_SOURCE,
    OWL3D_SPECS_SOURCE,
    QUEST_EYE_HEIGHT,
    QUEST_EYE_WIDTH,
    QUEST_SOURCE,
    WISH_ID,
    Owl3DCheckError,
    check_before_after,
    checklist,
    refuse_apply,
    wish_done_from_output,
)

BEFORE = {
    "format": "Full SBS",
    "target": "Meta Quest 3S",
    "width": BEFORE_WIDTH,
    "height": BEFORE_HEIGHT,
}
AFTER = {
    "format": "Full SBS",
    "target": "Meta Quest 3S",
    "width": AFTER_FULL_SBS_WIDTH,
    "height": AFTER_FULL_SBS_HEIGHT,
}


class TestWishOwl3D(unittest.TestCase):
    def test_f026_checklist_matches_published_full_sbs_size(self):
        report = checklist()
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertTrue(report["comparison"]["matched"])
        self.assertEqual(report["comparison"]["after"]["width"], 3840)
        self.assertEqual(report["comparison"]["after"]["height"], 1080)
        self.assertEqual(report["quest_eye_width"], QUEST_EYE_WIDTH)
        self.assertEqual(report["quest_eye_height"], QUEST_EYE_HEIGHT)
        self.assertIn("Full SBS", report["formats"])
        self.assertIn("Meta Quest 3S", report["targets"])
        self.assertIn(OWL3D_CONVERTER_SOURCE, report["sources"])
        self.assertIn(OWL3D_SPECS_SOURCE, report["sources"])
        self.assertIn(QUEST_SOURCE, report["sources"])
        self.assertFalse(report["done"])
        self.assertFalse(report["screen_wishes_applied"])

    def test_f026_reports_mismatches_and_refuses_apply(self):
        report = checklist()
        bad_after = dict(AFTER)
        bad_after["width"] = BEFORE_WIDTH
        comparison = check_before_after(BEFORE, bad_after)
        self.assertFalse(comparison["matched"])
        self.assertEqual(comparison["mismatches"][0]["setting"], "width")
        self.assertFalse(report["changes_owl3d"])
        self.assertFalse(report["applies_to_device"])
        self.assertIn("wait for Ty", report["limits"])
        with self.assertRaises(Owl3DCheckError):
            refuse_apply()
        with self.assertRaises(Owl3DCheckError):
            check_before_after(BEFORE, {"format": "Full SBS", "target": "PC"})
        half = check_before_after(
            {
                "format": "Half SBS",
                "target": "PC",
                "width": 1920,
                "height": 1080,
            },
            {
                "format": "Half SBS",
                "target": "PC",
                "width": 1920,
                "height": 1080,
            },
        )
        self.assertTrue(half["matched"])
        self.assertFalse(report["done"])

    def test_f026_mock_output_does_not_mark_done(self):
        report = checklist()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F026-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
