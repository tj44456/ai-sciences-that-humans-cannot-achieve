"""F083 keeps checksums, read-only copies, and change detection for kit files."""
import stat
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_immutable import (
    WISH_ID,
    detect_kit_changes,
    snapshot_kit_files,
    wish_done_from_output,
)


class TestWishImmutable(unittest.TestCase):
    def test_f083_snapshots_checksums_and_read_only_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "kit"
            store = Path(tmp) / "store"
            source.mkdir()
            (source / "notes.txt").write_text("kit notes\n", encoding="utf-8")
            nested = source / "docs"
            nested.mkdir()
            (nested / "plan.txt").write_text("keep this order\n", encoding="utf-8")
            report = snapshot_kit_files(source, store)
            self.assertEqual(report["wish_id"], WISH_ID)
            self.assertEqual(report["label"], "snapshotted")
            self.assertEqual(report["file_count"], 2)
            self.assertFalse(report["done"])
            self.assertFalse(report["mock_output_accepted"])
            copy = store / "copies" / "notes.txt"
            self.assertEqual(copy.read_text(encoding="utf-8"), "kit notes\n")
            self.assertFalse(copy.stat().st_mode & stat.S_IWUSR)
            checked = detect_kit_changes(source, store)
            self.assertTrue(checked["ok"])
            self.assertEqual(checked["label"], "unchanged")
            self.assertEqual(checked["changes"], [])

    def test_f083_detects_changed_added_and_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "kit"
            store = Path(tmp) / "store"
            source.mkdir()
            (source / "notes.txt").write_text("original\n", encoding="utf-8")
            (source / "keep.txt").write_text("keep\n", encoding="utf-8")
            snapshot_kit_files(source, store)
            (source / "notes.txt").write_text("changed\n", encoding="utf-8")
            (source / "keep.txt").unlink()
            (source / "new.txt").write_text("added\n", encoding="utf-8")
            checked = detect_kit_changes(source, store)
            self.assertFalse(checked["ok"])
            self.assertEqual(checked["label"], "changed")
            reasons = {(item["path"], item["reason"]) for item in checked["changes"]}
            self.assertEqual(
                reasons,
                {("notes.txt", "changed"), ("keep.txt", "missing"), ("new.txt", "added")},
            )
            self.assertTrue(checked["copy_ok"])

    def test_mock_output_does_not_mark_f083_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "kit"
            store = Path(tmp) / "store"
            source.mkdir()
            (source / "notes.txt").write_text("still a plan\n", encoding="utf-8")
            report = snapshot_kit_files(source, store)
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F083-1"))
            self.assertFalse(wish_done_from_output(report["note"]))
            self.assertFalse(report["done"])
            self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
