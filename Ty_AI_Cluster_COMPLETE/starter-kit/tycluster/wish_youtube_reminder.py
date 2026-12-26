"""F009: a local two-week reminder for three YouTube pages.

This tool stores three page URLs and reminds Ty when fourteen days have
passed. It lists the pages so Ty can open them. It does not fetch YouTube,
does not play videos, does not fake views, and does not automate playback.
Opening a browser or changing tysbox waits for Ty. Mock output does not
mark the wish done.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

WISH_ID = "F009"
WISH_TEXT = (
    "Every two weeks, open three YouTube pages Ty posts and play the videos "
    "in full."
)
INTERVAL_DAYS = 14
PAGE_COUNT = 3
STATE_NAME = "youtube_reminder.json"
ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "www.youtu.be",
}


class YoutubeReminderError(ValueError):
    """The reminder schedule cannot be saved or read."""


def _state_path(store_dir) -> Path:
    return Path(store_dir) / STATE_NAME


def _parse_day(value) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value).strip()
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise YoutubeReminderError("date must be YYYY-MM-DD") from exc


def _check_page(url: str) -> str:
    text = str(url).strip()
    parsed = urlparse(text)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or host not in ALLOWED_HOSTS:
        raise YoutubeReminderError("each page must be an https YouTube URL")
    if not parsed.path or parsed.path == "/":
        raise YoutubeReminderError("each page must name a YouTube path")
    return text


def _pages(pages) -> list[str]:
    if not isinstance(pages, (list, tuple)) or len(pages) != PAGE_COUNT:
        raise YoutubeReminderError("F009 needs exactly three YouTube pages")
    checked = [_check_page(page) for page in pages]
    if len(set(checked)) != PAGE_COUNT:
        raise YoutubeReminderError("the three YouTube pages must be distinct")
    return checked


def save_schedule(store_dir, pages, start_day) -> dict:
    """Save three YouTube pages and the reminder start day."""
    store = Path(store_dir)
    store.mkdir(parents=True, exist_ok=True)
    state = {
        "wish_id": WISH_ID,
        "pages": _pages(pages),
        "start_day": _parse_day(start_day).isoformat(),
        "interval_days": INTERVAL_DAYS,
        "last_reminded": None,
        "done": False,
    }
    path = _state_path(store)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return dict(state)


def _read_state(store_dir) -> dict:
    path = _state_path(store_dir)
    if not path.is_file():
        raise YoutubeReminderError("reminder schedule is missing")
    return json.loads(path.read_text(encoding="utf-8"))


def reminder_due(store_dir, today) -> bool:
    """Return True when fourteen days have passed since the last reminder."""
    state = _read_state(store_dir)
    day = _parse_day(today)
    anchor = state.get("last_reminded") or state["start_day"]
    return day >= _parse_day(anchor) + timedelta(days=INTERVAL_DAYS)


def build_reminder(store_dir, today) -> dict:
    """Return a local reminder. This does not open or play YouTube."""
    state = _read_state(store_dir)
    day = _parse_day(today)
    due = reminder_due(store_dir, day)
    if due:
        state["last_reminded"] = day.isoformat()
        _state_path(store_dir).write_text(
            json.dumps(state, indent=2) + "\n", encoding="utf-8"
        )
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "reminder" if due else "waiting",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "due": due,
        "today": day.isoformat(),
        "interval_days": INTERVAL_DAYS,
        "pages": list(state["pages"]),
        "opens_browser": False,
        "plays_video": False,
        "fakes_views": False,
        "automates_playback": False,
        "note": (
            "F009 reminds Ty every two weeks and lists the three YouTube "
            "pages so he can open them and play the videos in full. This "
            "tool does not fake views or automate playback. Mock output "
            "does not make it done."
        ),
    }


def refuse_autoplay() -> dict:
    """Refuse automated playback."""
    raise YoutubeReminderError(
        "automated playback is refused; Ty plays the videos"
    )


def refuse_fake_views() -> dict:
    """Refuse fake views."""
    raise YoutubeReminderError("fake views are refused")


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F009 tool never does either."""
    return False
