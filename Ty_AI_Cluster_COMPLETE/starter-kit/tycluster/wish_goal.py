"""F011: a resumable local goal-achievement loop.

This tool keeps one goal and takes one step at a time: learn, plan, test,
correct, and act. Learning reads a local knowledge file. Testing grades the
local work note. Correction writes a lesson or a failure note. Acting records
a local software note. Real-world action waits for Ty's approval. 'Forever'
becomes a saved checkpoint that can resume. Mock output does not mark the
wish done. This module does not change tysbox.
"""
from __future__ import annotations

import json
from pathlib import Path

WISH_ID = "F011"
WISH_TEXT = (
    "Make the AI a goal-achievement system that keeps learning, planning, "
    "testing, correcting and acting over time."
)
STEPS = ("learn", "plan", "test", "correct", "act")
STATE_NAME = "goal_state.json"
KNOWLEDGE_DIR = "knowledge"
LESSONS_NAME = "lessons.md"
FAILURES_NAME = "failures.md"
ACTION_NAME = "local_action.txt"


class GoalLoopError(ValueError):
    """The local goal loop cannot be completed."""


def _state_path(store_dir) -> Path:
    return Path(store_dir) / STATE_NAME


def _knowledge_dir(store_dir) -> Path:
    return Path(store_dir) / KNOWLEDGE_DIR


def _write_state(store_dir, state: dict) -> Path:
    store = Path(store_dir)
    store.mkdir(parents=True, exist_ok=True)
    path = _state_path(store)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return path


def _read_state(store_dir) -> dict:
    path = _state_path(store_dir)
    if not path.is_file():
        raise GoalLoopError("goal checkpoint is missing")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GoalLoopError(f"goal checkpoint does not parse: {exc}") from exc


def _append(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(text.rstrip() + "\n")


def _read_excerpt(store_dir, max_chars: int = 400) -> str:
    parts = []
    knowledge = _knowledge_dir(store_dir)
    for name in (LESSONS_NAME, FAILURES_NAME):
        path = knowledge / name
        if path.is_file():
            lines = path.read_text(encoding="utf-8").splitlines()[-5:]
            if lines:
                parts.append(f"{name}:\n" + "\n".join(lines))
    return ("\n".join(parts))[:max_chars]


def start_goal(store_dir, goal_text: str = WISH_TEXT) -> dict:
    """Start a resumable local goal loop. The wish stays unfinished."""
    text = (goal_text or "").strip()
    if not text:
        raise GoalLoopError("goal text is empty")
    knowledge = _knowledge_dir(store_dir)
    knowledge.mkdir(parents=True, exist_ok=True)
    lessons = knowledge / LESSONS_NAME
    if not lessons.is_file():
        lessons.write_text("", encoding="utf-8")
    state = {
        "wish_id": WISH_ID,
        "goal": text,
        "step_index": 0,
        "steps_done": [],
        "learned": "",
        "plan": [],
        "work_output": "",
        "grade": None,
        "correction": "",
        "action": "",
        "done": False,
        "mock_output_accepted": False,
        "forever": False,
        "approval_gated": True,
        "real_world_action": False,
    }
    path = _write_state(store_dir, state)
    return {
        "wish_id": WISH_ID,
        "label": "started",
        "done": False,
        "mock_output_accepted": False,
        "forever": False,
        "approval_gated": True,
        "real_world_action": False,
        "checkpoint": str(path),
        "note": (
            "F011 starts a local learn-plan-test-correct-act loop. 'Forever' "
            "becomes a saved checkpoint. Real-world action waits for Ty. "
            "Mock output does not make it done."
        ),
    }


def run_one_step(store_dir) -> dict:
    """Advance the goal loop by one step and save a checkpoint."""
    state = _read_state(store_dir)
    index = int(state.get("step_index", 0))
    if index >= len(STEPS):
        return {
            "wish_id": WISH_ID,
            "label": "paused",
            "done": False,
            "mock_output_accepted": False,
            "forever": False,
            "approval_gated": True,
            "real_world_action": False,
            "step": None,
            "steps_done": list(state.get("steps_done", [])),
            "note": (
                "F011 finished one learn-plan-test-correct-act cycle and "
                "paused. The wish stays unfinished."
            ),
        }
    step = STEPS[index]
    knowledge = _knowledge_dir(store_dir)
    if step == "learn":
        state["learned"] = _read_excerpt(store_dir)
    elif step == "plan":
        state["plan"] = [
            "read the local knowledge file",
            "write one local work note for F011",
            "test the note, correct it, and record a local action",
        ]
        state["work_output"] = (
            "Local work note for F011: learn, plan, test, correct, and act "
            "one goal at a time."
        )
    elif step == "test":
        output = state.get("work_output") or ""
        state["grade"] = {
            "passed": bool(output) and "F011" in output,
            "checked": "work note is present and names F011",
        }
    elif step == "correct":
        grade = state.get("grade") or {}
        if grade.get("passed"):
            lesson = f"- F011 passed: {state.get('goal', '')[:120]}"
            _append(knowledge / LESSONS_NAME, lesson)
            state["correction"] = "recorded a local lesson"
        else:
            failure = "- F011 failed: work note was missing or did not name F011"
            _append(knowledge / FAILURES_NAME, failure)
            state["work_output"] = (
                "Corrected local work note for F011: learn, plan, test, "
                "correct, and act one goal at a time."
            )
            state["correction"] = "recorded a local failure and corrected the note"
    elif step == "act":
        action = (
            "Local software action for F011: keep the checkpoint and wait. "
            "Real-world action waits for Ty's approval."
        )
        Path(store_dir, ACTION_NAME).write_text(action + "\n", encoding="utf-8")
        state["action"] = action
        state["real_world_action"] = False
    state["steps_done"] = list(state.get("steps_done", [])) + [step]
    state["step_index"] = index + 1
    state["done"] = False
    state["mock_output_accepted"] = False
    state["forever"] = False
    state["approval_gated"] = True
    state["real_world_action"] = False
    _write_state(store_dir, state)
    return {
        "wish_id": WISH_ID,
        "label": step,
        "done": False,
        "mock_output_accepted": False,
        "forever": False,
        "approval_gated": True,
        "real_world_action": False,
        "step": step,
        "steps_done": list(state["steps_done"]),
        "grade": state.get("grade"),
        "correction": state.get("correction"),
        "action": state.get("action"),
    }


def resume_goal(store_dir) -> dict:
    """Resume from the saved checkpoint and run the next step only."""
    state = _read_state(store_dir)
    return {
        "wish_id": WISH_ID,
        "label": "resumed",
        "done": False,
        "mock_output_accepted": False,
        "forever": False,
        "approval_gated": True,
        "real_world_action": False,
        "step_index": int(state.get("step_index", 0)),
        "steps_done": list(state.get("steps_done", [])),
        "next": run_one_step(store_dir),
    }


def refuse_real_world_action() -> dict:
    """Refuse a real-world action. Acting in the world waits for Ty."""
    raise GoalLoopError(
        "real-world action waits for Ty's approval; this loop records a "
        "local software note only"
    )


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F011 tool never does either."""
    return False
