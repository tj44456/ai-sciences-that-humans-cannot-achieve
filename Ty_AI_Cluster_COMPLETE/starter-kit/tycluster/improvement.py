"""Continuous improvement: light support for open-ended growth over time.

1. Knowledge base: plain-text files in knowledge/ that grow from graded units:
     lessons.md      short lessons from units that passed
     solutions/      reusable outputs of units that passed
     failures.md     failure notes from grades that failed
   Workers read a short excerpt before they start a unit.
2. Ratcheting standards: a worker whose recent pass rate stays high gets a higher
   pass threshold (up to a cap). Failed grades add regression checks, so old
   mistakes are tested again on later units.
3. Scale-out: new workers/model endpoints (local or cloud) are added by appending
   to workers.json. Cloud workers are marked as needing Ty's approval before use.
4. Self-review units: propose improvements to the system. They are graded like any
   unit, then ALWAYS wait for Ty's approval, and are never applied by the kit.

Growth is open-ended over time, but every step is bounded by the PC's resources
(disk, RAM, model speed) and stays approval-gated.
"""
from __future__ import annotations

import json
import re

from .approval import ApprovalGate
from .grader import Grader
from .schema import add_checkpoint, atomic_write_json, new_unit, read_json, utc_now
from .scoreboard import Scoreboard

RATCHET_MIN_GRADED = 5
RATCHET_PASS_RATE = 0.9
RATCHET_STEP = 0.05
RATCHET_CAP = 0.95
BASE_THRESHOLD = 0.8


class KnowledgeBase:
    def __init__(self, home):
        self.dir = home / "knowledge"
        self.solutions = self.dir / "solutions"
        self.regression = self.dir / "regression_checks.jsonl"

    def init(self):
        self.solutions.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _append(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")

    def record_pass(self, unit):
        text = (unit.get("outputs") or {}).get("text", "")
        self._append(self.dir / "lessons.md",
                     f"- [{utc_now()}] {unit['id']} passed (grade {(unit.get('verification') or {}).get('score')}): {unit['goal'][:120]}")
        safe = re.sub(r"[^A-Za-z0-9_-]", "_", unit["id"])
        (self.solutions / f"{safe}.md").write_text(f"# {unit['goal']}\n\n{text}\n", encoding="utf-8")

    def record_failure(self, unit, grade):
        fb = "; ".join(grade.get("feedback", []))[:300]
        self._append(self.dir / "failures.md", f"- [{utc_now()}] {unit['id']} failed: {fb}")
        # Regression check: remember what went wrong so later units are checked for it.
        for crit in grade.get("must_pass_failed", []):
            self._append(self.regression, json.dumps({"from_unit": unit["id"], "criterion": crit, "at": utc_now()}))
        if grade.get("must_pass_failed"):
            return
        self._append(self.regression, json.dumps({"from_unit": unit["id"], "criterion": "score_below_threshold",
                                                  "feedback": fb, "at": utc_now()}))

    def regression_checks(self):
        if not self.regression.exists():
            return []
        out = []
        for line in self.regression.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
        return out

    def context(self, max_chars: int = 1200) -> str:
        """Short excerpt a worker reads before starting (bounded for small models)."""
        parts = []
        for name in ("lessons.md", "failures.md"):
            p = self.dir / name
            if p.exists():
                lines = p.read_text(encoding="utf-8").splitlines()[-5:]
                parts.append(f"{name}:\n" + "\n".join(lines))
        regs = sorted({r["criterion"] for r in self.regression_checks()})
        if regs:
            parts.append("Past mistakes to avoid (regression checks): " + ", ".join(regs))
        return ("\n".join(parts))[:max_chars]


class Standards:
    """Per-worker ratcheted pass thresholds, kept in knowledge/standards.json."""

    def __init__(self, home):
        self.home = home
        self.path = home / "knowledge" / "standards.json"

    def load(self):
        return read_json(self.path) if self.path.exists() else {"workers": {}, "history": []}

    def threshold_for(self, worker: str) -> float:
        return float(self.load()["workers"].get(worker, BASE_THRESHOLD))

    def ratchet(self, log=None) -> list[str]:
        """Raise the threshold for workers whose pass rate stayed high. Never lowers it."""
        data = self.load()
        sb = Scoreboard(self.home)
        raised = []
        for worker, s in sb.load()["workers"].items():
            if s["graded"] >= RATCHET_MIN_GRADED and (s.get("pass_rate") or 0) >= RATCHET_PASS_RATE:
                cur = float(data["workers"].get(worker, BASE_THRESHOLD))
                new = min(RATCHET_CAP, round(cur + RATCHET_STEP, 3))
                if new > cur:
                    data["workers"][worker] = new
                    data["history"].append({"at": utc_now(), "worker": worker, "from": cur, "to": new})
                    raised.append(worker)
                    if log:
                        log.write("standard_raised", worker=worker, threshold=new)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.path, data)
        return raised


