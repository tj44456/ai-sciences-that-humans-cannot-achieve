"""Scoreboard: grades and pass rate for each worker, kept in scoreboard.json.

The scheduler reads it so weak workers get fewer or easier units. The file is
rewritten atomically after each grade; the append-only event log keeps history.
"""
from __future__ import annotations

from pathlib import Path

from .schema import atomic_write_json, read_json, utc_now

WEAK_MIN_GRADED = 3     # judge a worker only after this many grades
WEAK_PASS_RATE = 0.5    # below this, the worker is "weak"


class Scoreboard:
    def __init__(self, home: str | Path):
        self.path = Path(home) / "scoreboard.json"

    def load(self) -> dict:
        if self.path.exists():
            try:
                return read_json(self.path)
            except (OSError, ValueError):
                pass
        return {"workers": {}}

    def record(self, worker: str, grade: dict, difficulty: str = "normal") -> dict:
        data = self.load()
        w = data["workers"].setdefault(worker, {"graded": 0, "passed": 0, "failed": 0,
                                                "score_sum": 0.0, "must_pass_failures": 0})
        w["graded"] += 1
        w["passed" if grade.get("passed") else "failed"] += 1
        w["score_sum"] = round(w["score_sum"] + float(grade.get("score", 0.0)), 3)
        if grade.get("must_pass_failed"):
            w["must_pass_failures"] += 1
        w["pass_rate"] = round(w["passed"] / w["graded"], 3)
        w["avg_score"] = round(w["score_sum"] / w["graded"], 3)
        w["last_difficulty"] = difficulty
        w["updated_at"] = utc_now()
        atomic_write_json(self.path, data)
        return w

    def stats(self, worker: str) -> dict:
        return self.load()["workers"].get(worker, {"graded": 0, "passed": 0, "pass_rate": None, "avg_score": None})

    def is_weak(self, worker: str) -> bool:
        s = self.stats(worker)
        return s["graded"] >= WEAK_MIN_GRADED and (s.get("pass_rate") or 0) < WEAK_PASS_RATE

    def table(self) -> str:
        rows = ["worker           graded  passed  failed  pass_rate  avg_score  weak"]
        for name, s in sorted(self.load()["workers"].items()):
            rows.append(f"{name:<16} {s['graded']:>6}  {s['passed']:>6}  {s['failed']:>6}  "
                        f"{s.get('pass_rate', 0):>9}  {s.get('avg_score', 0):>9}  {'yes' if self.is_weak(name) else 'no'}")
        return "\n".join(rows)
