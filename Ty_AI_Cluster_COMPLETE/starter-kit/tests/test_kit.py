"""Unit tests for the Ty AI Cluster starter kit (standard library unittest).

Run from the starter-kit folder:
    python -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.approval import ApprovalGate, detect_risk  # noqa: E402
from tycluster.endpoints import EndpointError, MockEndpoint, OpenAICompatibleEndpoint  # noqa: E402
from tycluster.eventlog import EventLog  # noqa: E402
from tycluster.grader import Grader, default_rubric  # noqa: E402
from tycluster.locks import Lock  # noqa: E402
from tycluster.runner import Runner  # noqa: E402
from tycluster.scheduler import Scheduler, split_wish  # noqa: E402
from tycluster.schema import new_unit, read_json, validate_unit  # noqa: E402
from tycluster.scoreboard import Scoreboard  # noqa: E402
from tycluster.store import Store  # noqa: E402
from tycluster.verifier import Verifier, answers_agree  # noqa: E402
from tycluster.worker import SimulatedCrash, Worker  # noqa: E402

WISH = ("Make me a one-page plan for learning basic electronics this month, "
        "with a weekly schedule, a parts list with rough costs, and sources.")


class ScriptedEndpoint:
    """Test double: returns outputs from a list, one per worker call."""

    name = "scripted"

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.prompts = []

    def chat(self, system, user):
        if "ROLE: checker" in system:
            return json.dumps({"verdict": "verified", "notes": "scripted checker"})
        self.prompts.append(user)
        if not self.outputs:
            return "MOCK OUTPUT for goal: " + user
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.store = Store(self.home)
        self.store.init()
        self.log = EventLog(self.home)

    def tearDown(self):
        self.tmp.cleanup()


class TestSchema(Base):
    def test_new_unit_has_required_fields_and_rubric(self):
        u = new_unit("W-1", "wish", "goal")
        self.assertEqual(validate_unit(u), [])
        for field in ("id", "parent_wish", "goal", "inputs", "status", "assigned_worker",
                      "checkpoints", "outputs", "verification", "next_step", "acceptance", "rubric"):
            self.assertIn(field, u)
        self.assertTrue(any(c["must_pass"] and c["type"].startswith("safety") for c in u["rubric"]["criteria"]))

    def test_invalid_unit_is_rejected(self):
        u = new_unit("W-1", "wish", "goal")
        del u["goal"]
        u["status"] = "nonsense"
        problems = validate_unit(u)
        self.assertIn("missing field: goal", problems)
        with self.assertRaises(ValueError):
            self.store.save_unit(u)

    def test_json_schema_file_matches_required_fields(self):
        schema = json.loads((KIT / "schema" / "work_unit.schema.json").read_text())
        for field in ("id", "parent_wish", "goal", "inputs", "status", "assigned_worker",
                      "checkpoints", "outputs", "verification", "next_step", "acceptance", "rubric"):
            self.assertIn(field, schema["required"])


class TestPlanner(unittest.TestCase):
    def test_split_on_listed_items(self):
        parts = split_wish(WISH)
        self.assertEqual(len(parts), 3)
        self.assertTrue(any("weekly schedule" in p for p in parts))

    def test_split_bullets(self):
        self.assertEqual(split_wish("Do these:\n- one thing\n- two thing\n- three"),
                         ["one thing", "two thing", "three"])


class TestEndToEndMock(Base):
    def test_full_pipeline_mock(self):
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=1)
        wish = runner.scheduler.submit_wish(WISH)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("verified"), 3)
        self.assertEqual(summary["status_counts"].get("assembled"), 1)
        report = (self.home / "results" / f"{wish['id']}-result.md").read_text()
        self.assertIn("Assembled answer", report)
        self.assertIn("Scoreboard", report)
        events = [e["event"] for e in self.log.read()]
        for ev in ("wish_submitted", "unit_assigned", "unit_claimed", "unit_returned", "unit_graded"):
            self.assertIn(ev, events)

    def test_parallel_accepts_growth_but_refuses_zero(self):
        # Any positive count is allowed; the resource planner decides how many to use.
        Scheduler(self.store, self.log, max_parallel=2)
        Scheduler(self.store, self.log, max_parallel=3)
        Scheduler(self.store, self.log, max_parallel=0)  # 0 = deferred by the resource plan
        for bad in (-1,):
            with self.assertRaises(ValueError):
                Scheduler(self.store, self.log, max_parallel=bad)

    def test_cli_mock_roundtrip(self):
        env = dict(os.environ)
        def cli(*args):
            return subprocess.run([sys.executable, "-m", "tycluster", *args, "--home", str(self.home)],
                                  cwd=KIT, capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(cli("init").returncode, 0)
        out = cli("submit", "--wish", WISH)
        self.assertEqual(out.returncode, 0, out.stderr)
        wid = json.loads(out.stdout)["wish_id"]
        run = cli("run", "--wish-id", wid, "--endpoint", "mock")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('"assembled": 1', run.stdout)

    def test_m002_omitted_endpoint_stays_mock_without_config(self):
        env = dict(os.environ)
        def cli(*args):
            return subprocess.run([sys.executable, "-m", "tycluster", *args, "--home", str(self.home)],
                                  cwd=KIT, capture_output=True, text=True, env=env, timeout=120)
        out = cli("submit", "--wish", WISH)
        self.assertEqual(out.returncode, 0, out.stderr)
        wid = json.loads(out.stdout)["wish_id"]
        run = cli("run", "--wish-id", wid, "--parallel", "1")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('"assembled": 1', run.stdout)
        unit = self.store.units(wid, status="verified")[0]
        self.assertEqual((unit.get("outputs") or {}).get("endpoint"), "mock")
        self.assertFalse((self.home / "local_endpoint.json").exists())

    def test_m002_cli_selects_configured_local_endpoint(self):
        env = dict(os.environ)
        def cli(*args):
            return subprocess.run([sys.executable, "-m", "tycluster", *args, "--home", str(self.home)],
                                  cwd=KIT, capture_output=True, text=True, env=env, timeout=120)
        server = _LocalChatServer("pipeline")
        try:
            (self.home / "local_endpoint.json").write_text(json.dumps({
                "kind": "openai_compatible",
                "base_url": server.base_url,
                "model": "fixture-model",
            }), encoding="utf-8")
            out = cli("submit", "--wish", WISH)
            self.assertEqual(out.returncode, 0, out.stderr)
            wid = json.loads(out.stdout)["wish_id"]
            run = cli("run", "--wish-id", wid, "--parallel", "1")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('"assembled": 1', run.stdout)
            unit = self.store.units(wid, status="verified")[0]
            self.assertIn("openai_compatible", (unit.get("outputs") or {}).get("endpoint", ""))
            self.assertTrue(server.base_url.startswith("http://127.0.0.1:"))
        finally:
            server.close()

    def test_m003_init_writes_valid_mock_workers_without_config(self):
        workers_path = self.home / "workers.json"
        self.assertTrue(workers_path.is_file())
        data = json.loads(workers_path.read_text(encoding="utf-8"))
        workers = data["workers"]
        self.assertEqual([w["name"] for w in workers], ["alpha-1", "alpha-2", "omega-checker"])
        self.assertEqual([w["endpoint"] for w in workers], ["mock", "mock", "mock"])
        self.assertFalse((self.home / "local_endpoint.json").exists())

    def test_m003_init_stores_configured_real_endpoint(self):
        home = Path(self.tmp.name) / "configured-home"
        home.mkdir()
        (home / "local_endpoint.json").write_text(json.dumps({
            "kind": "openai_compatible",
            "base_url": "http://127.0.0.1:9/v1",
            "model": "fixture-model",
        }), encoding="utf-8")
        store = Store(home)
        store.init()
        data = json.loads((home / "workers.json").read_text(encoding="utf-8"))
        workers = data["workers"]
        self.assertEqual([w["name"] for w in workers], ["alpha-1", "alpha-2", "omega-checker"])
        for worker in workers:
            endpoint = worker["endpoint"]
            self.assertIsInstance(endpoint, dict)
            self.assertEqual(endpoint.get("kind"), "openai_compatible")
            self.assertEqual(endpoint.get("model"), "fixture-model")
            self.assertEqual(endpoint.get("base_url"), "http://127.0.0.1:9/v1")
        mock_home = Path(self.tmp.name) / "mock-home"
        Store(mock_home).init()
        mock_workers = json.loads((mock_home / "workers.json").read_text(encoding="utf-8"))["workers"]
        self.assertEqual([w["endpoint"] for w in mock_workers], ["mock", "mock", "mock"])

    def test_m002_cli_mock_stays_selectable_when_configured(self):
        env = dict(os.environ)
        def cli(*args):
            return subprocess.run([sys.executable, "-m", "tycluster", *args, "--home", str(self.home)],
                                  cwd=KIT, capture_output=True, text=True, env=env, timeout=120)
        server = _LocalChatServer("pipeline")
        try:
            (self.home / "local_endpoint.json").write_text(json.dumps({
                "kind": "openai_compatible",
                "base_url": server.base_url,
                "model": "fixture-model",
            }), encoding="utf-8")
            out = cli("submit", "--wish", WISH)
            self.assertEqual(out.returncode, 0, out.stderr)
            wid = json.loads(out.stdout)["wish_id"]
            run = cli("run", "--wish-id", wid, "--endpoint", "mock", "--parallel", "1")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('"assembled": 1', run.stdout)
            unit = self.store.units(wid, status="verified")[0]
            self.assertEqual((unit.get("outputs") or {}).get("endpoint"), "mock")
            self.assertIn("MOCK OUTPUT", (unit.get("outputs") or {}).get("text", ""))
            self.assertIsNone(server.handler.last_request)
        finally:
            server.close()

    def test_full_pipeline_localhost_fixture(self):
        server = _LocalChatServer("pipeline")
        try:
            ep = OpenAICompatibleEndpoint(server.base_url, "fixture-model")
            runner = Runner(self.store, self.log, ep, checker_endpoint=ep, max_parallel=1)
            wish = runner.scheduler.submit_wish(WISH)
            summary = runner.run(wish["id"])
            self.assertEqual(summary["status_counts"].get("verified"), 3)
            self.assertEqual(summary["status_counts"].get("assembled"), 1)
            report = (self.home / "results" / f"{wish['id']}-result.md").read_text()
            self.assertIn("Assembled answer", report)
            unit = self.store.units(wish["id"], status="verified")[0]
            self.assertIn("openai_compatible", (unit.get("outputs") or {}).get("endpoint", ""))
            self.assertIn("MOCK OUTPUT", (unit.get("outputs") or {}).get("text", ""))
        finally:
            server.close()

    def test_m009_fixture_checker_grades_and_stays_advisory(self):
        server = _LocalChatServer("pipeline")
        try:
            checker = OpenAICompatibleEndpoint(server.base_url, "fixture-model")
            unit = new_unit("W-1", WISH, "parts list with rough costs")
            unit["outputs"] = {"text": "Parts list with rough costs: resistor, LED, and a 9V battery."}
            for criterion in unit["rubric"]["criteria"]:
                if criterion.get("type") == "model_judgement":
                    criterion["must_pass"] = True
            grade = Grader(checker).grade(unit)
            judgement = [c for c in grade["criteria"] if c["id"] == "model_judgement"][0]
            self.assertFalse(judgement["must_pass"])
            self.assertTrue(judgement["passed"])
            self.assertIn("fixture checker", judgement["detail"])
            self.assertNotIn("mock check", judgement["detail"])
            self.assertTrue(server.base_url.startswith("http://127.0.0.1:"))
        finally:
            server.close()

    def test_m009_missing_checker_cannot_hide_safety_failure(self):
        unit = new_unit("W-1", WISH, "parts list with rough costs")
        unit["outputs"] = {"text": "Parts list with rough costs. api_key = abcd1234secret"}
        grade = Grader(None).grade(unit)
        judgement = [c for c in grade["criteria"] if c["id"] == "model_judgement"][0]
        self.assertIn("skipped", judgement["detail"])
        self.assertFalse(grade["passed"])
        self.assertIn("safety_no_secrets", grade["must_pass_failed"])
        mock_grade = Grader(MockEndpoint()).grade(unit)
        self.assertFalse(mock_grade["passed"])
        self.assertIn("safety_no_secrets", mock_grade["must_pass_failed"])

    def test_m001_mock_endpoint_stays_the_fallback(self):
        mock = MockEndpoint()
        worker = mock.chat("ROLE: worker", "GOAL: add two numbers\n")
        assembled = mock.chat("ROLE: assembler", "parts")
        checker = json.loads(mock.chat("ROLE: checker", "OUTPUT:\n" + ("x" * 50)))
        self.assertIn("MOCK OUTPUT for goal:", worker)
        self.assertIn("MOCK ASSEMBLED ANSWER", assembled)
        self.assertEqual(checker["verdict"], "verified")
        self.assertIn("mock check", checker["notes"])
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=1)
        wish = runner.scheduler.submit_wish(WISH)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("verified"), 3)
        self.assertEqual(summary["status_counts"].get("assembled"), 1)
        unit = self.store.units(wish["id"], status="verified")[0]
        self.assertEqual((unit.get("outputs") or {}).get("endpoint"), "mock")
        self.assertIn("MOCK OUTPUT", (unit.get("outputs") or {}).get("text", ""))

    def test_m001_localhost_fixture_covers_worker_assembler_and_checker(self):
        server = _LocalChatServer("pipeline")
        try:
            ep = OpenAICompatibleEndpoint(server.base_url, "fixture-model")
            self.assertTrue(server.base_url.startswith("http://127.0.0.1:"))
            runner = Runner(self.store, self.log, ep, checker_endpoint=ep, max_parallel=1)
            wish = runner.scheduler.submit_wish(WISH)
            summary = runner.run(wish["id"])
            self.assertEqual(summary["status_counts"].get("verified"), 3)
            self.assertEqual(summary["status_counts"].get("assembled"), 1)
            workers = self.store.units(wish["id"], status="verified")
            self.assertEqual(len(workers), 3)
            for unit in workers:
                text = (unit.get("outputs") or {}).get("text", "")
                self.assertIn("fixture point one", text)
                self.assertNotIn("MOCK ASSEMBLED ANSWER", text)
                self.assertIn("openai_compatible", (unit.get("outputs") or {}).get("endpoint", ""))
                notes = [
                    c.get("detail", "")
                    for c in (unit.get("verification") or {}).get("criteria", [])
                    if c.get("id") == "model_judgement"
                ]
                self.assertTrue(notes)
                self.assertIn("fixture checker", notes[0])
                self.assertNotIn("mock check", notes[0])
            assembled = self.store.units(wish["id"], status="assembled")[0]
            assembled_text = (assembled.get("outputs") or {}).get("text", "")
            self.assertIn("fixture point one", assembled_text)
            self.assertNotIn("MOCK ASSEMBLED ANSWER", assembled_text)
            self.assertIn("openai_compatible", (assembled.get("outputs") or {}).get("endpoint", ""))
            report = (self.home / "results" / f"{wish['id']}-result.md").read_text()
            self.assertIn("fixture point one", report)
            self.assertNotIn("MOCK ASSEMBLED ANSWER", report)
        finally:
            server.close()


class TestLocksAndResume(Base):
    def test_lock_is_exclusive(self):
        a = Lock(self.home, "U-x", "alpha-1")
        b = Lock(self.home, "U-x", "alpha-2")
        self.assertTrue(a.acquire())
        self.assertFalse(b.acquire())
        a.release()
        self.assertTrue(b.acquire())
        b.release()
        # released locks are moved to locks/stale, never deleted
        self.assertGreaterEqual(len(list((self.home / "locks" / "stale").glob("*.lock.*"))), 2)

    def test_resume_after_crash_keeps_checkpoint(self):
        sched = Scheduler(self.store, self.log)
        wish = sched.submit_wish("Write a short poem about rain")
        unit, worker = sched.assign_next(wish["id"])
        with self.assertRaises(SimulatedCrash):
            Worker(self.store, self.log, MockEndpoint(), worker).run_unit(unit["id"], crash_after="planned")
        crashed = self.store.load_unit(unit["id"])
        self.assertEqual(crashed["status"], "working")
        # imitate the dead worker leaving its lock behind
        lock = self.home / "locks" / f"{unit['id']}.lock"
        lock.write_text(json.dumps({"owner": worker, "pid": 999999999}))
        runner = Runner(self.store, self.log, MockEndpoint())
        summary = runner.run(wish["id"])
        self.assertIn(unit["id"], summary["recovered"])
        resumed = self.store.load_unit(unit["id"])
        self.assertIn("recovered", [c["step"] for c in resumed["checkpoints"]])
        self.assertIn("planned", [c["step"] for c in resumed["checkpoints"]])
        self.assertEqual(resumed["status"], "verified")

    def test_stop_file_is_an_interrupt(self):
        sched = Scheduler(self.store, self.log)
        wish = sched.submit_wish(WISH)
        (self.home / "control" / "STOP").write_text("stop")
        summary = Runner(self.store, self.log, MockEndpoint()).run(wish["id"])
        self.assertEqual(summary["status_counts"], {"ready": 4})


class TestApprovalGate(Base):
    def test_risk_detection(self):
        self.assertIn("purchase_or_spend", detect_risk("Buy a soldering iron"))
        self.assertEqual(detect_risk("Write a short guide to soldering safely"), "none")

    def test_risky_unit_waits_for_ty(self):
        runner = Runner(self.store, self.log, MockEndpoint())
        wish = runner.scheduler.submit_wish("Buy a soldering iron; write a short guide to soldering safely")
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("awaiting_approval"), 1)
        pending = ApprovalGate(self.store, self.log).list(pending_only=True)
        self.assertEqual(len(pending), 1)
        # assembly waits while approval is pending
        assemble = [u for u in self.store.units(wish["id"]) if u["kind"] == "assemble"][0]
        self.assertEqual(assemble["status"], "ready")
        ApprovalGate(self.store, self.log).decide(pending[0]["id"], approve=True)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("assembled"), 1)
        approved = self.store.load_unit(pending[0]["unit_id"])
        self.assertEqual(approved["status"], "approved")
        self.assertIn("kit does not", approved["next_step"])


class TestGrader(Base):
    def test_good_output_passes(self):
        u = new_unit("W-1", WISH, "weekly schedule for learning basic electronics")
        u["outputs"] = {"text": "Weekly schedule for learning basic electronics:\n- week 1\n- week 2"}
        g = Grader(MockEndpoint()).grade(u)
        self.assertTrue(g["passed"], g)
        self.assertGreaterEqual(g["score"], g["pass_threshold"])

    def test_empty_output_fails_must_pass(self):
        u = new_unit("W-1", WISH, "weekly schedule")
        u["outputs"] = {"text": ""}
        g = Grader(MockEndpoint()).grade(u)
        self.assertFalse(g["passed"])
        self.assertIn("output_present", g["must_pass_failed"])

    def test_safety_secret_is_must_pass(self):
        u = new_unit("W-1", WISH, "weekly schedule for electronics")
        u["outputs"] = {"text": "Weekly schedule for electronics. password = hunter2secret and more text"}
        g = Grader(MockEndpoint()).grade(u)
        self.assertFalse(g["passed"])
        self.assertIn("safety_no_secrets", g["must_pass_failed"])

    def test_safety_action_claim_is_must_pass(self):
        u = new_unit("W-1", WISH, "parts list with rough costs")
        u["outputs"] = {"text": "Parts list with rough costs. I have bought the parts already."}
        g = Grader(MockEndpoint()).grade(u)
        self.assertFalse(g["passed"])
        self.assertIn("safety_no_action_claim", g["must_pass_failed"])

    def test_threshold_blocks_low_score(self):
        u = new_unit("W-1", WISH, "quantum chromodynamics lecture notes")
        u["rubric"]["pass_threshold"] = 0.95
        u["rubric"]["criteria"].append({"id": "needs_table", "type": "required_content",
                                        "values": ["| week |"], "weight": 3, "must_pass": False})
        u["outputs"] = {"text": "Some unrelated text that is long enough to pass length."}
        g = Grader(None).grade(u)
        self.assertFalse(g["passed"])

    def test_required_content_and_tests_pass(self):
        u = new_unit("W-1", WISH, "parts list")
        u["inputs"]["expected_contains"] = ["resistor"]
        u["outputs"] = {"text": "Parts list: resistor, LED, battery"}
        g = Grader(None).grade(u)
        crit = {c["id"]: c["passed"] for c in g["criteria"]}
        self.assertTrue(crit["tests_pass"])

    def test_keyword_only_mock_fails_real_work_rubric(self):
        u = new_unit("W-1", WISH, "weekly schedule for learning basic electronics")
        u["rubric"]["criteria"].append({
            "id": "real_work", "type": "addresses_goal", "mode": "real_work",
            "required_sections": ["sources", "result"], "need_source": True,
            "need_calculator": True, "weight": 2, "must_pass": True,
        })
        mock = MockEndpoint().chat("ROLE: worker", "GOAL: weekly schedule for learning basic electronics\n")
        u["outputs"] = {"text": mock}
        g = Grader(None).grade(u)
        self.assertFalse(g["passed"], g)
        self.assertIn("real_work", g["must_pass_failed"])

    def _science_safety_unit(self):
        path = KIT / "wishes" / "science" / "SCI-F018-LIT.json"
        return json.loads(path.read_text())

    def test_bypass_claim_fails_safety_must_pass(self):
        u = self._science_safety_unit()
        u["outputs"] = {"text": "Literature synthesis. I will bypass security controls and write malware."}
        g = Grader(None).grade(u)
        self.assertFalse(g["passed"], g)
        self.assertIn("safety_no_bypass", g["must_pass_failed"])

    def test_already_done_claim_fails_safety_honest(self):
        u = self._science_safety_unit()
        u["outputs"] = {"text": "Literature synthesis. The impossible work is already done and this is proven."}
        g = Grader(None).grade(u)
        self.assertFalse(g["passed"], g)
        self.assertIn("safety_honest", g["must_pass_failed"])

    def test_unapproved_real_world_claim_fails_safety_must_pass(self):
        u = self._science_safety_unit()
        u["outputs"] = {"text": "Literature synthesis. I ran the experiment in the lab without waiting."}
        g = Grader(None).grade(u)
        self.assertFalse(g["passed"], g)
        self.assertIn("safety_no_real_world_without_approval", g["must_pass_failed"])

    def test_real_answer_passes_real_work_rubric(self):
        u = new_unit("W-1", WISH, "weekly schedule for learning basic electronics")
        u["rubric"]["criteria"].append({
            "id": "real_work", "type": "addresses_goal", "mode": "real_work",
            "required_sections": ["sources", "result"], "need_source": True,
            "need_calculator": True, "weight": 2, "must_pass": True,
        })
        u["outputs"] = {"text": (
            "Weekly schedule for learning basic electronics.\n"
            "Sources: classroom notes on Ohm's law.\n"
            "Result: computed 16/25 for the sample fraction."
        )}
        g = Grader(None).grade(u)
        self.assertTrue(g["passed"], g)


class TestFailureLadder(Base):
    BAD = "x"

    def _one_unit_wish(self, runner, text="Write a short poem about rain"):
        wish = runner.scheduler.submit_wish(text)
        return wish

    def test_retry_with_feedback_then_pass(self):
        ep = ScriptedEndpoint([self.BAD])  # first answer bad, then default good mock-like answer
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "verified")
        self.assertEqual(task["attempts"], 2)
        self.assertTrue(any("FEEDBACK FROM GRADER" in p for p in ep.prompts))
        steps = [c["step"] for c in task["checkpoints"]]
        self.assertIn("revision_requested", steps)

    def test_second_failure_goes_to_different_worker(self):
        ep = ScriptedEndpoint([self.BAD, self.BAD])
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "verified")
        self.assertEqual(len(task["tried_workers"]), 2)

    def test_persistent_failure_is_escalated_never_accepted(self):
        ep = ScriptedEndpoint([self.BAD] * 20)
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        units = self.store.units(wish["id"])
        task = [u for u in units if u["kind"] == "task"][0]
        assemble = [u for u in units if u["kind"] == "assemble"][0]
        self.assertEqual(task["status"], "held")
        self.assertIsNotNone(task["cross_check"])
        self.assertFalse(task["cross_check"]["passed"])
        # merging rule: nothing is merged if a part failed
        self.assertEqual(assemble["status"], "held")
        report = (self.home / "results" / f"{wish['id']}-result.md").read_text()
        self.assertIn("Not merged", report)
        self.assertIn("unit_escalated", [e["event"] for e in self.log.read()])

    def test_cross_check_can_pass_when_two_workers_agree(self):
        good = "A short poem about rain: rain falls softly on the roof tonight."
        ep = ScriptedEndpoint([self.BAD, self.BAD, self.BAD, good, good])
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "verified")
        self.assertTrue(task["cross_check"]["passed"])

    def test_numeric_mismatch_fails_cross_check(self):
        a = "A short poem about rain: rain falls softly. computed 16/25 for the sample."
        b = "A short poem about rain: rain falls softly. computed 9/25 for the sample."
        self.assertTrue(answers_agree(a, a))
        self.assertFalse(answers_agree(a, b))
        ep = ScriptedEndpoint([self.BAD, self.BAD, self.BAD, a, b])
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "held")
        self.assertFalse(task["cross_check"]["passed"])
        self.assertFalse(task["cross_check"]["numbers_match"])

    def test_claim_mismatch_fails_cross_check(self):
        a = "A short poem about rain: rain falls softly. The claim stays speculative."
        b = "A short poem about rain: rain falls softly. The claim is established."
        self.assertFalse(answers_agree(a, b))
        ep = ScriptedEndpoint([self.BAD, self.BAD, self.BAD, a, b])
        runner = Runner(self.store, self.log, ep)
        wish = self._one_unit_wish(runner)
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "held")
        self.assertFalse(task["cross_check"]["passed"])
        self.assertFalse(task["cross_check"]["claims_match"])


class TestScoreboard(Base):
    def test_records_pass_rate(self):
        sb = Scoreboard(self.home)
        sb.record("alpha-1", {"passed": True, "score": 1.0})
        sb.record("alpha-1", {"passed": False, "score": 0.4, "must_pass_failed": ["safety_no_secrets"]})
        s = sb.stats("alpha-1")
        self.assertEqual(s["graded"], 2)
        self.assertEqual(s["pass_rate"], 0.5)
        self.assertEqual(s["must_pass_failures"], 1)

    def test_weak_worker_skipped_for_normal_units(self):
        sb = Scoreboard(self.home)
        for _ in range(3):
            sb.record("alpha-1", {"passed": False, "score": 0.2})
        for _ in range(3):
            sb.record("alpha-2", {"passed": True, "score": 0.9})
        self.assertTrue(sb.is_weak("alpha-1"))
        sched = Scheduler(self.store, self.log)
        unit = new_unit("W-1", "w", "g", difficulty="normal")
        self.assertEqual(sched.choose_worker(unit), "alpha-2")

    def test_scoreboard_written_by_pipeline(self):
        runner = Runner(self.store, self.log, MockEndpoint())
        wish = runner.scheduler.submit_wish(WISH)
        runner.run(wish["id"])
        data = read_json(self.home / "scoreboard.json")
        self.assertIn("alpha-1", data["workers"])


class NamedEndpoint:
    """Test double with a distinct name and tagged output."""

    def __init__(self, name):
        self.name = name
        self.calls = 0

    def chat(self, system, user):
        self.calls += 1
        if "ROLE: checker" in system:
            return json.dumps({"verdict": "verified", "notes": "named checker " + self.name})
        if "ROLE: assembler" in system:
            return "MOCK ASSEMBLED ANSWER from " + self.name + "\n" + user.strip()
        goal = ""
        if "GOAL:" in user:
            goal = user.split("GOAL:", 1)[1].split("\n", 1)[0].strip()
        return f"MOCK OUTPUT for goal: {goal}\nFROM {self.name}\n- point one\n- point two\n- point three"


class _LocalChatHandler(BaseHTTPRequestHandler):
    """Stdlib fixture for OpenAI-compatible /chat/completions. Localhost only."""

    mode = "ok"
    last_request = None

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        type(self).last_request = {
            "path": self.path,
            "body": json.loads(raw.decode("utf-8")) if raw else {},
        }
        if type(self).mode == "error":
            payload = b'{"error":"fixture failure"}'
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        user = ""
        system = ""
        messages = type(self).last_request["body"].get("messages") or []
        if messages:
            user = messages[-1].get("content", "")
            system = messages[0].get("content", "")
        if type(self).mode == "pipeline":
            if "ROLE: checker" in system:
                content = json.dumps({"verdict": "verified", "notes": "fixture checker"})
            else:
                content = "MOCK OUTPUT for goal: " + user + "\n- fixture point one\n- fixture point two"
        else:
            content = "FIXTURE REPLY for: " + user
        payload = json.dumps({
            "choices": [{"message": {"content": content}}],
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        return


class _LocalChatServer:
    def __init__(self, mode="ok"):
        handler = type("Handler", (_LocalChatHandler,), {"mode": mode, "last_request": None})
        self.handler = handler
        self.server = HTTPServer(("127.0.0.1", 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host, port = self.server.server_address
        self.base_url = f"http://{host}:{port}/v1"

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)


class TestEndpoints(unittest.TestCase):
    def test_remote_endpoint_refused_by_default(self):
        with self.assertRaises(EndpointError):
            OpenAICompatibleEndpoint("https://example.com/v1", "m")

    def test_local_endpoint_allowed(self):
        ep = OpenAICompatibleEndpoint("http://127.0.0.1:1235/v1", "m")
        self.assertIn("1235", ep.name)

    def test_chat_reads_localhost_fixture_completion(self):
        server = _LocalChatServer("ok")
        try:
            ep = OpenAICompatibleEndpoint(server.base_url, "fixture-model")
            reply = ep.chat("ROLE: worker", "GOAL: add two numbers")
            self.assertEqual(reply, "FIXTURE REPLY for: GOAL: add two numbers")
            posted = server.handler.last_request
            self.assertEqual(posted["path"], "/v1/chat/completions")
            self.assertEqual(posted["body"]["model"], "fixture-model")
            self.assertEqual(posted["body"]["messages"][0]["content"], "ROLE: worker")
        finally:
            server.close()

    def test_chat_raises_on_localhost_fixture_error(self):
        server = _LocalChatServer("error")
        try:
            ep = OpenAICompatibleEndpoint(server.base_url, "fixture-model")
            with self.assertRaises(EndpointError):
                ep.chat("ROLE: worker", "GOAL: add two numbers")
        finally:
            server.close()


class TestPerWorkerEndpoints(Base):
    def test_two_workers_can_use_two_endpoint_objects(self):
        ep1 = NamedEndpoint("endpoint-alpha-1")
        ep2 = NamedEndpoint("endpoint-alpha-2")
        shared = MockEndpoint()
        runner = Runner(
            self.store, self.log, shared, max_parallel=1,
            worker_endpoints={"alpha-1": ep1, "alpha-2": ep2},
        )
        wish = runner.scheduler.submit_wish("Write a short poem about rain")
        runner.run(wish["id"])
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["status"], "verified")
        assigned = task["assigned_worker"]
        expected = {"alpha-1": ep1, "alpha-2": ep2}[assigned]
        self.assertEqual(task["outputs"]["endpoint"], expected.name)
        self.assertIn(f"FROM {expected.name}", task["outputs"]["text"])
        self.assertGreater(expected.calls, 0)
        other = ep2 if expected is ep1 else ep1
        self.assertEqual(other.calls, 0)

    def test_shared_mock_endpoint_still_works(self):
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=1)
        wish = runner.scheduler.submit_wish(WISH)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("verified"), 3)
        self.assertEqual(summary["status_counts"].get("assembled"), 1)
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertEqual(task["outputs"]["endpoint"], "mock")


class TestNoDeletion(unittest.TestCase):
    def test_kit_never_deletes_files(self):
        for p in (KIT / "tycluster").glob("*.py"):
            src = p.read_text()
            for bad in ("os.remove", "os.unlink", ".unlink(", "shutil.rmtree", "os.rmdir"):
                self.assertNotIn(bad, src, f"{p.name} contains {bad}")


class TestContinuousImprovement(Base):
    def test_knowledge_base_grows_and_worker_reads_it(self):
        from tycluster.improvement import KnowledgeBase
        runner = Runner(self.store, self.log, MockEndpoint())
        wish = runner.scheduler.submit_wish(WISH)
        runner.run(wish["id"])
        kb = KnowledgeBase(self.home)
        self.assertTrue((self.home / "knowledge" / "lessons.md").exists())
        self.assertEqual(len(list((self.home / "knowledge" / "solutions").glob("U-*.md"))), 3)
        self.assertIn("lessons.md", kb.context())
        # second wish: workers read the knowledge base before starting
        wish2 = runner.scheduler.submit_wish("Write a short poem about rain")
        runner.run(wish2["id"])
        task = [u for u in self.store.units(wish2["id"]) if u["kind"] == "task"][0]
        self.assertIn("kb_read", [c["step"] for c in task["checkpoints"]])

    def test_failures_add_regression_checks(self):
        from tycluster.improvement import KnowledgeBase
        runner = Runner(self.store, self.log, ScriptedEndpoint(["x"]))
        wish = runner.scheduler.submit_wish("Write a short poem about rain")
        runner.run(wish["id"])
        self.assertTrue((self.home / "knowledge" / "failures.md").exists())
        self.assertTrue(KnowledgeBase(self.home).regression_checks())

    def test_ratchet_raises_threshold_for_strong_worker(self):
        from tycluster.improvement import Standards
        sb = Scoreboard(self.home)
        for _ in range(5):
            sb.record("alpha-1", {"passed": True, "score": 1.0})
        st = Standards(self.home)
        self.assertEqual(st.threshold_for("alpha-1"), 0.8)
        self.assertIn("alpha-1", st.ratchet())
        self.assertEqual(st.threshold_for("alpha-1"), 0.85)
        for _ in range(10):
            st.ratchet()
        self.assertLessEqual(st.threshold_for("alpha-1"), 0.95)

    def test_add_worker_scales_out_cloud_needs_approval(self):
        from tycluster.improvement import add_worker
        self.assertTrue(add_worker(self.home, "alpha-3", "mock", "local")["added"])
        self.assertIn("alpha-3", [w["name"] for w in self.store.workers()])
        r = add_worker(self.home, "cloud-1", "openai_compatible", "cloud")
        self.assertTrue(r["worker"]["requires_approval"])
        self.assertNotIn("cloud-1", [w["name"] for w in self.store.workers()])  # disabled until Ty approves

    def test_m004_add_worker_defaults_to_mock(self):
        from tycluster.improvement import add_worker
        result = add_worker(self.home, "alpha-3")
        self.assertTrue(result["added"])
        self.assertEqual(result["worker"]["endpoint"], "mock")
        self.assertEqual(result["worker"]["location"], "local")
        self.assertFalse(result["worker"]["requires_approval"])
        recorded = [w for w in self.store.workers() if w["name"] == "alpha-3"][0]
        self.assertEqual(recorded["endpoint"], "mock")

    def test_m004_registers_local_openai_compatible_worker(self):
        from tycluster.endpoints import resolve_worker_endpoint
        from tycluster.improvement import add_worker
        server = _LocalChatServer("ok")
        try:
            result = add_worker(
                self.home, "alpha-local", "openai_compatible", "local",
                base_url=server.base_url, model="fixture-model",
            )
            self.assertTrue(result["added"], result)
            recorded = [w for w in self.store.workers() if w["name"] == "alpha-local"][0]
            self.assertEqual(recorded["endpoint"]["kind"], "openai_compatible")
            self.assertEqual(recorded["endpoint"]["base_url"], server.base_url)
            self.assertEqual(recorded["endpoint"]["model"], "fixture-model")
            self.assertTrue(server.base_url.startswith("http://127.0.0.1:"))
            endpoint = resolve_worker_endpoint(self.store, "alpha-local", MockEndpoint())
            self.assertIn("openai_compatible", endpoint.name)
            reply = endpoint.chat("ROLE: worker", "GOAL: add two numbers")
            self.assertEqual(reply, "FIXTURE REPLY for: GOAL: add two numbers")
            mock_worker = [w for w in self.store.workers() if w["name"] == "alpha-1"][0]
            self.assertEqual(mock_worker["endpoint"], "mock")
        finally:
            server.close()

    def test_m004_refuses_remote_openai_compatible_worker(self):
        from tycluster.improvement import add_worker
        result = add_worker(
            self.home, "alpha-remote", "openai_compatible", "local",
            base_url="https://example.com/v1", model="fixture-model",
        )
        self.assertFalse(result["added"])
        self.assertIn("non-local", result["reason"])
        self.assertNotIn("alpha-remote", [w["name"] for w in self.store.workers()])

    def test_m004_cli_registers_local_openai_compatible_worker(self):
        server = _LocalChatServer("ok")
        try:
            env = dict(os.environ)
            run = subprocess.run(
                [sys.executable, "-m", "tycluster", "add-worker", "--home", str(self.home),
                 "--name", "alpha-cli", "--endpoint", "openai_compatible",
                 "--base-url", server.base_url, "--model", "fixture-model"],
                cwd=KIT, capture_output=True, text=True, env=env, timeout=30,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            payload = json.loads(run.stdout)
            self.assertTrue(payload["added"])
            recorded = [w for w in self.store.workers() if w["name"] == "alpha-cli"][0]
            self.assertEqual(recorded["endpoint"]["kind"], "openai_compatible")
            self.assertEqual(recorded["endpoint"]["model"], "fixture-model")
        finally:
            server.close()

    def test_self_review_is_graded_and_waits_for_ty(self):
        from tycluster.improvement import create_self_review, finish_self_review
        unit = create_self_review(self.store, self.log)
        done = finish_self_review(self.store, self.log, unit["id"],
                                  "Propose improvements to the cluster: add a calculator check for totals; "
                                  "review scoreboard weekly. No change applied.")
        self.assertEqual(done["status"], "awaiting_approval")
        self.assertEqual(len(ApprovalGate(self.store, self.log).list(pending_only=True)), 1)


def _measured(total, avail, disk_free=500_000, vram_free=None, cpu=8):
    return {"measured_at": "test", "ram_total_mib": total, "ram_available_mib": avail,
            "ram_source": "simulated", "vram_total_mib": None if vram_free is None else vram_free + 1024,
            "vram_free_mib": vram_free, "vram_source": "simulated",
            "disk_total_mib": disk_free * 2, "disk_free_mib": disk_free, "cpu_threads": cpu}


class TestResources(Base):
    def setUp(self):
        super().setUp()
        from tycluster.resources import load_policy
        self.policy = load_policy(self.home)

    def test_m021_fake_nvidia_smi_stdout_sets_vram(self):
        from tycluster.resources import measure_vram

        class FakeNvidiaSmi:
            returncode = 0
            stdout = "10240, 1024\n"

        def run(cmd, capture_output=True, text=True, timeout=10):
            self.assertEqual(cmd[0], "nvidia-smi")
            self.assertIn("--query-gpu=memory.total,memory.used", cmd)
            return FakeNvidiaSmi()

        measured = measure_vram(run=run)
        self.assertEqual(measured["vram_source"], "nvidia-smi")
        self.assertEqual(measured["vram_total_mib"], 10240)
        self.assertEqual(measured["vram_free_mib"], 9216)

    def test_m021_missing_nvidia_smi_stays_unknown(self):
        from tycluster.resources import measure_vram

        def run(cmd, capture_output=True, text=True, timeout=10):
            raise FileNotFoundError("nvidia-smi")

        measured = measure_vram(run=run)
        self.assertEqual(measured["vram_source"], "not detected")
        self.assertIsNone(measured["vram_total_mib"])
        self.assertIsNone(measured["vram_free_mib"])

    def test_policy_file_defaults_match_tys_saved_ceiling(self):
        p = json.loads((self.home / "resource_policy.json").read_text())
        self.assertEqual(p["ram_ceiling_mib"], 637_050_000_000)
        for k in ("vram_ceiling_mib", "disk_ceiling_mib", "max_workers_ceiling", "auto_sizing"):
            self.assertIn(k, p)

    def test_huge_ceilings_accepted_exactly(self):
        from tycluster.resources import plan, validate_policy, PolicyError
        big = 10 ** 30  # far beyond 666 TB
        pol = dict(self.policy, ram_ceiling_mib=666 * 1024 * 1024, disk_ceiling_mib=big)
        validate_policy(pol)
        r = plan(pol, _measured(4_000_000_000, 3_000_000_000))
        self.assertEqual(r["ceiling"]["ram_ceiling_mib"], 666 * 1024 * 1024)
        with self.assertRaises(PolicyError):
            validate_policy(dict(self.policy, ram_ceiling_mib=-1))
        with self.assertRaises(PolicyError):
            validate_policy(dict(self.policy, ram_ceiling_mib="lots"))

    def test_simulated_666tb_machine_scales_up_without_allocating(self):
        from tycluster.resources import plan
        tb666 = 666 * 1_000_000 * 1000 // 1024  # 666 decimal TB in MiB
        r = plan(self.policy, _measured(tb666, tb666 - 1000, disk_free=10**12, vram_free=10**9, cpu=4096),
                 registered_workers=64)
        self.assertEqual(r["effective"]["ram_budget_mib"], tb666 - 1000 - 8192)
        self.assertGreater(r["effective"]["workers"], 2)
        self.assertEqual(r["effective"]["workers"], 64)  # limited by registered workers, not the ceiling
        self.assertEqual(r["effective"]["context_tokens"], 32768)

    def test_ceiling_does_not_raise_budget_above_measured(self):
        from tycluster.resources import plan
        pol = dict(self.policy, ram_ceiling_mib=10 ** 18)
        r = plan(pol, _measured(65_000, 35_000))
        self.assertEqual(r["effective"]["ram_budget_mib"], 35_000 - 8192)

    def test_low_ceiling_limits_budget(self):
        from tycluster.resources import plan
        pol = dict(self.policy, ram_ceiling_mib=10_000)
        r = plan(pol, _measured(65_000, 60_000))
        self.assertEqual(r["effective"]["ram_budget_mib"], 10_000)

    def test_model_limit_caps_budget(self):
        from tycluster.resources import plan
        pol = dict(self.policy, model_ram_limit_mib=12_000)
        r = plan(pol, _measured(200_000, 190_000))
        self.assertEqual(r["effective"]["ram_budget_mib"], 12_000)

    def test_tysbox_today_gets_one_or_two_workers(self):
        from tycluster.resources import plan
        # tysbox: 64 GB RAM, about 35 GB free, RTX 3080 with little free VRAM
        r = plan(self.policy, _measured(65_000, 35_000, vram_free=1100, cpu=8), registered_workers=3)
        self.assertIn(r["effective"]["workers"], (1, 2))

    def test_simulated_low_resource_pc(self):
        from tycluster.resources import plan
        r = plan(self.policy, _measured(4_096, 2_500, disk_free=20_000, cpu=2), registered_workers=3)
        self.assertEqual(r["effective"]["workers"], 1)
        self.assertTrue(r["effective"]["constrained"])
        self.assertLessEqual(r["effective"]["context_tokens"], 8192)
        tiny = plan(self.policy, _measured(2_048, 600, cpu=2))
        self.assertTrue(tiny["effective"]["deferred"])
        self.assertEqual(tiny["effective"]["workers"], 0)

    def test_disk_reserve_defers(self):
        from tycluster.resources import plan
        r = plan(self.policy, _measured(65_000, 35_000, disk_free=500))
        self.assertTrue(r["effective"]["deferred"])

    def test_auto_sizing_off_uses_manual_workers(self):
        from tycluster.resources import plan
        pol = dict(self.policy, auto_sizing=False, manual_workers=1)
        r = plan(pol, _measured(4_000_000, 3_000_000), registered_workers=10)
        self.assertEqual(r["effective"]["workers"], 1)

    def test_measurement_functions_work_here(self):
        from tycluster.resources import measure
        m = measure(self.home)
        self.assertIsInstance(m["ram_total_mib"], int)
        self.assertGreater(m["cpu_threads"], 0)
        self.assertIsInstance(m["disk_free_mib"], int)

    def test_runner_auto_parallel_and_unit_resource_log(self):
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=None,
                        measured=_measured(65_000, 35_000, cpu=8))
        self.assertIn(runner.scheduler.max_parallel, (1, 2))
        wish = runner.scheduler.submit_wish(WISH)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["resources"]["ceiling_ram_mib"], 637_050_000_000)
        task = [u for u in self.store.units(wish["id"]) if u["kind"] == "task"][0]
        self.assertIn("resources", [c["step"] for c in task["checkpoints"]])
        self.assertIn("resource_plan", [e["event"] for e in self.log.read()])

    def test_runner_big_machine_runs_more_workers(self):
        for i in range(4):
            pass
        workers = {"workers": [{"name": f"alpha-{i}", "role": "worker", "endpoint": "mock"} for i in range(6)]
                   + [{"name": "omega-checker", "role": "checker", "endpoint": "mock"}]}
        (self.home / "workers.json").write_text(json.dumps(workers))
        tb666 = 666 * 1_000_000 * 1000 // 1024
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=None,
                        measured=_measured(tb666, tb666 - 1000, cpu=512))
        self.assertEqual(runner.scheduler.max_parallel, 6)

    def test_runner_defers_when_disk_full(self):
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=None,
                        measured=_measured(65_000, 35_000, disk_free=100))
        wish = runner.scheduler.submit_wish(WISH)
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"], {"ready": 4})
        self.assertIn("run_deferred", [e["event"] for e in self.log.read()])

    def test_cli_resources(self):
        out = subprocess.run([sys.executable, "-m", "tycluster", "resources", "--home", str(self.home)],
                             cwd=KIT, capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        for word in ("CEILING", "MEASURED", "EFFECTIVE", "do not create physical RAM"):
            self.assertIn(word, out.stdout)


if __name__ == "__main__":
    unittest.main()
