"""F230 keeps a watched file with checksum, backup, and a presence check."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_presence import (
    PresenceError,
    WISH_ID,
    check_presence,
    record_watched_file,
    restore_watched_file,
    wish_done_from_output,
)


class TestWishPresence(unittest.TestCase):
    def test_f230_records_checksum_backup_and_reports_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            watched = Path(tmp) / "fixture.iso"
            store = Path(tmp) / "store"
            watched.write_bytes(b"fixture-iso-bytes\n")
            report = record_watched_file(watched, store)
            self.assertEqual(report["wish_id"], WISH_ID)
            self.assertEqual(report["label"], "recorded")
            self.assertFalse(report["done"])
            self.assertFalse(report["mock_output_accepted"])
            self.assertFalse(report["restore_allowed"])
            self.assertTrue((store / "manifest.json").is_file())
            self.assertEqual((store / "backup.bin").read_bytes(), b"fixture-iso-bytes\n")
            checked = check_presence(store)
            self.assertTrue(checked["ok"])
            self.assertEqual(checked["label"], "present")
            self.assertEqual(checked["sha256"], report["sha256"])

    def test_f230_detects_a_missing_or_changed_watched_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            watched = Path(tmp) / "fixture.iso"
            store = Path(tmp) / "store"
            watched.write_bytes(b"original\n")
            record_watched_file(watched, store)
            watched.write_bytes(b"changed\n")
            changed = check_presence(store)
            self.assertFalse(changed["ok"])
            self.assertEqual(changed["label"], "changed")
            watched.unlink()
            missing = check_presence(store)
            self.assertFalse(missing["ok"])
            self.assertEqual(missing["label"], "missing")
            self.assertTrue(missing["backup_ok"])

    def test_f230_restore_waits_for_ty_and_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            watched = Path(tmp) / "fixture.iso"
            store = Path(tmp) / "store"
            watched.write_bytes(b"keep me\n")
            report = record_watched_file(watched, store)
            watched.unlink()
            with self.assertRaises(PresenceError):
                restore_watched_file(store)
            self.assertFalse(watched.exists())
            result = restore_watched_file(store, ty_approved=True)
            self.assertEqual(result["label"], "restored")
            self.assertEqual(watched.read_bytes(), b"keep me\n")
            self.assertFalse(result["done"])
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F230-1"))
            self.assertFalse(wish_done_from_output(report["note"]))
            self.assertIn("mock output does not make it done", report["note"])
            checked = check_presence(store)
            self.assertTrue(checked["ok"])


if __name__ == "__main__":
    unittest.main()
