"""F230: keep a watched file in its place with checksum, backup, and presence check.

The catalog wish names the MultiPortForwarder ISO on Ty's PC. This module
works on a caller-supplied path only. Tests use a small fixture. It does
not read or write tysbox. Restore stays blocked until Ty approves it.
Mock output is not treated as finished work.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

WISH_ID = "F230"
WISH_TEXT = (
    "Keep the ~1.8 GB MultiPortForwarder ISO in its place even if it is "
    "moved or deleted."
)
MANIFEST_NAME = "manifest.json"
BACKUP_NAME = "backup.bin"


class PresenceError(ValueError):
    """The presence, backup, or restore request cannot be completed."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_manifest(store_dir: Path) -> dict:
    manifest_path = store_dir / MANIFEST_NAME
    if not manifest_path.is_file():
        raise PresenceError("presence manifest is missing")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PresenceError(f"presence manifest does not parse: {exc}") from exc
    if not isinstance(manifest, dict):
        raise PresenceError("presence manifest must be an object")
    return manifest


def record_watched_file(path, store_dir) -> dict:
    """Checksum the file, keep a backup copy, and write a presence manifest."""
    watched = Path(path)
    store = Path(store_dir)
    if not watched.is_file():
        raise PresenceError("watched file is missing")
    store.mkdir(parents=True, exist_ok=True)
    backup = store / BACKUP_NAME
    shutil.copy2(watched, backup)
    digest = _sha256(watched)
    if _sha256(backup) != digest:
        raise PresenceError("backup copy does not match the watched file")
    manifest = {
        "wish_id": WISH_ID,
        "expected_path": str(watched),
        "sha256": digest,
        "bytes": watched.stat().st_size,
        "backup": BACKUP_NAME,
    }
    manifest_path = store / MANIFEST_NAME
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "recorded",
        "done": False,
        "mock_output_accepted": False,
        "restore_allowed": False,
        "expected_path": str(watched),
        "sha256": digest,
        "bytes": manifest["bytes"],
        "manifest": str(manifest_path),
        "note": (
            "F230 records a checksum, keeps a backup copy, and checks that the "
            "watched file is still in its place. Restore waits for Ty's approval. "
            "This record is not a finished wish, and mock output does not make it done."
        ),
    }


def check_presence(store_dir) -> dict:
    """Read-only check that the watched file is still present and unchanged."""
    store = Path(store_dir)
    manifest = _load_manifest(store)
    expected = Path(manifest.get("expected_path", ""))
    expected_hash = manifest.get("sha256")
    backup = store / manifest.get("backup", BACKUP_NAME)
    backup_ok = backup.is_file() and _sha256(backup) == expected_hash
    if not expected.is_file():
        status = "missing"
        actual = None
    else:
        actual = _sha256(expected)
        status = "present" if actual == expected_hash else "changed"
    return {
        "wish_id": WISH_ID,
        "label": status,
        "done": False,
        "mock_output_accepted": False,
        "restore_allowed": False,
        "ok": status == "present" and backup_ok,
        "expected_path": str(expected),
        "sha256": actual,
        "expected_sha256": expected_hash,
        "backup_ok": backup_ok,
    }


def restore_watched_file(store_dir, ty_approved: bool = False) -> dict:
    """Restore the watched file only after Ty approves. The default is refuse."""
    if not ty_approved:
        raise PresenceError("restore waits for Ty's approval")
    store = Path(store_dir)
    manifest = _load_manifest(store)
    expected = Path(manifest.get("expected_path", ""))
    expected_hash = manifest.get("sha256")
    backup = store / manifest.get("backup", BACKUP_NAME)
    if not backup.is_file() or _sha256(backup) != expected_hash:
        raise PresenceError("backup copy does not match the recorded checksum")
    expected.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup, expected)
    if _sha256(expected) != expected_hash:
        raise PresenceError("restored file does not match the recorded checksum")
    return {
        "wish_id": WISH_ID,
        "label": "restored",
        "done": False,
        "mock_output_accepted": False,
        "expected_path": str(expected),
        "sha256": expected_hash,
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F230 tool never does either."""
    return False
