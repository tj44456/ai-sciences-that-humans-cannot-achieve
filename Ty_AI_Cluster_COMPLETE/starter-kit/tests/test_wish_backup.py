"""F272 keeps working copies with checksums and a manifest. Restore waits for Ty."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_backup import (
    BackupError,
    WISH_ID,
    backup_wish_files,
    restore_wish_files,
    verify_backup,
    wish_done_from_output,
)


class TestWishBackup(unittest.TestCase):
    def test_f272_backs_up_files_with_checksums_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            backup = Path(tmp) / "backup"
            source.mkdir()
            (source / "notes.txt").write_text("wish notes\n", encoding="utf-8")
            nested = source / "docs"
            nested.mkdir()
            (nested / "plan.txt").write_text("keep this copy\n", encoding="utf-8")
            report = backup_wish_files(source, backup)
            self.assertEqual(report["wish_id"], WISH_ID)
            self.assertEqual(report["label"], "backed_up")
            self.assertEqual(report["file_count"], 2)
            self.assertFalse(report["done"])
            self.assertFalse(report["mock_output_accepted"])
            self.assertFalse(report["restore_allowed"])
            self.assertTrue((backup / "manifest.json").is_file())
            self.assertEqual((backup / "copies" / "notes.txt").read_text(encoding="utf-8"), "wish notes\n")
            checked = verify_backup(backup)
            self.assertTrue(checked["ok"])
            self.assertEqual(checked["label"], "verified")

    def test_f272_detects_a_changed_backup_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            backup = Path(tmp) / "backup"
            source.mkdir()
            (source / "notes.txt").write_text("original\n", encoding="utf-8")
            backup_wish_files(source, backup)
            (backup / "copies" / "notes.txt").write_text("changed\n", encoding="utf-8")
            checked = verify_backup(backup)
            self.assertFalse(checked["ok"])
            self.assertEqual(checked["mismatches"][0]["path"], "notes.txt")
            self.assertEqual(checked["mismatches"][0]["reason"], "checksum")

    def test_f272_restore_waits_for_ty_and_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            backup = Path(tmp) / "backup"
            restored = Path(tmp) / "restored"
            source.mkdir()
            (source / "notes.txt").write_text("keep me\n", encoding="utf-8")
            report = backup_wish_files(source, backup)
            with self.assertRaises(BackupError):
                restore_wish_files(backup, restored)
            self.assertFalse(restored.exists())
            result = restore_wish_files(backup, restored, ty_approved=True)
            self.assertEqual(result["label"], "restored")
            self.assertEqual((restored / "notes.txt").read_text(encoding="utf-8"), "keep me\n")
            self.assertFalse(result["done"])
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F272-1"))
            self.assertFalse(wish_done_from_output(report["note"]))
            self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
