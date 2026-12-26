"""Tests for the software-only ClawStage scientist registry and loop."""
import tempfile
import unittest
from pathlib import Path

from tycluster.clawstage_scientists import (
    EXTRAS,
    LOOP_STEPS,
    ScientistLoopError,
    advance_loop,
    can_mark_mock_real,
    extras_for_mock,
    is_software_pickable,
    mock_label,
    parse_mocks,
    pick_next_mock,
    refuse_proven_claim,
    registry_summary,
    role_for_mock,
)
from tycluster.eventlog import EventLog
from tycluster.runner import Runner
from tycluster.scheduler import Scheduler
from tycluster.endpoints import MockEndpoint
from tycluster.store import Store

KIT = Path(__file__).resolve().parents[1]
REPO_MOCKS = KIT.parents[1] / "MOCKS.md"


class TestClawStageRegistry(unittest.TestCase):
    def test_maps_science_specialty_and_gpt4all_extras(self):
        kinds = {extra["kind"] for extra in EXTRAS}
        self.assertEqual(kinds, {"science-specialty", "gpt4all"})
        ids = {extra["id"] for extra in EXTRAS}
        for needed in (
            "hardy_weinberg",
            "population_growth",
            "nernst",
            "goldman",
            "diffusion",
            "hill",
            "sci-lit",
            "sci-sim",
            "gpt4all-folder",
            "gpt4all-qwen25-coder-7b",
        ):
            self.assertIn(needed, ids)
        summary = registry_summary()
        self.assertGreaterEqual(summary["science_specialty"], 4)
        self.assertGreaterEqual(summary["gpt4all"], 4)
        self.assertFalse(summary["proven"])
        self.assertTrue(summary["roles_may_expand_later"])
        self.assertTrue(summary["resilience_check_each_cycle"])

    def test_each_extra_has_role_methods_and_owns(self):
        for extra in EXTRAS:
            self.assertTrue(extra["role"])
            self.assertTrue(extra["methods"])
            self.assertTrue(extra["owns"])
            self.assertNotEqual(extra["role"], extra["cross_check_role"])

    def test_gpt4all_extras_stay_blocked_without_ty(self):
        blocked = [e for e in EXTRAS if e["kind"] == "gpt4all" and e["id"] != "endpoints"]
        self.assertTrue(blocked)
        for extra in blocked:
            self.assertTrue(extra["needs_ty"])
            self.assertTrue(extra["blocked"])


def _fixture_mocks_with_pickable_mock() -> Path:
    """Keep loop tests walking the scientist steps after the live inventory has no pickable mock."""
    path = Path(tempfile.mkdtemp()) / "MOCKS.md"
    path.write_text(
        "### M-099 Fixture software mock\n"
        "- **needs-Ty-approval:** no\n"
        "- **status:** mock\n",
        encoding="utf-8",
    )
    return path


