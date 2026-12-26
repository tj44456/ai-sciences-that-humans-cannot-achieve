"""Scheduler / dispatcher: split a wish into work units, queue them, assign workers.

Patterns borrowed:
  * Folding@home: a big problem is split into small independent work units.
  * Slurm: a head-node scheduler queues jobs and assigns them to compute nodes.
  * Multi-endpoint serving: each unit goes to a suitable worker/model endpoint.

Parallelism: max_parallel is 1 (Slow mode) by default. With auto_sizing on, the resource
planner (resources.py) raises it only when measured resources allow; on tysbox today that is 1-2.
There are no time limits; correctness beats speed.
"""
from __future__ import annotations

import re

from .approval import detect_risk
from .locks import lock_is_stale, move_stale_lock
from .schema import IN_PROGRESS, SETTLED, add_checkpoint, new_id, new_unit, utc_now
from .scoreboard import Scoreboard

BULLET = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+(.*\S)\s*$")


def split_wish(text: str, max_units: int = 6) -> list[str]:
    """Rule-based planner (the "decode" stage): turn a wish into a few small goals.

    1. If the wish has bullet or numbered lines, each becomes a unit.
    2. Otherwise split on ";", then on sentences.
    3. If there is still only one part but the wish lists items with commas or
       "and", split those items into units.
    A model-based planner can replace this later (see README).
    """
    lines = [m.group(1) for m in (BULLET.match(l) for l in text.splitlines()) if m]
    if len(lines) >= 2:
        parts = lines
    else:
        parts = [p.strip() for p in re.split(r";|\n+", text) if p.strip()]
        if len(parts) == 1:
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", parts[0]) if s.strip()]
            parts = sentences if len(sentences) >= 2 else parts
        if len(parts) == 1:
            base = parts[0]
            m = re.search(r"\b(?:with|including|covering)\b(.+)$", base, re.I)
            tail = m.group(1) if m else base
            items = [i.strip(" .,") for i in re.split(r",\s*(?:and\s+)?|\s+and\s+", tail) if i.strip(" .,")]
            if len(items) >= 2:
                parts = [f"{base.rstrip('.')} -- part: {i}" for i in items]
    parts = parts[:max_units]
    return parts or [text.strip()]


