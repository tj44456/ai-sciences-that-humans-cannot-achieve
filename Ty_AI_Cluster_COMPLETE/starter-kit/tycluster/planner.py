"""Local wish planner for M-007.

Emits 1-6 small goals with acceptance criteria and keeps Ty's wish text exactly.
A model endpoint may propose the goals. If no model is available, or the model
reply is unusable, the planner falls back to the rule-based splitter.
"""
from __future__ import annotations

import json
import re

from .schema import new_unit, validate_unit

MAX_UNITS = 6
DEFAULT_ACCEPTANCE = (
    "output is not empty",
    "output addresses the goal",
)


def _split_wish(text: str, max_units: int = MAX_UNITS) -> list[str]:
    from .scheduler import split_wish
    return split_wish(text, max_units=max_units)


def _clean_goals(raw_goals, max_units: int) -> list[str]:
    goals = []
    if not isinstance(raw_goals, list):
        return goals
    for item in raw_goals:
        if isinstance(item, str):
            goal = item.strip()
        elif isinstance(item, dict):
            goal = str(item.get("goal") or "").strip()
        else:
            continue
        if goal:
            goals.append(goal)
        if len(goals) >= max_units:
            break
    return goals


def _goals_from_model(text: str, endpoint, max_units: int) -> list[str] | None:
    if endpoint is None or not hasattr(endpoint, "chat"):
        return None
    system = (
        "ROLE: planner\n"
        "Split the wish into 1-6 small goals. Reply with JSON only: "
        '{"goals": ["...", "..."]}. Do not change the wish text.'
    )
    try:
        reply = endpoint.chat(system, text)
    except Exception:
        return None
    if not isinstance(reply, str) or not reply.strip():
        return None
    payload = reply.strip()
    match = re.search(r"\{.*\}", payload, re.S)
    if match:
        payload = match.group(0)
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        return None
    goals = _clean_goals(data.get("goals") if isinstance(data, dict) else data, max_units)
    return goals or None


def plan_wish(text: str, endpoint=None, max_units: int = MAX_UNITS) -> dict:
    """Return planner output. wish_text is always the original wish, unchanged."""
    if type(max_units) is not int or max_units < 1:
        raise ValueError("max_units must be a whole number >= 1")
    max_units = min(max_units, MAX_UNITS)
    source = "rule-based-fallback"
    goals = _goals_from_model(text, endpoint, max_units)
    if goals:
        source = "model"
    else:
        goals = _split_wish(text, max_units=max_units)
    units = []
    for goal in goals[:max_units]:
        units.append({
            "goal": goal,
            "acceptance": list(DEFAULT_ACCEPTANCE) + [
                "the original wish text is preserved exactly",
            ],
        })
    if not units:
        units = [{
            "goal": text.strip(),
            "acceptance": list(DEFAULT_ACCEPTANCE) + [
                "the original wish text is preserved exactly",
            ],
        }]
    return {
        "wish_text": text,
        "planner": source,
        "units": units,
    }


def planned_units(wish_id: str, text: str, endpoint=None) -> list[dict]:
    """Build schema-valid task units from the planner output."""
    plan = plan_wish(text, endpoint=endpoint)
    built = []
    for item in plan["units"]:
        unit = new_unit(
            wish_id,
            text,
            goal=item["goal"],
            role="worker",
            kind="task",
            acceptance=item["acceptance"],
            difficulty="easy" if len(item["goal"]) < 60 else "normal",
        )
        problems = validate_unit(unit)
        if problems:
            raise ValueError("planner produced an invalid unit: " + "; ".join(problems))
        if unit["parent_wish"]["text"] != text:
            raise ValueError("planner must keep the wish text exactly")
        built.append(unit)
    return built
