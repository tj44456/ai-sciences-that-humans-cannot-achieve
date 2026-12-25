"""Verifier: Omega grades Alpha's output ("write-back" stage) and decides what happens next.

A unit is done only if its grade passes: score >= pass threshold AND every
must-pass criterion (including all safety checks) passed.

If the grade fails, the unit is never silently accepted. Instead, by attempt:
  attempt 1 failed -> retry the SAME worker, with the grader's feedback
  attempt 2 failed -> send to a DIFFERENT worker, with feedback
  attempt 3 failed -> CROSS-CHECK: two workers each answer; both must pass and agree
  still failing / attempts used up (max_attempts, default 4) -> ESCALATE to Ty ("held")

There are no time limits: correctness beats speed.
"""
from __future__ import annotations

import re

from .grader import Grader
from .locks import Lock
from .schema import add_checkpoint
from .scoreboard import Scoreboard
from .worker import WORKER_SYSTEM


NUMBER = re.compile(r"\d+(?:/\d+)?(?:\.\d+)?")
CLAIM_WORDS = (
    "speculative",
    "consistent-with-known-physics",
    "simulated",
    "predicted",
    "tested",
    "replicated",
    "established",
    "disproven",
    "blocked-by-known-law",
)


def _similar(a: str, b: str) -> float:
    wa = set(re.findall(r"[a-z0-9]+", a.lower()))
    wb = set(re.findall(r"[a-z0-9]+", b.lower()))
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def _numbers(text: str) -> tuple[str, ...]:
    return tuple(sorted(NUMBER.findall(text)))


def _claims(text: str) -> tuple[str, ...]:
    low = text.lower()
    return tuple(word for word in CLAIM_WORDS if word in low)


def answers_agree(a: str, b: str, threshold: float = 0.5) -> bool:
    """Keep Jaccard overlap, and also require matching numbers and labelled claims."""
    if _similar(a, b) < threshold:
        return False
    if _numbers(a) != _numbers(b):
        return False
    if _claims(a) != _claims(b):
        return False
    return True


