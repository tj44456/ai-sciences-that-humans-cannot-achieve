"""F055: read-only defensive checks for wish work files.

The check lists files, records checksums, and reports missing, changed, or
world-writable files. It changes nothing. Any repair waits for Ty. This
module does not scan tysbox, does not treat mock output as finished work,
and does not change Ty's PC.
"""
from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path

WISH_ID = "F055"
WISH_TEXT = (
    "Protect the wishes and the AI work from dangers, such as someone "
    "hijacking, damaging or deleting the AI's work."
)
INVENTORY_NAME = "inventory.json"


class ProtectError(ValueError):
    """The defensive check or repair request cannot be completed."""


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


def _world_writable(path: Path) -> bool:
    return bool(path.stat().st_mode & stat.S_IWOTH)


def record_work_inventory(work_dir, store_dir) -> dict:
    """Read the work folder and save a checksum inventory. Changes no work files."""
    root = Path(work_dir)
    store = Path(store_dir)
    if not root.is_dir():
        raise ProtectError("work directory is missing")
    entries = []
    for relative in _relative_files(root):
        path = root / relative
        entries.append({
            "path": relative.as_posix(),
            "sha256": _sha256(path),
            "bytes": path.stat().st_size,
        })
    store.mkdir(parents=True, exist_ok=True)
    inventory_path = store / INVENTORY_NAME
    inventory_path.write_text(
        json.dumps({"wish_id": WISH_ID, "files": entries}, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "inventoried",
        "done": False,
        "mock_output_accepted": False,
        "changed_work_files": False,
        "file_count": len(entries),
        "inventory": str(inventory_path),
        "note": (
            "F055 records a read-only inventory of wish work files. This check "
            "is not a finished wish, and mock output does not make it done."
        ),
    }


def inspect_work_folder(work_dir, store_dir) -> dict:
    """Read-only check for missing, changed, added, or world-writable files."""
    root = Path(work_dir)
    store = Path(store_dir)
    inventory_path = store / INVENTORY_NAME
    if not root.is_dir():
        raise ProtectError("work directory is missing")
    if not inventory_path.is_file():
        raise ProtectError("work inventory is missing")
    try:
        inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProtectError(f"work inventory does not parse: {exc}") from exc
    recorded = {entry["path"]: entry["sha256"] for entry in inventory.get("files", [])}
    current_files = _relative_files(root)
    current = {relative.as_posix(): root / relative for relative in current_files}
    findings = []
    for path, expected in recorded.items():
        file_path = current.get(path)
        if file_path is None:
            findings.append({"path": path, "reason": "missing"})
            continue
        actual = _sha256(file_path)
        if actual != expected:
            findings.append({"path": path, "reason": "changed"})
        if _world_writable(file_path):
            findings.append({"path": path, "reason": "world_writable"})
    for path, file_path in current.items():
        if path not in recorded:
            findings.append({"path": path, "reason": "added"})
            if _world_writable(file_path):
                findings.append({"path": path, "reason": "world_writable"})
    return {
        "wish_id": WISH_ID,
        "label": "clear" if not findings else "findings",
        "done": False,
        "mock_output_accepted": False,
        "changed_work_files": False,
        "ok": not findings,
        "findings": findings,
        "repair_allowed": False,
    }


def repair_work_folder(work_dir, store_dir, ty_approved: bool = False) -> dict:
    """Repair waits for Ty. The default is refuse, and this check stays read-only."""
    if not ty_approved:
        raise ProtectError("repair waits for Ty's approval")
    raise ProtectError("this F055 check stays read-only; repair is not applied here")


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F055 tool never does either."""
    return False
