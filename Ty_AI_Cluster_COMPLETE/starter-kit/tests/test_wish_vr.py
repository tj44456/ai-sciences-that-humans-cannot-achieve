"""F019 builds a local stereoscopic side-by-side preview."""
import unittest

from tycluster.wish_vr import (
    OPENXR_SOURCE,
    PPM_SOURCE,
    WISH_ID,
    VrPreviewError,
    refuse_apply,
    side_by_side,
    wish_done_from_output,
)

LEFT = """P3
2 1
255
255 0 0  0 255 0
"""
RIGHT = """P3
2 1
255
0 0 255  255 255 0
"""


class TestWishVr(unittest.TestCase):
    def test_f019_side_by_side_doubles_width_and_keeps_views(self):
        preview = side_by_side(LEFT, RIGHT)
        self.assertEqual(preview["wish_id"], WISH_ID)
        self.assertEqual(preview["width"], 4)
        self.assertEqual(preview["height"], 1)
        self.assertEqual(preview["left_width"], 2)
        self.assertEqual(preview["right_width"], 2)
        self.assertIn("255 0 0 0 255 0 0 0 255 255 255 0", preview["ppm"])
        self.assertIn(PPM_SOURCE, preview["sources"])
        self.assertIn(OPENXR_SOURCE, preview["sources"])
        self.assertFalse(preview["done"])
        self.assertFalse(preview["looks_like_vr"])

    def test_f019_works_without_headset_and_refuses_real_apply(self):
        preview = side_by_side(LEFT, RIGHT)
        self.assertFalse(preview["headset_required"])
        self.assertFalse(preview["changes_display"])
        self.assertIn("without a headset", preview["limits"])
        self.assertIn("waits for Ty", preview["limits"])
        with self.assertRaises(VrPreviewError):
            refuse_apply()
        with self.assertRaises(VrPreviewError):
            side_by_side(LEFT, "P3\n1 1\n255\n0 0 0\n")
        self.assertFalse(preview["done"])

    def test_f019_mock_output_does_not_mark_done(self):
        preview = side_by_side(LEFT, RIGHT)
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F019-1"))
        self.assertFalse(wish_done_from_output(preview["note"]))
        self.assertFalse(preview["done"])
        self.assertIn("mock output does not make it done", preview["note"])


if __name__ == "__main__":
    unittest.main()
