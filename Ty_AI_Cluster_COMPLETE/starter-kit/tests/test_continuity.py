"""Continuity state must parse and agree with MOCKS.md."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tycluster.clawstage_scientists import parse_mocks, pick_next_mock
from tycluster.resilience import MAX_TRACKED_FILE_BYTES, check_resilience

KIT = Path(__file__).resolve().parents[1]
REPO_ROOT = KIT.parents[1]
STATE_CANDIDATES = (
    REPO_ROOT / "docs" / "CONTINUITY_STATE.json",
    KIT.parent / "docs" / "CONTINUITY_STATE.json",
)
DOC_CANDIDATES = (
    REPO_ROOT / "docs" / "CONTINUITY.md",
    KIT.parent / "docs" / "CONTINUITY.md",
)


def _first_file(candidates):
    for path in candidates:
        if path.is_file():
            return path
    return None


class TestContinuityState(unittest.TestCase):
    def test_state_parses_and_agrees_with_mocks(self):
        state_path = _first_file(STATE_CANDIDATES)
        doc_path = _first_file(DOC_CANDIDATES)
        self.assertIsNotNone(state_path, "docs/CONTINUITY_STATE.json is missing")
        self.assertIsNotNone(doc_path, "docs/CONTINUITY.md is missing")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertIsInstance(state, dict)
        for key in ("mocks_real", "next_mock", "latest_test_count", "last_merged_pr"):
            self.assertIn(key, state)

        entries = parse_mocks()
        real_ids = [
            entry["id"]
            for entry in entries
            if str(entry.get("status", "")).lower().startswith("real")
        ]
        self.assertEqual(state["mocks_real"], real_ids)

        nxt = pick_next_mock()
        if nxt is None:
            self.assertIsNone(state["next_mock"])
        else:
            self.assertEqual(state["next_mock"], nxt["id"])
        self.assertIsInstance(state["latest_test_count"], int)
        self.assertGreater(state["latest_test_count"], 0)
        last = state["last_merged_pr"]
        self.assertIsInstance(last, dict)
        self.assertIn("number", last)
        self.assertIn("merge_commit", last)

    def test_resilience_section_is_in_both_continuity_docs(self):
        required = (
            "Resilience and resources",
            "durable state lives in git",
            "resume from the last merged PR",
            "modest size cap",
            "no paid services",
            "cannot guarantee zero loss",
        )
        found = [path for path in DOC_CANDIDATES if path.is_file()]
        self.assertEqual(len(found), 2, "both CONTINUITY.md copies must exist")
        for path in found:
            text = path.read_text(encoding="utf-8").lower()
            for phrase in required:
                self.assertIn(phrase.lower(), text, f"{path} is missing {phrase!r}")


class TestResilienceCheck(unittest.TestCase):
    def test_suite_resilience_check_passes_on_this_tree(self):
        # Cap stated here: 5 MiB per tracked or newly added file.
        self.assertEqual(MAX_TRACKED_FILE_BYTES, 5 * 1024 * 1024)
        report = check_resilience()
        self.assertTrue(report["ok"], report["problems"])
        self.assertEqual(report["max_tracked_file_bytes"], MAX_TRACKED_FILE_BYTES)
        self.assertIsNone(report["fix"])

    def test_blocked_wish_directive_is_present(self):
        required = (
            "when something blocks one of ty's wishes",
            "repo tooling, free ci, its own threads, other projects' outputs",
            "maren via notices",
            "never acts on his pc directly",
            "any other ai in the system that needs it",
            "untitled document.txt",
            "eyes/ears/hands",
            "those two texts are not present in this repository",
            "category e stays excluded",
            "no writes to ty's pc or c:",
            "never weaken or delete tests",
        )
        docs = [
            REPO_ROOT / "docs" / "CONTINUITY.md",
            KIT.parent / "docs" / "CONTINUITY.md",
            REPO_ROOT / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
            KIT.parent / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
        ]
        for path in docs:
            self.assertTrue(path.is_file(), f"{path} is missing")
            text = path.read_text(encoding="utf-8").lower()
            for phrase in required:
                self.assertIn(phrase, text, f"{path} is missing {phrase!r}")
        from tycluster.clawstage_scientists import BLOCKER_DIRECTIVE, registry_summary
        summary = registry_summary()
        self.assertEqual(summary["blocker_directive"], BLOCKER_DIRECTIVE)
        lowered = BLOCKER_DIRECTIVE.lower()
        self.assertIn("when something blocks one of ty's wishes", lowered)
        self.assertIn("never acts on his pc directly", lowered)
        self.assertIn("category e stays excluded", lowered)

    def test_standing_wish_loop_directive_is_present(self):
        required = (
            "keep causing ty's wishes from the catalog in a standing loop",
            "building on things already made by earlier wishes wherever possible",
            "check and re-check that each wish is implemented the way ty meant it",
            "treat differently worded entries that describe the same wish",
            "ways around blocked things and the blocker-clearing directive",
            "as one wish",
            "differences in wording must never cause conflicts or duplicates",
            "when a check finds something that is not as it should be",
            "fix it in a pull request with tests",
            "confirm it now runs correctly",
            "untitled document.txt is not present in this repository",
            "category e stays excluded",
            "no writes to ty's pc or c:",
            "never weaken or delete tests",
        )
        docs = [
            REPO_ROOT / "docs" / "CONTINUITY.md",
            KIT.parent / "docs" / "CONTINUITY.md",
            REPO_ROOT / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
            KIT.parent / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
        ]
        for path in docs:
            self.assertTrue(path.is_file(), f"{path} is missing")
            text = path.read_text(encoding="utf-8").lower()
            for phrase in required:
                self.assertIn(phrase, text, f"{path} is missing {phrase!r}")
        from tycluster.clawstage_scientists import WISH_LOOP_DIRECTIVE, registry_summary
        summary = registry_summary()
        self.assertEqual(summary["wish_loop_directive"], WISH_LOOP_DIRECTIVE)
        lowered = WISH_LOOP_DIRECTIVE.lower()
        self.assertIn("keep causing ty's wishes from the catalog in a standing loop", lowered)
        self.assertIn("differences in wording must never cause conflicts or duplicates", lowered)
        self.assertIn("fix it in a pull request with tests", lowered)
        self.assertIn("category e stays excluded", lowered)

    def test_catalog_wishes_directive_is_present(self):
        required = (
            "work together with the other ais, including as one of the ais maren works with",
            "cause or help cause everything ty wanted in the catalog wishes",
            "every wish, not only an example",
            "literally in reality wherever that can be done",
            "abliterated models may be used for calculation and compute",
            "guided by non-abliterated ais",
            "every abliterated output is checked by a non-abliterated ai and by tests",
            "abliterated models get no extra permissions",
            "same approval gates as anything else",
            "untitled document.txt is not present in this repository",
            "this change does not install or run an abliterated model",
            "category e and excluded wishes stay out",
            "no getting past other people's or services' security",
            "no adult-content generation work",
            "no writes to c: or ty's pc",
            "no weakening safety checks or deleting tests",
            "held wishes f004, f023, f151, f229, and f165 stay held",
            "f004 stays unfinished",
        )
        docs = [
            REPO_ROOT / "docs" / "CONTINUITY.md",
            KIT.parent / "docs" / "CONTINUITY.md",
            REPO_ROOT / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
            KIT.parent / "docs" / "CLAWSTAGE_AUTOMATED_SCIENTISTS.md",
        ]
        for path in docs:
            self.assertTrue(path.is_file(), f"{path} is missing")
            text = path.read_text(encoding="utf-8").lower()
            for phrase in required:
                self.assertIn(phrase, text, f"{path} is missing {phrase!r}")
        from tycluster.clawstage_scientists import CATALOG_WISHES_DIRECTIVE, registry_summary
        summary = registry_summary()
        self.assertEqual(summary["catalog_wishes_directive"], CATALOG_WISHES_DIRECTIVE)
        lowered = CATALOG_WISHES_DIRECTIVE.lower()
        self.assertIn("every wish, not only an example", lowered)
        self.assertIn("abliterated models get no extra permissions", lowered)
        self.assertIn("f004 stays unfinished", lowered)
        self.assertIn("category e and excluded wishes stay out", lowered)

    def test_wishes_document_source_link_and_checksum_are_present(self):
        required = (
            "https://drive.google.com/file/d/1fxs4wg6fykqialhzx4ujfntwt6ov6qe6/view",
            "https://drive.google.com/uc?export=download&id=1fxs4wg6fykqialhzx4ujfntwt6ov6qe6",
            "84ed8160861dd2aac1e287be33e645f5081087c640ae4100b4689ffd31811dcb",
            "1,721,354 bytes",
            "1,381 lines",
            "read it from there as the source of the wishes",
            "reference it by link and checksum only",
            "tj44456/ai-continuity-offsite",
            "category e exclusions still apply",
            "11:20 am akt clarification applies to every directive",
        )
        docs = [
            REPO_ROOT / "docs" / "CONTINUITY.md",
            KIT.parent / "docs" / "CONTINUITY.md",
        ]
        for path in docs:
            self.assertTrue(path.is_file(), f"{path} is missing")
            text = path.read_text(encoding="utf-8").lower()
            for phrase in required:
                self.assertIn(phrase, text, f"{path} is missing {phrase!r}")
        self.assertFalse((REPO_ROOT / "Untitled document.txt").is_file())
        self.assertFalse((KIT.parent / "Untitled document.txt").is_file())

    def test_github_workflow_runs_the_full_suite(self):
        workflow = REPO_ROOT / ".github" / "workflows" / "tests.yml"
        self.assertTrue(workflow.is_file(), ".github/workflows/tests.yml is missing")
        text = workflow.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests -v", text)
        self.assertIn("Ty_AI_Cluster_COMPLETE/starter-kit", text)
        self.assertIn("pull_request", text)
        self.assertIn("ubuntu-latest", text)
        self.assertIn("contents: read", text)
        self.assertNotIn("secrets.", text)
        self.assertNotIn("deploy", text.lower())

    def test_drifted_mock_status_is_reported(self):
        state_path = _first_file(STATE_CANDIDATES)
        self.assertIsNotNone(state_path)
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["mocks_real"] = list(state["mocks_real"]) + ["M-999"]
        with tempfile.TemporaryDirectory() as tmp:
            drifted = Path(tmp) / "CONTINUITY_STATE.json"
            drifted.write_text(json.dumps(state), encoding="utf-8")
            report = check_resilience(state_path=drifted)
        self.assertFalse(report["ok"])
        self.assertTrue(
            any("mocks_real" in problem for problem in report["problems"]),
            report["problems"],
        )
        self.assertEqual(report["fix"], "small_pr")

    def test_last_merged_pr_mismatch_is_reported(self):
        state_path = _first_file(STATE_CANDIDATES)
        self.assertIsNotNone(state_path)
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["last_merged_pr"] = dict(state["last_merged_pr"])
        state["last_merged_pr"]["merge_commit"] = "0" * 40
        with tempfile.TemporaryDirectory() as tmp:
            drifted = Path(tmp) / "CONTINUITY_STATE.json"
            drifted.write_text(json.dumps(state), encoding="utf-8")
            report = check_resilience(state_path=drifted)
        self.assertFalse(report["ok"])
        self.assertTrue(
            any("last-merged" in problem or "last_merged" in problem for problem in report["problems"]),
            report["problems"],
        )

    def test_on_main_accepts_matching_first_parent_merge(self):
        state_path = _first_file(STATE_CANDIDATES)
        mocks_path = REPO_ROOT / "MOCKS.md"
        self.assertIsNotNone(state_path)
        self.assertTrue(mocks_path.is_file())
        state = json.loads(state_path.read_text(encoding="utf-8"))

        def git(root, *args):
            subprocess.run(
                ["git", *args],
                cwd=root,
                check=True,
                capture_output=True,
                text=True,
            )

        def report_for(root, record):
            path = root / "state.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            return check_resilience(
                repo_root=root,
                state_path=path,
                mocks_path=mocks_path,
            )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "init", "-b", "main")
            git(root, "config", "user.email", "continuity-test@example.com")
            git(root, "config", "user.name", "Continuity Test")
            (root / "note.txt").write_text("first\n", encoding="utf-8")
            git(root, "add", "note.txt")
            git(root, "commit", "-m", "first")
            older = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip()

            git(root, "checkout", "-b", "side-49")
            (root / "side49.txt").write_text("side 49\n", encoding="utf-8")
            git(root, "add", "side49.txt")
            git(root, "commit", "-m", "side 49")
            git(root, "checkout", "main")
            git(root, "merge", "--no-ff", "side-49", "-m", "Merge pull request #49 from test/side-49")
            parent = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip()

            git(root, "checkout", "-b", "side-50")
            (root / "side50.txt").write_text("side 50\n", encoding="utf-8")
            git(root, "add", "side50.txt")
            git(root, "commit", "-m", "side 50")
            git(root, "checkout", "main")
            git(root, "merge", "--no-ff", "side-50", "-m", "Merge pull request #50 from test/side-50")
            main_sha = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip()
            self.assertNotEqual(main_sha, parent)

            matching = dict(state)
            matching["last_merged_pr"] = dict(state["last_merged_pr"])
            matching["last_merged_pr"]["number"] = 49
            matching["last_merged_pr"]["merge_commit"] = parent
            matching_report = report_for(root, matching)
            self.assertTrue(matching_report["ok"], matching_report["problems"])

            wrong_number = dict(state)
            wrong_number["last_merged_pr"] = dict(state["last_merged_pr"])
            wrong_number["last_merged_pr"]["number"] = 48
            wrong_number["last_merged_pr"]["merge_commit"] = parent
            wrong_report = report_for(root, wrong_number)
            self.assertFalse(wrong_report["ok"])
            self.assertTrue(
                any("last-merged" in problem for problem in wrong_report["problems"]),
                wrong_report["problems"],
            )

            older_record = dict(state)
            older_record["last_merged_pr"] = dict(state["last_merged_pr"])
            older_record["last_merged_pr"]["number"] = 49
            older_record["last_merged_pr"]["merge_commit"] = older
            older_report = report_for(root, older_record)
            self.assertFalse(older_report["ok"])
            self.assertTrue(
                any("last-merged" in problem for problem in older_report["problems"]),
                older_report["problems"],
            )

            current = dict(state)
            current["last_merged_pr"] = dict(state["last_merged_pr"])
            current["last_merged_pr"]["number"] = 50
            current["last_merged_pr"]["merge_commit"] = main_sha
            current_report = report_for(root, current)
            self.assertTrue(current_report["ok"], current_report["problems"])

    def test_oversized_file_fails_the_stated_cap(self):
        self.assertEqual(MAX_TRACKED_FILE_BYTES, 5 * 1024 * 1024)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            huge = root / "too-big.bin"
            huge.write_bytes(b"x" * (MAX_TRACKED_FILE_BYTES + 1))
            report = check_resilience(
                repo_root=root,
                state_path=_first_file(STATE_CANDIDATES),
                mocks_path=REPO_ROOT / "MOCKS.md",
            )
        self.assertFalse(report["ok"])
        self.assertTrue(
            any("oversized file" in problem and "5 MiB" in problem for problem in report["problems"]),
            report["problems"],
        )

    def test_secret_or_paid_service_config_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("PLACEHOLDER=1\n", encoding="utf-8")
            paid = root / "paid_service.json"
            paid.write_text('{"paid_service": true}\n', encoding="utf-8")
            report = check_resilience(
                repo_root=root,
                state_path=_first_file(STATE_CANDIDATES),
                mocks_path=REPO_ROOT / "MOCKS.md",
            )
        self.assertFalse(report["ok"])
        joined = " ".join(report["problems"])
        self.assertIn("secret config file", joined)
        self.assertIn("paid-service config file", joined)


if __name__ == "__main__":
    unittest.main()
