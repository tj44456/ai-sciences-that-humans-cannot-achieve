"""F083: keep checksums, read-only copies, and change detection for kit files.

The snapshot records SHA-256 checksums and stores read-only copies. A later
check reports files that changed, appeared, or disappeared. This module does
not rewrite the source files, does not treat mock output as finished work,
and does not change tysbox.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
from pathlib import Path

WISH_ID = "F083"
WISH_TEXT = (
    "Make the software and AI work 'immutable': fixed, ordered and not "
    "changed unexpectedly."
)
MANIFEST_NAME = "manifest.json"
COPIES_DIR = "copies"


class ImmutableError(ValueError):
    """The snapshot or change-detection request cannot be completed."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _relative_files(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files.append(path.relative_to(root))
    return files


def _make_read_only(path: Path) -> None:
    mode = path.stat().st_mode
    path.chmod(mode & ~stat.S_IWUSR & ~stat.S_IWGRP & ~stat.S_IWOTH)


def _load_manifest(store_dir: Path) -> dict:
    manifest_path = store_dir / MANIFEST_NAME
    if not manifest_path.is_file():
        raise ImmutableError("immutable manifest is missing")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImmutableError(f"immutable manifest does not parse: {exc}") from exc
    files = manifest.get("files")
    if not isinstance(files, list):
        raise ImmutableError("immutable manifest has no file list")
    return manifest


def snapshot_kit_files(source, store_dir) -> dict:
    """Copy source files, record checksums, and mark the copies read-only."""
    source_root = Path(source)
    store = Path(store_dir)
    if not source_root.is_dir():
        raise ImmutableError("snapshot source directory is missing")
    store.mkdir(parents=True, exist_ok=True)
    copies = store / COPIES_DIR
    copies.mkdir(parents=True, exist_ok=True)
    entries = []
    for relative in _relative_files(source_root):
        src = source_root / relative
        dst = copies / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            os.chmod(dst, stat.S_IWUSR | stat.S_IRUSR)
        shutil.copy2(src, dst)
        digest = _sha256(src)
        if _sha256(dst) != digest:
            raise ImmutableError("read-only copy does not match the source file")
        _make_read_only(dst)
        entries.append({
            "path": relative.as_posix(),
            "sha256": digest,
            "bytes": src.stat().st_size,
        })
    manifest = {
        "wish_id": WISH_ID,
        "source": str(source_root),
        "files": entries,
    }
    manifest_path = store / MANIFEST_NAME
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "snapshotted",
        "done": False,
        "mock_output_accepted": False,
        "manifest": str(manifest_path),
        "file_count": len(entries),
        "note": (
            "F083 records checksums, keeps read-only copies, and detects later "
            "changes. This snapshot is not a finished wish, and mock output does "
            "not make it done."
        ),
    }


def detect_kit_changes(source, store_dir) -> dict:
    """Compare the current source files with the recorded checksums."""
    source_root = Path(source)
    store = Path(store_dir)
    if not source_root.is_dir():
        raise ImmutableError("change-detection source directory is missing")
    manifest = _load_manifest(store)
    recorded = {entry["path"]: entry["sha256"] for entry in manifest["files"]}
    current = {
        relative.as_posix(): _sha256(source_root / relative)
        for relative in _relative_files(source_root)
    }
    changes = []
    for path, expected in recorded.items():
        if path not in current:
            changes.append({"path": path, "reason": "missing"})
        elif current[path] != expected:
            changes.append({"path": path, "reason": "changed", "sha256": current[path]})
    for path in current:
        if path not in recorded:
            changes.append({"path": path, "reason": "added"})
    copies = store / COPIES_DIR
    copy_ok = True
    for path, expected in recorded.items():
        copy_path = copies / path
        if not copy_path.is_file() or _sha256(copy_path) != expected:
            copy_ok = False
            break
    return {
        "wish_id": WISH_ID,
        "label": "unchanged" if not changes else "changed",
        "done": False,
        "mock_output_accepted": False,
        "ok": not changes and copy_ok,
        "changes": changes,
        "copy_ok": copy_ok,
        "file_count": len(recorded),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F083 tool never does either."""
    return False
