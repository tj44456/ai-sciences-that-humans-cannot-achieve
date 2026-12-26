"""F272: keep working copies of wish files, with SHA-256 checksums and a manifest.

Backups are local copies. Restore stays blocked until Ty approves it. This
module does not treat mock output as finished work, and it does not change
tysbox.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

WISH_ID = "F272"
WISH_TEXT = (
    "Keep a record and working copies of the documents, software and files "
    "used in the wishes for future reference."
)
MANIFEST_NAME = "manifest.json"


class BackupError(ValueError):
    """The backup, verify, or restore request cannot be completed."""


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


def backup_wish_files(source, backup_dir) -> dict:
    """Copy source files into backup_dir and write a checksum manifest."""
    source_root = Path(source)
    dest_root = Path(backup_dir)
    if not source_root.is_dir():
        raise BackupError("backup source directory is missing")
    dest_root.mkdir(parents=True, exist_ok=True)
    copies = dest_root / "copies"
    copies.mkdir(parents=True, exist_ok=True)
    entries = []
    for relative in _relative_files(source_root):
        src = source_root / relative
        dst = copies / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        entries.append({
            "path": relative.as_posix(),
            "sha256": _sha256(dst),
            "bytes": dst.stat().st_size,
        })
    manifest = {
        "wish_id": WISH_ID,
        "source": str(source_root),
        "files": entries,
    }
    manifest_path = dest_root / MANIFEST_NAME
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "backed_up",
        "done": False,
        "mock_output_accepted": False,
        "restore_allowed": False,
        "manifest": str(manifest_path),
        "file_count": len(entries),
        "note": (
            "F272 keeps working copies with checksums and a manifest. "
            "Restore waits for Ty's approval. This backup is not a finished wish, "
            "and mock output does not make it done."
        ),
    }


def verify_backup(backup_dir) -> dict:
    """Check that every copied file still matches the manifest checksum."""
    dest_root = Path(backup_dir)
    manifest_path = dest_root / MANIFEST_NAME
    if not manifest_path.is_file():
        raise BackupError("backup manifest is missing")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BackupError(f"backup manifest does not parse: {exc}") from exc
    files = manifest.get("files")
    if not isinstance(files, list):
        raise BackupError("backup manifest has no file list")
    mismatches = []
    copies = dest_root / "copies"
    for entry in files:
        relative = entry.get("path")
        expected = entry.get("sha256")
        copy_path = copies / relative
        if not copy_path.is_file():
            mismatches.append({"path": relative, "reason": "missing"})
            continue
        actual = _sha256(copy_path)
        if actual != expected:
            mismatches.append({"path": relative, "reason": "checksum", "sha256": actual})
    return {
        "wish_id": WISH_ID,
        "label": "verified" if not mismatches else "mismatch",
        "done": False,
        "mock_output_accepted": False,
        "ok": not mismatches,
        "mismatches": mismatches,
        "file_count": len(files),
    }


def restore_wish_files(backup_dir, dest, ty_approved: bool = False) -> dict:
    """Restore copies only after Ty approves. The default is refuse."""
    if not ty_approved:
        raise BackupError("restore waits for Ty's approval")
    check = verify_backup(backup_dir)
    if not check["ok"]:
        raise BackupError("backup checksums do not match the manifest")
    dest_root = Path(dest)
    dest_root.mkdir(parents=True, exist_ok=True)
    copies = Path(backup_dir) / "copies"
    restored = []
    for entry in json.loads((Path(backup_dir) / MANIFEST_NAME).read_text(encoding="utf-8"))["files"]:
        relative = Path(entry["path"])
        target = dest_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(copies / relative, target)
        restored.append(relative.as_posix())
    return {
        "wish_id": WISH_ID,
        "label": "restored",
        "done": False,
        "mock_output_accepted": False,
        "restored": restored,
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F272 tool never does either."""
    return False
