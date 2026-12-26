"""F009 keeps a local two-week reminder for three YouTube pages."""
import tempfile
import unittest
from pathlib import Path

from tycluster.wish_youtube_reminder import (
    INTERVAL_DAYS,
    WISH_ID,
    YoutubeReminderError,
    build_reminder,
    refuse_autoplay,
    refuse_fake_views,
    reminder_due,
    save_schedule,
    wish_done_from_output,
)

PAGES = [
    "https://www.youtube.com/watch?v=fixture-one",
    "https://www.youtube.com/watch?v=fixture-two",
    "https://youtu.be/fixture-three",
]


class TestWishYoutubeReminder(unittest.TestCase):
    def test_f009_reminds_every_two_weeks_and_lists_three_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            saved = save_schedule(store, PAGES, "2026-12-01")
            self.assertEqual(saved["wish_id"], WISH_ID)
            self.assertEqual(saved["interval_days"], INTERVAL_DAYS)
            self.assertFalse(saved["done"])
            self.assertFalse(reminder_due(store, "2026-12-14"))
            waiting = build_reminder(store, "2026-12-14")
            self.assertEqual(waiting["label"], "waiting")
            self.assertFalse(waiting["due"])
            due = build_reminder(store, "2026-12-15")
            self.assertEqual(due["label"], "reminder")
            self.assertTrue(due["due"])
            self.assertEqual(due["pages"], PAGES)
            self.assertFalse(due["opens_browser"])
            self.assertFalse(due["plays_video"])
            self.assertFalse(due["done"])
            self.assertFalse(reminder_due(store, "2026-12-28"))
            self.assertTrue(reminder_due(store, "2026-12-29"))

    def test_f009_refuses_autoplay_fake_views_and_bad_pages(self):
        with self.assertRaises(YoutubeReminderError):
            refuse_autoplay()
        with self.assertRaises(YoutubeReminderError):
            refuse_fake_views()
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            with self.assertRaises(YoutubeReminderError):
                save_schedule(store, PAGES[:2], "2026-12-01")
            with self.assertRaises(YoutubeReminderError):
                save_schedule(
                    store,
                    PAGES[:2] + ["https://example.com/not-youtube"],
                    "2026-12-01",
                )
            save_schedule(store, PAGES, "2026-12-01")
            reminder = build_reminder(store, "2026-12-15")
            self.assertFalse(reminder["fakes_views"])
            self.assertFalse(reminder["automates_playback"])
            self.assertIn("does not fake views or automate playback", reminder["note"])

    def test_f009_mock_output_does_not_mark_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            save_schedule(store, PAGES, "2026-12-01")
            reminder = build_reminder(store, "2026-12-15")
            self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F009-1"))
            self.assertFalse(wish_done_from_output(reminder["note"]))
            self.assertFalse(reminder["done"])
            self.assertIn("mock output does not make it done", reminder["note"].lower())


if __name__ == "__main__":
    unittest.main()
