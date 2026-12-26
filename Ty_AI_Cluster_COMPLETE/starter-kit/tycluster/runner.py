"""The main loop: recover, assign, work, grade, assemble, report.

Runs until the wish is finished, waiting for Ty, or stopped. There is no
deadline: Slow mode simply does one unit at a time until everything is done,
because correctness beats speed.

Merging rule: results are merged only after every part has passed grading (or
was approved/rejected by Ty). A part that was escalated to Ty ("held") blocks
the merge; the report lists it as open instead.
"""
from __future__ import annotations

from pathlib import Path

from .approval import ApprovalGate
from .endpoints import resolve_worker_endpoint
from .resources import compact
from .scheduler import Scheduler
from .scoreboard import Scoreboard
from .verifier import Verifier
from .worker import Worker


class Runner:
    def __init__(self, store, log, worker_endpoint, checker_endpoint=None, max_parallel: int | None = 1, measured: dict | None = None, worker_endpoints: dict | None = None):
        self.store = store
        self.log = log
        from .resources import current_plan
        self.measured = measured  # tests can inject a simulated measurement
        registered = len([w for w in store.workers() if w["role"] in ("worker", "assembler")])
        self.resource_plan = current_plan(store.home, registered, measured)
        if max_parallel is None:  # auto: follow the resource plan
            w = self.resource_plan["effective"]["workers"]
            max_parallel = 0 if self.resource_plan["effective"]["deferred"] else max(1, w)
        self.scheduler = Scheduler(store, log, max_parallel=max_parallel)
        self.worker_endpoint = worker_endpoint
        self.worker_endpoints = worker_endpoints or {}
        checker_name = "omega-checker"
        self.checker_endpoint = checker_endpoint or resolve_worker_endpoint(
            store, checker_name, worker_endpoint, self.worker_endpoints
        )
        self.verifier = Verifier(
            store, log, self.checker_endpoint, endpoint_for=self.endpoint_for
        )
        self.gate = ApprovalGate(store, log)

    def endpoint_for(self, worker_name: str):
        """Each worker uses its recorded endpoint; mock/shared fallback stays available."""
        return resolve_worker_endpoint(
            self.store, worker_name, self.worker_endpoint, self.worker_endpoints
        )

    def run(self, wish_id: str, max_steps: int = 500) -> dict:
        """Process units until nothing more can run. max_steps is only a loop guard
        against bugs; it is not a time limit."""
        from .resources import compact
        recovered = self.scheduler.recover()
        self.log.write("resource_plan", wish_id=wish_id, max_parallel=self.scheduler.max_parallel,
                       **compact(self.resource_plan))
        steps = 0
        while steps < max_steps:
            steps += 1
            if self.store.stop_requested():
                self.log.write("run_paused", wish_id=wish_id, reason="control/STOP exists")
                break
            if self.scheduler.max_parallel == 0:
                self.log.write("run_deferred", wish_id=wish_id, reason="resource plan deferred new work")
                break
            # 1. Grade anything that was returned.
            returned = self.store.units(wish_id, status="returned")
            if returned:
                self.verifier.verify_unit(returned[0]["id"])
                continue
            # 2. Hold assemblies whose parts were escalated (never merge failed units).
            if self.scheduler.block_unmergeable_assemblies():
                continue
            # 3. Assign and run the next ready unit.
            assignment = self.scheduler.assign_next(wish_id)
            if assignment:
                unit, worker_name = assignment
                name = worker_name or "alpha-1"
                Worker(self.store, self.log, self.endpoint_for(name), name,
                       resource_summary=compact(self.resource_plan),
                       checker_endpoint=self.checker_endpoint).run_unit(unit["id"])
                continue
            break  # nothing left that can run now
        from .improvement import Standards
        Standards(self.store.home).ratchet(self.log)
        self.write_report(wish_id)
        summary = self.summary(wish_id)
        summary["recovered"] = recovered
        summary["resources"] = compact(self.resource_plan)
        summary["max_parallel"] = self.scheduler.max_parallel
        return summary

    def summary(self, wish_id: str) -> dict:
        counts: dict[str, int] = {}
        for u in self.store.units(wish_id):
            counts[u["status"]] = counts.get(u["status"], 0) + 1
        return {"wish_id": wish_id, "status_counts": counts,
                "pending_approvals": [a["id"] for a in self.gate.list(pending_only=True)
                                      if a["wish_id"] == wish_id]}

    def write_report(self, wish_id: str) -> Path:
        """Write a plain Markdown report: passed parts, plus everything still open."""
        wish = self.store.load_wish(wish_id)
        units = self.store.units(wish_id)
        lines = [f"# Result for wish {wish_id}", "", f"> {wish['text']}", ""]
        assembled = [u for u in units if u["kind"] == "assemble"]
        parts = [u for u in units if u["kind"] != "assemble"]
        held = [u for u in parts if u["status"] == "held"]
        if assembled and assembled[0]["status"] == "assembled":
            lines += ["## Assembled answer (all merged parts passed grading)", "",
                      (assembled[0].get("outputs") or {}).get("text", ""), ""]
        elif held:
            lines += ["## Not merged", "",
                      "Some parts did not pass grading and were escalated to Ty, so nothing was merged:", ""]
            lines += [f"- {u['id']}: {u['goal']}" for u in held] + [""]
        lines += ["## Parts and grades", ""]
        for u in parts:
            v = u.get("verification") or {}
            score = v.get("score", "-")
            lines.append(f"- {u['id']} [{u['status']}] grade {score} (attempts {u.get('attempts', 0)}) {u['goal']}")
        open_units = [u for u in units if u["status"] not in ("verified", "assembled")]
        lines += ["", "## Open items", ""]
        if open_units:
            for u in open_units:
                lines.append(f"- {u['id']} is {u['status']}: {u['next_step']}")
        else:
            lines.append("- none")
        for a in self.gate.list(pending_only=True):
            if a["wish_id"] == wish_id:
                lines.append(f"- approval {a['id']} for {a['unit_id']} is waiting for Ty (risk: {a['risk']})")
        lines += ["", "## Scoreboard", "", Scoreboard(self.store.home).table(), ""]
        lines += ["Labels: verified = passed its grade (threshold met, all safety checks passed); "
                  "held = escalated to Ty; awaiting_approval = waiting for Ty. "
                  "Grading greatly reduces errors but cannot guarantee perfection."]
        path = self.store.home / "results" / f"{wish_id}-result.md"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.log.write("report_written", wish_id=wish_id, path=str(path))
        return path
