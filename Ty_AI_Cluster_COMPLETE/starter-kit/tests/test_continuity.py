"""Continuity state must parse and agree with MOCKS.md."""
import json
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