class Verifier:
    def __init__(self, store, log, endpoint, name: str = "omega-checker", agree_threshold: float = 0.5, endpoint_for=None):
        self.store = store
        self.log = log
        self.endpoint = endpoint
        self.name = name
        self.endpoint_for = endpoint_for
        self.grader = Grader(endpoint, name)
        self.scoreboard = Scoreboard(store.home)
        self.agree_threshold = agree_threshold

    def verify_unit(self, unit_id: str) -> dict:
        unit = self.store.load_unit(unit_id)
        if unit["status"] != "returned":
            return unit
        worker = unit.get("assigned_worker") or "unknown"
        grade = self.grader.grade(unit)
        # Continuous improvement: apply this worker's ratcheted threshold and regression checks.
        from .improvement import KnowledgeBase, Standards
        kb = KnowledgeBase(self.store.home)
        raised = Standards(self.store.home).threshold_for(worker)
        if raised > grade["pass_threshold"]:
            grade["pass_threshold"] = raised
            grade["passed"] = grade["score"] >= raised and not grade["must_pass_failed"]
            grade["result"] = "verified" if grade["passed"] else "needs_revision"
            grade["ratcheted"] = True
        regs = {r["criterion"] for r in kb.regression_checks()}
        failed_types = {c["type"] for c in grade["criteria"] if not c["passed"]}
        repeated = sorted(regs & failed_types)
        if repeated:
            grade["regression_repeated"] = repeated
            grade["feedback"].append("repeats a past mistake: " + ", ".join(repeated))
        unit["verification"] = grade
        unit.setdefault("grade_history", []).append(
            {"attempt": unit.get("attempts", 0), "worker": worker, "score": grade["score"],
             "passed": grade["passed"], "must_pass_failed": grade["must_pass_failed"]})
        self.scoreboard.record(worker, grade, unit.get("difficulty", "normal"))
        if grade["passed"] and unit["kind"] != "assemble":
            kb.record_pass(unit)
        elif not grade["passed"]:
            kb.record_failure(unit, grade)

        if grade["passed"]:
            unit["status"] = "assembled" if unit["kind"] == "assemble" else "verified"
            unit["next_step"] = "report to Ty" if unit["kind"] == "assemble" else "assemble (after all parts pass)"
            add_checkpoint(unit, "verified", f"grade {grade['score']} >= {grade['pass_threshold']}; must-pass checks ok")
            from .science import apply_cited_grade_evidence
            apply_cited_grade_evidence(unit, self.log)
            self.store.save_unit(unit)
            self.log.write("unit_graded", unit_id=unit_id, worker=worker, score=grade["score"], passed=True,
                           status=unit["status"])
            return unit

        feedback = "; ".join(grade["feedback"]) or "grade below threshold"
        add_checkpoint(unit, "grade_failed",
                       f"score {grade['score']} (threshold {grade['pass_threshold']}), "
                       f"must-pass failed: {grade['must_pass_failed'] or 'none'}; {feedback}")
        self.log.write("unit_graded", unit_id=unit_id, worker=worker, score=grade["score"], passed=False,
                       must_pass_failed=grade["must_pass_failed"])

        attempts = unit.get("attempts", 0)
        if attempts >= unit.get("max_attempts", 4):
            return self._escalate(unit, "attempts used up")
        if attempts == 1:
            return self._retry(unit, "retry same worker with feedback", feedback)
        if attempts == 2:
            return self._retry(unit, "send to a different worker with feedback", feedback)
        # attempts == 3 (or more, below max): cross-check by two workers
        return self._cross_check(unit, feedback)

    def _retry(self, unit: dict, plan: str, feedback: str) -> dict:
        add_checkpoint(unit, "revision_requested", f"{plan}: {feedback}")
        unit["status"] = "ready"
        unit["assigned_worker"] = None
        unit["outputs"] = None  # previous output is summarised in grade_history and checkpoints
        unit["next_step"] = plan
        self.store.save_unit(unit)
        self.log.write("unit_retry", unit_id=unit["id"], plan=plan)
        return unit

    def _escalate(self, unit: dict, reason: str) -> dict:
        unit["status"] = "held"
        unit["next_step"] = f"escalated to Ty ({reason}); a failed unit is never silently accepted"
        add_checkpoint(unit, "escalated", unit["next_step"])
        self.store.save_unit(unit)
        self.log.write("unit_escalated", unit_id=unit["id"], reason=reason)
        return unit

    def _cross_check(self, unit: dict, feedback: str) -> dict:
        workers = [w["name"] for w in self.store.workers() if w["role"] in ("worker", "assembler")]
        pair = workers[:2] if len(workers) >= 2 else workers * 2
        answers = []
        prompt = (f"WISH: {unit['parent_wish']['text']}\nGOAL: {unit['goal']}\n"
                  f"ACCEPTANCE: {'; '.join(unit.get('acceptance', []))}\n"
                  f"PREVIOUS CHECK NOTES: {feedback}\nCROSS-CHECK: answer independently.")
        if unit["kind"] == "assemble":
            parts = unit["inputs"].get("parts", [])
            prompt = "WISH: " + unit["parent_wish"]["text"] + "\nPARTS:\n" + "\n".join(
                f"[{p['id']}] ({p['status']}) {p['goal']}\n{p['output']}" for p in parts)
        for name in pair:
            lock = Lock(self.store.home, unit["id"] + f".crosscheck-{name}", name)
            lock.acquire()
            endpoint = self.endpoint_for(name) if self.endpoint_for else self.endpoint
            try:
                text = endpoint.chat(WORKER_SYSTEM, prompt)
                err = None
            except Exception as exc:  # endpoint failure counts as a failed answer
                text, err = "", f"{type(exc).__name__}: {exc}"
            finally:
                lock.release()
            g = self.grader.grade(unit, text)
            self.scoreboard.record(name, g, unit.get("difficulty", "normal"))
            answers.append({"worker": name, "text": text, "grade": g, "error": err})
        agreement = _similar(answers[0]["text"], answers[1]["text"]) if len(answers) == 2 else 0.0
        both_pass = len(answers) == 2 and all(a["grade"]["passed"] for a in answers)
        agreed = (
            len(answers) == 2
            and answers_agree(answers[0]["text"], answers[1]["text"], self.agree_threshold)
        )
        unit["attempts"] = unit.get("attempts", 0) + 1
        unit["cross_check"] = {
            "workers": [a["worker"] for a in answers],
            "grades": [{"worker": a["worker"], "score": a["grade"]["score"], "passed": a["grade"]["passed"]}
                       for a in answers],
            "agreement": round(agreement, 3),
            "numbers_match": len(answers) == 2 and _numbers(answers[0]["text"]) == _numbers(answers[1]["text"]),
            "claims_match": len(answers) == 2 and _claims(answers[0]["text"]) == _claims(answers[1]["text"]),
            "passed": both_pass and agreed,
        }
        add_checkpoint(unit, "cross_checked",
                       f"two workers: both passed={both_pass}, agreement={agreement:.2f}")
        if unit["cross_check"]["passed"]:
            best = max(answers, key=lambda a: a["grade"]["score"])
            best_endpoint = self.endpoint_for(best["worker"]) if self.endpoint_for else self.endpoint
            unit["outputs"] = {"text": best["text"], "by": best["worker"], "endpoint": best_endpoint.name,
                               "cross_checked_by": [a["worker"] for a in answers]}
            unit["verification"] = best["grade"]
            unit["status"] = "assembled" if unit["kind"] == "assemble" else "verified"
            unit["next_step"] = "assemble (after all parts pass)"
            self.store.save_unit(unit)
            self.log.write("cross_check_passed", unit_id=unit["id"], workers=unit["cross_check"]["workers"])
            return unit
        self.store.save_unit(unit)
        self.log.write("cross_check_failed", unit_id=unit["id"], agreement=round(agreement, 3))
        return self._escalate(unit, "cross-check by two workers did not pass")
