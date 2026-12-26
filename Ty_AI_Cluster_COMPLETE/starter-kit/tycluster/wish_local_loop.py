"""F003: a local plan-work-grade-resume loop and a small topic grouping.

This is the closest buildable slice of the 'bert' wish. It is not a frontier
model, it does not run ceaselessly, and it is not BERTopic. The loop takes one
step at a time and can resume from a saved checkpoint. Topic grouping uses
stdlib word counts. Mock output does not mark the wish done. This module does
not change tysbox.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

WISH_ID = "F003"
WISH_TEXT = (
    "Code a new generative AI called 'bert', based planning-wise on a frontier "
    "model, that works on the wishes automatically and ceaselessly, and gets a "
    "BERTopic model working."
)
STEPS = ("plan", "work", "grade")
STATE_NAME = "loop_state.json"
STOPWORDS = {
    "a", "an", "and", "as", "at", "be", "by", "for", "from", "in", "is", "it",
    "of", "on", "or", "that", "the", "to", "with",
}
TOKEN_RE = re.compile(r"[a-z0-9]+")


class LocalLoopError(ValueError):
    """The local loop or topic grouping cannot be completed."""


def _state_path(store_dir) -> Path:
    return Path(store_dir) / STATE_NAME


def _write_state(store_dir, state: dict) -> Path:
    store = Path(store_dir)
    store.mkdir(parents=True, exist_ok=True)
    path = _state_path(store)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return path


def _read_state(store_dir) -> dict:
    path = _state_path(store_dir)
    if not path.is_file():
        raise LocalLoopError("loop checkpoint is missing")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LocalLoopError(f"loop checkpoint does not parse: {exc}") from exc


def start_loop(store_dir, wish_text: str = WISH_TEXT) -> dict:
    """Start a resumable local loop. The wish stays unfinished."""
    text = (wish_text or "").strip()
    if not text:
        raise LocalLoopError("wish text is empty")
    state = {
        "wish_id": WISH_ID,
        "wish": text,
        "step_index": 0,
        "steps_done": [],
        "plan": [],
        "work_output": "",
        "grade": None,
        "done": False,
        "mock_output_accepted": False,
        "ceaseless": False,
    }
    path = _write_state(store_dir, state)
    return {
        "wish_id": WISH_ID,
        "label": "started",
        "done": False,
        "mock_output_accepted": False,
        "ceaseless": False,
        "checkpoint": str(path),
        "note": (
            "F003 starts a local plan-work-grade loop. This is not a frontier "
            "model and not endless running. Mock output does not make it done."
        ),
    }


def run_one_step(store_dir) -> dict:
    """Advance the loop by one step and save a checkpoint."""
    state = _read_state(store_dir)
    index = int(state.get("step_index", 0))
    if index >= len(STEPS):
        return {
            "wish_id": WISH_ID,
            "label": "paused",
            "done": False,
            "mock_output_accepted": False,
            "ceaseless": False,
            "step": None,
            "steps_done": list(state.get("steps_done", [])),
            "note": (
                "F003 finished one plan-work-grade cycle and paused. The wish "
                "stays unfinished."
            ),
        }
    step = STEPS[index]
    if step == "plan":
        state["plan"] = [
            "read the wish",
            "write one local work note",
            "grade the note against the wish text",
        ]
    elif step == "work":
        state["work_output"] = (
            "Local work note for F003: plan, work, and grade one wish at a time."
        )
    elif step == "grade":
        output = state.get("work_output") or ""
        state["grade"] = {
            "passed": bool(output) and "F003" in output,
            "checked": "work note is present and names F003",
        }
    state["steps_done"] = list(state.get("steps_done", [])) + [step]
    state["step_index"] = index + 1
    state["done"] = False
    state["mock_output_accepted"] = False
    state["ceaseless"] = False
    _write_state(store_dir, state)
    return {
        "wish_id": WISH_ID,
        "label": step,
        "done": False,
        "mock_output_accepted": False,
        "ceaseless": False,
        "step": step,
        "steps_done": list(state["steps_done"]),
        "grade": state.get("grade"),
    }


def resume_loop(store_dir) -> dict:
    """Resume from the saved checkpoint and run the next step only."""
    state = _read_state(store_dir)
    return {
        "wish_id": WISH_ID,
        "label": "resumed",
        "done": False,
        "mock_output_accepted": False,
        "ceaseless": False,
        "step_index": int(state.get("step_index", 0)),
        "steps_done": list(state.get("steps_done", [])),
        "next": run_one_step(store_dir),
    }


def _tokens(text: str) -> list[str]:
    return [token for token in TOKEN_RE.findall(text.lower()) if token not in STOPWORDS]


def group_topics(documents) -> dict:
    """Group documents by their most frequent remaining word. Not BERTopic."""
    if not documents:
        raise LocalLoopError("topic grouping needs at least one document")
    groups: dict[str, list[int]] = {}
    labels = []
    for index, document in enumerate(documents):
        text = str(document).strip()
        if not text:
            raise LocalLoopError("topic document is empty")
        counts = Counter(_tokens(text))
        if not counts:
            label = "untitled"
        else:
            label = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
        labels.append(label)
        groups.setdefault(label, []).append(index)
    return {
        "wish_id": WISH_ID,
        "label": "grouped",
        "done": False,
        "mock_output_accepted": False,
        "bertopic": False,
        "method": "stdlib word counts",
        "labels": labels,
        "groups": groups,
        "note": (
            "F003 groups documents with stdlib word counts. This is not "
            "BERTopic. Mock output does not make the wish done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F003 tool never does either."""
    return False