class Scheduler:
    def __init__(self, store, log, max_parallel: int = 1):
        if type(max_parallel) is not int or max_parallel < 0:
            raise ValueError("max_parallel must be a whole number >= 0 (0 = deferred)")
        self.store = store
        self.log = log
        self.max_parallel = max_parallel
        self.scoreboard = Scoreboard(store.home)

    # ---- planning --------------------------------------------------------
    def submit_wish(self, text: str) -> dict:
        wish = {"id": new_id("W"), "text": text, "created_at": utc_now(), "status": "planned"}
        self.store.save_wish(wish)
        from .planner import plan_wish
        plan = plan_wish(text)
        task_ids = []
        for item in plan["units"]:
            g = item["goal"]
            unit = new_unit(wish["id"], text, goal=g, role="worker", kind="task",
                            acceptance=item["acceptance"],
                            risk=detect_risk(g),
                            difficulty="easy" if len(g) < 60 else "normal")
            self.store.save_unit(unit)
            task_ids.append(unit["id"])
        assemble = new_unit(wish["id"], text, goal="Combine the parts that passed grading into one answer for Ty.",
                            role="assembler", kind="assemble", depends_on=task_ids,
                            acceptance=["uses every part that passed", "lists open items"])
        self.store.save_unit(assemble)
        wish["units"] = task_ids + [assemble["id"]]
        self.store.save_wish(wish)
        self.log.write("wish_submitted", wish_id=wish["id"], units=len(task_ids), assemble=assemble["id"])
        return wish

    # ---- crash-safe resume ----------------------------------------------
    def recover(self) -> list[str]:
        """Put units that were in progress when a worker died back to "ready".

        Checkpoints are kept, so the next worker can continue instead of starting over.
        """
        recovered = []
        for unit in self.store.units():
            if unit["status"] not in IN_PROGRESS:
                continue
            lock = self.store.home / "locks" / f"{unit['id']}.lock"
            if lock.exists() and not lock_is_stale(lock):
                continue  # a live worker still holds it
            if lock.exists():
                move_stale_lock(lock)
            unit["status"] = "ready"
            unit["assigned_worker"] = None
            unit["next_step"] = "dispatch (resumed after interruption)"
            add_checkpoint(unit, "recovered", "previous worker stopped; resuming from saved checkpoints")
            self.store.save_unit(unit)
            self.log.write("unit_recovered", unit_id=unit["id"])
            recovered.append(unit["id"])
        return recovered

    # ---- readiness and assignment ---------------------------------------
    def _deps_settled(self, unit: dict, by_id: dict) -> bool:
        return all(by_id.get(d, {}).get("status") in SETTLED for d in unit.get("depends_on", []))

    def block_unmergeable_assemblies(self) -> list[str]:
        """Merging rule: if any part was escalated to Ty (held), the assembly is held too.

        Results are only merged after all their units have passed.
        """
        blocked = []
        units = self.store.units()
        by_id = {u["id"]: u for u in units}
        for u in units:
            if u["kind"] != "assemble" or u["status"] != "ready":
                continue
            held = [d for d in u.get("depends_on", []) if by_id.get(d, {}).get("status") == "held"]
            if held:
                u["status"] = "held"
                u["next_step"] = f"escalated to Ty: parts did not pass grading: {held}; nothing merged"
                add_checkpoint(u, "merge_blocked", u["next_step"])
                self.store.save_unit(u)
                self.log.write("merge_blocked", unit_id=u["id"], held_parts=held)
                blocked.append(u["id"])
        return blocked

    def ready_units(self, wish_id: str | None = None) -> list[dict]:
        units = self.store.units(wish_id)
        by_id = {u["id"]: u for u in self.store.units()}
        ready = []
        for u in units:
            if u["status"] != "ready" or not self._deps_settled(u, by_id):
                continue
            if str(u.get("id", "")).startswith("SCI-") or "evidence_status" in u:
                from .science import can_start
                ok, reason = can_start(u)
                if not ok:
                    u["status"] = "awaiting_approval"
                    u["next_step"] = reason or "awaiting approval"
                    self.store.save_unit(u)
                    self.log.write("unit_blocked_can_start", unit_id=u["id"], reason=u["next_step"])
                    continue
            ready.append(u)
        # Easy units first, so a weak worker can be given easier work.
        ready.sort(key=lambda u: (u.get("difficulty") != "easy", u.get("created_at", "")))
        return ready

    def in_flight(self) -> int:
        return sum(1 for u in self.store.units() if u["status"] in IN_PROGRESS)

    def choose_worker(self, unit: dict) -> str | None:
        """Pick a worker using retries, redundancy and the scoreboard.

        * attempt 2 retry (after two failures): prefer a worker not tried yet.
        * otherwise prefer the worker with the best pass rate (unrated = neutral 0.75).
        * weak workers (pass rate < 50% after 3+ grades) are skipped for normal/hard
          units while a stronger worker exists, so they get fewer or easier units.
        """
        workers = [w["name"] for w in self.store.workers() if w["role"] in ("worker", "assembler")]
        if not workers:
            return None
        attempts = unit.get("attempts", 0)
        if attempts >= 2:
            fresh = [w for w in workers if w not in unit.get("tried_workers", [])]
            if fresh:
                workers = fresh
        elif attempts == 1 and unit.get("tried_workers"):
            same = [w for w in unit["tried_workers"] if w in workers]
            if same:
                return same[-1]  # retry the same worker with feedback

        def rate(w: str) -> float:
            r = self.scoreboard.stats(w).get("pass_rate")
            return 0.75 if r is None else r

        if unit.get("difficulty", "normal") != "easy":
            strong = [w for w in workers if not self.scoreboard.is_weak(w)]
            if strong:
                workers = strong
        return sorted(workers, key=lambda w: -rate(w))[0]

    def assign_next(self, wish_id: str | None = None) -> tuple[dict, str] | None:
        """Fetch the next ready unit and assign it, respecting the parallel limit."""
        if self.store.stop_requested():
            self.log.write("stopped_by_control_file")
            return None
        if self.in_flight() >= self.max_parallel:
            return None
        ready = self.ready_units(wish_id)
        if not ready:
            # Weak workers may still take easy units; if only hard units remain and all
            # workers are weak, fall through to the best available worker.
            return None
        unit = ready[0]
        worker = self.choose_worker(unit)
        unit["status"] = "assigned"
        unit["assigned_worker"] = worker
        unit["next_step"] = "execute"
        self.store.save_unit(unit)
        self.log.write("unit_assigned", unit_id=unit["id"], worker=worker)
        return unit, worker

    def next_scientist_step(self, state: dict | None = None) -> dict:
        """Optional software-only scientist loop. Default assign_next is unchanged."""
        from .clawstage_scientists import advance_loop
        return advance_loop(state)