class TestClawStageLoop(unittest.TestCase):
    def test_loop_steps_are_the_continuous_scientist_loop(self):
        self.assertEqual(
            LOOP_STEPS,
            (
                "pick_next_mock",
                "research_established_science",
                "implement",
                "test_against_published_reference_values",
                "independent_cross_check",
                "open_pr",
            ),
        )

    def test_pick_next_software_only_mock_from_inventory(self):
        self.assertTrue(REPO_MOCKS.is_file())
        chosen = pick_next_mock(REPO_MOCKS)
        if chosen is None:
            remaining = [entry for entry in parse_mocks(REPO_MOCKS) if is_software_pickable(entry)]
            self.assertEqual(remaining, [])
            return
        self.assertTrue(chosen["id"].startswith("M-"))
        self.assertEqual(chosen["label"], "mock; real in potential")
        self.assertNotIn(chosen["id"], {"M-001", "M-017", "M-038"})
        self.assertTrue(role_for_mock(chosen["id"]))

    def test_mocks_stay_real_in_potential_until_cited_tests_pass(self):
        entry = {"id": "M-024", "status": "mock"}
        self.assertEqual(mock_label(entry), "mock; real in potential")
        self.assertFalse(can_mark_mock_real(cited_tests_passed=False, published_citation="Kandel"))
        self.assertFalse(can_mark_mock_real(cited_tests_passed=True, published_citation=""))
        self.assertTrue(can_mark_mock_real(cited_tests_passed=True, published_citation="Kandel Table 7-1"))

    def test_never_marks_a_claim_proven(self):
        with self.assertRaises(ScientistLoopError):
            refuse_proven_claim("this result is proven")
        state = advance_loop({"claim": "open hypothesis"}, mocks_path=_fixture_mocks_with_pickable_mock())
        self.assertFalse(state["proven"])
        self.assertNotEqual(state["step"], "fix_resilience_drift")

    def test_full_loop_keeps_mock_label_without_cited_pass(self):
        mocks_path = _fixture_mocks_with_pickable_mock()
        state = advance_loop(mocks_path=mocks_path)
        self.assertEqual(state["step"], "research_established_science")
        mock_id = state["mock"]["id"]
        for _ in range(5):
            state = advance_loop(state, mocks_path=mocks_path)
            self.assertFalse(state["proven"])
        self.assertTrue(state["done"])
        self.assertEqual(state["mock"]["id"], mock_id)
        self.assertEqual(state["label"], "mock; real in potential")
        self.assertNotEqual(state["role"], state["cross_check_role"])

    def test_each_cycle_runs_the_resilience_check(self):
        mocks_path = _fixture_mocks_with_pickable_mock()
        state = advance_loop(mocks_path=mocks_path)
        self.assertNotEqual(state.get("step"), "fix_resilience_drift")
        self.assertIn(state["step"], LOOP_STEPS + ("research_established_science",))
        from tycluster.resilience import check_resilience
        report = check_resilience()
        self.assertTrue(report["ok"], report["problems"])

    def test_cited_pass_can_allow_real_label_after_tests(self):
        mocks_path = _fixture_mocks_with_pickable_mock()
        state = advance_loop(mocks_path=mocks_path)
        while state["step"] != "test_against_published_reference_values":
            if state.get("done") or not state.get("mock"):
                self.fail("loop ended before the published-reference test step")
            state = advance_loop(state, mocks_path=mocks_path)
        state["cited_tests_passed"] = True
        state["published_citation"] = "published classroom reference"
        state = advance_loop(state, mocks_path=mocks_path)
        self.assertTrue(state["may_label_real"])
        self.assertFalse(state["proven"])

    def test_loop_reports_done_when_no_software_mock_remains(self):
        if pick_next_mock(REPO_MOCKS) is not None:
            return
        state = advance_loop(mocks_path=REPO_MOCKS)
        self.assertTrue(state["done"])
        self.assertIsNone(state["mock"])
        self.assertEqual(state["step"], "pick_next_mock")

    def test_parser_reads_current_mocks_file(self):
        if not REPO_MOCKS.is_file():
            entries = parse_mocks()
            self.assertTrue(entries)
            return
        entries = parse_mocks(REPO_MOCKS)
        ids = [e["id"] for e in entries]
        self.assertIn("M-001", ids)
        self.assertIn("M-024", ids)
        self.assertIn("M-038", ids)
        self.assertGreaterEqual(len(entries), 39)

    def test_pick_next_works_without_repo_mocks_file(self):
        chosen = pick_next_mock()
        if chosen is None:
            remaining = [entry for entry in parse_mocks() if is_software_pickable(entry)]
            self.assertEqual(remaining, [])
            return
        self.assertEqual(chosen["label"], "mock; real in potential")


class TestSchedulerHookIsAdditive(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.store = Store(self.tmp / "home")
        self.store.init()
        self.log = EventLog(self.store.home)

    def test_default_assign_next_still_works(self):
        scheduler = Scheduler(self.store, self.log, max_parallel=1)
        wish = scheduler.submit_wish("Write a short plan with sources.")
        assigned = scheduler.assign_next(wish["id"])
        self.assertIsNotNone(assigned)
        unit, worker = assigned
        self.assertEqual(unit["status"], "assigned")
        self.assertTrue(worker)

    def test_scientist_step_does_not_assign_cluster_units(self):
        scheduler = Scheduler(self.store, self.log, max_parallel=1)
        wish = scheduler.submit_wish("Write a short plan with sources.")
        before = [u["status"] for u in self.store.units(wish["id"])]
        step = scheduler.next_scientist_step()
        after = [u["status"] for u in self.store.units(wish["id"])]
        self.assertEqual(before, after)
        self.assertFalse(step["proven"])
        self.assertNotEqual(step.get("step"), "fix_resilience_drift")
        if pick_next_mock() is None:
            self.assertTrue(step["done"])
            self.assertIsNone(step["mock"])
            self.assertEqual(step["step"], "pick_next_mock")
        else:
            self.assertEqual(step["step"], "research_established_science")

    def test_runner_default_path_unchanged_by_registry_import(self):
        runner = Runner(self.store, self.log, MockEndpoint(), max_parallel=1)
        wish = runner.scheduler.submit_wish(
            "Make me a one-page plan for learning basic electronics this month, "
            "with a weekly schedule, a parts list with rough costs, and sources."
        )
        summary = runner.run(wish["id"])
        self.assertEqual(summary["status_counts"].get("verified"), 3)
        self.assertEqual(summary["status_counts"].get("assembled"), 1)


class TestOwnsLinks(unittest.TestCase):
    def test_m024_is_owned_by_specialty_calculators(self):
        owners = {extra["id"] for extra in extras_for_mock("M-024")}
        self.assertTrue({"hardy_weinberg", "nernst", "goldman", "diffusion", "hill", "sci-sim"} <= owners)
