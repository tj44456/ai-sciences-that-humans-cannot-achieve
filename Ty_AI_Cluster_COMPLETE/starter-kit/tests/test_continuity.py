"""Continuity state must parse and agree with MOCKS.md."""
import json
import unittest
from pathlib import Path

from tycluster.clawstage_scientists import parse_mocks, pick_next_mock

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


if __name__ == "__main__":
    unittest.main()
