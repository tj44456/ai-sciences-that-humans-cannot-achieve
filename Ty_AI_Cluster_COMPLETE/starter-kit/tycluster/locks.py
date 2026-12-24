"""Lock files: make sure only one worker processes a unit at a time.

A lock is created with exclusive-create mode ("x"), which fails if the file
already exists. That works on Windows and Linux without extra packages.

Crash-safe resume: if a worker dies, its lock stays behind. The scheduler
checks the process id and start time written in the lock; if that process is
gone, the lock is MOVED to locks/stale/ (never deleted) and the unit goes back
to "ready", keeping its checkpoints.
"""
from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

from .schema import utc_now


def pid_alive(pid: int) -> bool:
    """Best-effort check whether a process id is still running."""
    if pid <= 0:
        return False
    if sys.platform == "win32":
        import ctypes
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        k32 = ctypes.windll.kernel32
        handle = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if k32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return code.value == STILL_ACTIVE
            return True
        finally:
            k32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class Lock:
    def __init__(self, home: str | Path, unit_id: str, owner: str):
        self.path = Path(home) / "locks" / f"{unit_id}.lock"
        self.owner = owner
        self.held = False

    def acquire(self) -> bool:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.path, "x", encoding="utf-8") as f:
                json.dump({"owner": self.owner, "pid": os.getpid(), "at": utc_now()}, f)
        except FileExistsError:
            return False
        self.held = True
        return True

    def release(self) -> None:
        """Give up the lock by moving it to locks/stale/ (the kit never deletes files)."""
        if self.held and self.path.exists():
            stale = self.path.parent / "stale" / f"{self.path.name}.{uuid.uuid4().hex[:8]}"
            stale.parent.mkdir(parents=True, exist_ok=True)
            os.replace(self.path, stale)
        self.held = False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.release()
        return False


def lock_is_stale(lock_path: Path) -> bool:
    """A lock is stale if the process that wrote it is no longer running."""
    try:
        info = json.loads(lock_path.read_text(encoding="utf-8"))
        return not pid_alive(int(info.get("pid", -1)))
    except (OSError, ValueError, json.JSONDecodeError):
        return True  # unreadable lock: treat as stale, but keep the file


def move_stale_lock(lock_path: Path) -> Path:
    stale = lock_path.parent / "stale" / f"{lock_path.name}.{uuid.uuid4().hex[:8]}"
    stale.parent.mkdir(parents=True, exist_ok=True)
    os.replace(lock_path, stale)
    return stale
