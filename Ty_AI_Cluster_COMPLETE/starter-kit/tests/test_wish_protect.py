"""F055 runs read-only defensive checks on wish work files."""
import stat
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_protect import (
    ProtectError,
    WISH_ID,
    inspect_work_folder,
    record_work_inventory,
    repair_work_folder,
    wish_done_from_output,
)


class TestWishProtect(unittest.TestCase):
    def test_f055_inventories_and_reports_a_clear_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            store = Path(tmp) / "store"
            work.mkdir()
            (work / "notes.txt").write_text("wish notes\n", encoding="utf-8")
            report = record_work_inventory(work, store)
            self.assertEqual(report["wish_id"], WISH_ID)
            self.assertEqual(report["label"], "inventoried")
            self.assertFalse(report["done"])
            self.assertFalse(report["changed_work_files"])
            self.assertEqual((work / "notes.txt").read_text(encoding="utf-8"), "wish notes\n")
            checked = inspect_work_folder(work, store)
            self.assertTrue(checked["ok"])
            self.assertEqual(checked["label"], "clear")
            self.assertFalse(checked["changed_work_files"])
            self.assertFalse(checked["repair_allowed"])

    def test_f055_detects_missing_changed_and_world_writable_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            store = Path(tmp) / "store"
            work.mkdir()
            notes = work / "notes.txt"
            keep = work / "keep.txt"
            notes.write_text("original\n", encoding="utf-8")
            keep.write_text("keep\n", encoding="utf-8")
            record_work_inventory(work, store)
            notes.write_text("changed\n", encoding="utf-8")
            keep.unlink()
            extra = work / "extra.txt"
            extra.write_text("added\n", encoding="utf-8")
            extra.chmod(extra.stat().st_mode | stat.S_IWOTH)
            checked = inspect_work_folder(work, store)
            self.assertFalse(checked["ok"])
            reasons = {(item["path"], item["reason"]) for item in checked["findings"]}
            self.assertIn(("notes.txt", "changed"), reasons)
            self.assertIn(("keep.txt", "missing"), reasons)
            self.assertIn(("extra.txt", "added"), reasons)
            self.assertIn(("extra.txt", "world_writable"), reasons)
            self.assertEqual(notes.read_text(encoding="utf-8"), "changed\n")
            self.assertFalse(keep.exists())
            self.assertTrue(extra.exists())

    def test_f055_repair_waits_for_ty_and_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            store = Path(tmp) / "store"
            work.mkdir()
            (work / "notes.txt").write_text("keep me\n", encoding="utf-8")
            report = record_work_inventory(work, store)
            with self.assertRaises(ProtectError):
                repair_work_folder(work, store)
            with self.assertRaises(ProtectError):
                repair_work_folder(work, store, ty_approved=True)
            self.assertEqual((work / "notes.txt").read_text(encoding="utf-8"), "keep me\n")
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F055-1"))
            self.assertFalse(wish_done_from_output(report["note"]))
            self.assertFalse(report["done"])
            self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