def add_worker(home, name: str, endpoint: str = "mock", location: str = "local", log=None,
               base_url: str | None = None, model: str | None = None,
               api_key_env: str | None = None) -> dict:
    """Scale out: register another worker/model endpoint without redesign.

    The default endpoint stays mock. A local openai_compatible worker can record
    its own localhost base_url and model. Cloud workers are recorded as needing
    Ty's approval before they are used. This function writes only the given home
    folder; it does not change workers on tysbox.
    """
    path = home / "workers.json"
    data = read_json(path)
    if any(w["name"] == name for w in data["workers"]):
        return {"added": False, "reason": "already registered"}
    recorded = endpoint
    if endpoint == "openai_compatible" and (base_url or model):
        if not base_url or not model:
            return {"added": False, "reason": "openai_compatible needs base_url and model"}
        from .endpoints import EndpointError, OpenAICompatibleEndpoint
        try:
            OpenAICompatibleEndpoint(base_url, model, api_key_env=api_key_env)
        except EndpointError as exc:
            return {"added": False, "reason": str(exc)}
        recorded = {
            "kind": "openai_compatible",
            "base_url": base_url,
            "model": model,
        }
        if api_key_env:
            recorded["api_key_env"] = api_key_env
    elif endpoint not in ("mock", "openai_compatible"):
        return {"added": False, "reason": f"unknown endpoint kind: {endpoint}"}
    entry = {"name": name, "role": "worker", "endpoint": recorded, "location": location,
             "requires_approval": location != "local", "enabled": location == "local"}
    data["workers"].append(entry)
    atomic_write_json(path, data)
    if log:
        log.write("worker_added", worker=name, location=location, enabled=entry["enabled"])
    return {"added": True, "worker": entry}


def create_self_review(store, log) -> dict:
    """Create a self-review unit proposing improvements, based on the scoreboard and failures."""
    sb = Scoreboard(store.home).load()["workers"]
    kb = KnowledgeBase(store.home)
    wish_text = "Self-review: propose improvements to the Ty AI Cluster itself."
    unit = new_unit("SELF-REVIEW", wish_text, goal="Propose improvements to the cluster based on grades and failures.",
                    kind="self_review", inputs={"scoreboard": sb, "recent_failures": kb.context()},
                    acceptance=["lists concrete proposals", "does not apply any change"])
    unit["risk"] = "system_change"
    unit["inputs"]["note"] = "Proposals only. Never self-applied; Ty decides."
    store.save_unit(unit)
    log.write("self_review_created", unit_id=unit["id"])
    return unit


def finish_self_review(store, log, unit_id: str, proposal_text: str) -> dict:
    """Grade a self-review proposal, then always send it to Ty for approval."""
    unit = store.load_unit(unit_id)
    unit["outputs"] = {"text": proposal_text, "by": "self-review"}
    grade = Grader(None).grade(unit)
    unit["verification"] = grade
    add_checkpoint(unit, "graded", f"self-review grade {grade['score']} passed={grade['passed']}")
    if not grade["passed"]:
        unit["status"] = "held"
        unit["next_step"] = "self-review proposal failed grading; Ty may review"
        store.save_unit(unit)
        return unit
    ApprovalGate(store, log).request(unit)  # sets awaiting_approval
    unit = store.load_unit(unit_id)
    unit["next_step"] = "wait for Ty; approved proposals are applied by Ty, never by the kit"
    store.save_unit(unit)
    return unit
