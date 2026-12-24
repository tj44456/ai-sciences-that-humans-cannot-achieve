"""The work-unit format: one small plain-text JSON file per piece of work.

Key design rule: every work unit is a small plain-text file with a fixed set of
fields, so any AI (or Ty) can read it, understand it, add to it and resume it.
Each unit also carries its acceptance criteria and grading rubric ("making the
grade"), so whoever checks it knows exactly what "done" means.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import uuid
from pathlib import Path


SCHEMA_NAME = "ty-ai-cluster/work-unit"
SCHEMA_VERSION = 1

# Every unit file must contain these fields.
REQUIRED_FIELDS = (
    "schema", "schema_version", "id", "parent_wish", "goal", "inputs", "status",
    "assigned_worker", "checkpoints", "outputs", "verification", "next_step",
    "acceptance", "rubric",
)

# Allowed values for "status" (the pipeline stages).
STATUSES = (
    "ready",              # waiting in the queue
    "assigned",           # scheduler picked a worker
    "working",            # a worker holds the lock and is processing it
    "returned",           # worker wrote outputs; waiting for Omega to grade
    "needs_revision",     # grade failed; goes back to ready if attempts remain
    "verified",           # grade passed (threshold met and all must-pass checks passed)
    "awaiting_approval",  # risky action stopped until Ty decides
    "approved",           # Ty approved the risky action (still NOT executed by this kit)
    "rejected",           # Ty rejected the risky action
    "held",               # escalated to Ty (kept failing, or outcome unknown)
    "assembled",          # included in the final answer
)

# Statuses that mean "a worker may have been in the middle of this unit".
IN_PROGRESS = ("assigned", "working")

# Statuses in which a part counts as finished for merging purposes.
SETTLED = ("verified", "approved", "rejected", "held", "assembled")


def utc_now() -> str:
    """Current UTC time as an ISO-8601 string (sortable, unambiguous)."""
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def _default_rubric(kind):
    from .grader import default_rubric  # imported here to avoid a circular import
    return default_rubric(kind)


def new_unit(wish_id: str, wish_text: str, goal: str, *, role: str = "worker",
             kind: str = "task", inputs: dict | None = None,
             depends_on: list[str] | None = None, acceptance: list[str] | None = None,
             risk: str = "none", max_attempts: int = 4, difficulty: str = "normal",
             rubric: dict | None = None) -> dict:
    """Create a new unit dict with every required field filled in."""
    return {
        "schema": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "id": new_id("U"),
        "parent_wish": {"id": wish_id, "text": wish_text},
        "goal": goal,
        "inputs": inputs or {},
        "status": "ready",
        "assigned_worker": None,
        "checkpoints": [],
        "outputs": None,
        "verification": None,
        "next_step": "dispatch",
        # "Making the grade":
        "acceptance": acceptance or ["output is not empty", "output addresses the goal"],
        "rubric": rubric or _default_rubric(kind),
        "grade_history": [],
        # Extra bookkeeping fields used by the kit:
        "role": role,                  # which "core" should do it: worker / assembler / ...
        "kind": kind,                  # task / assemble / action
        "depends_on": depends_on or [],
        "risk": risk,                  # "none" or a short label such as "purchase_or_spend"
        "difficulty": difficulty,      # easy / normal / hard (weak workers get easy units)
        "attempts": 0,
        "max_attempts": max_attempts,  # after this many failed attempts the unit is escalated to Ty
        "tried_workers": [],
        "cross_check": None,           # filled in when two workers cross-check a unit
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }


def add_checkpoint(unit: dict, step: str, note: str) -> None:
    """Append a progress note. Workers call this after every step."""
    unit["checkpoints"].append({"at": utc_now(), "step": step, "note": note})
    unit["updated_at"] = utc_now()


def validate_unit(unit: dict) -> list[str]:
    """Return a list of problems; an empty list means the unit is valid."""
    problems = []
    if not isinstance(unit, dict):
        return ["unit is not a JSON object"]
    for field in REQUIRED_FIELDS:
        if field not in unit:
            problems.append(f"missing field: {field}")
    if unit.get("schema") != SCHEMA_NAME:
        problems.append("wrong schema name")
    if unit.get("status") not in STATUSES:
        problems.append(f"unknown status: {unit.get('status')!r}")
    if not isinstance(unit.get("checkpoints", []), list):
        problems.append("checkpoints must be a list")
    pw = unit.get("parent_wish")
    if not (isinstance(pw, dict) and "id" in pw and "text" in pw):
        problems.append("parent_wish must be an object with id and text")
    rb = unit.get("rubric")
    if not (isinstance(rb, dict) and isinstance(rb.get("criteria"), list)):
        problems.append("rubric must be an object with a criteria list")
    return problems


def atomic_write_json(path: Path, data: dict) -> None:
    """Write JSON safely: write a temp file, flush to disk, then rename over the target.

    If the PC crashes mid-write, the old file stays intact; there is never a
    half-written unit file.
    """
    path = Path(path)
    tmp = path.with_name(path.name + f".tmp-{uuid.uuid4().hex[:8]}")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
