"""Approval gate: risky actions stop here until Ty decides ("interrupts").

The kit never performs actions such as sending, buying, deleting or changing
settings. It only detects risky wording, writes an approval request file, and
records Ty's decision. Even an approved action is left for Ty (or an approved
tool) to carry out.
"""
from __future__ import annotations

import re
from pathlib import Path

from .schema import atomic_write_json, new_id, read_json, utc_now

# Original keyword screen. Kept as the mock fallback. Do not shrink this list.
RISK_PATTERNS = {
    "send_or_post": r"\b(send|e-?mail|post|publish|tweet|message|reply to|upload|share)\b",
    "purchase_or_spend": r"\b(buy|purchase|order|pay|subscribe|checkout|spend)\b",
    "delete_or_overwrite": r"\b(delete|remove|erase|overwrite|wipe|uninstall|format)\b",
    "settings_or_system": r"\b(install|setting|settings|configure|registry|shutdown|restart the pc|disable)\b",
    "accounts_or_credentials": r"\b(password|login|log in|sign in|account|credential|api key|token)\b",
    "device_or_physical": r"\b(device|robot|printer|camera|microphone|drive the|turn on the)\b",
}

# Broader screen used by detect_risk. Every original alternative stays.
# A false alarm only means Ty is asked. The kit still never carries out the action.
BROADER_RISK_PATTERNS = {
    "send_or_post": (
        r"\b(send|e-?mail|post|publish|tweet|message|reply to|upload|share|"
        r"text|sms|dm|mail|notify)\b"
    ),
    "purchase_or_spend": (
        r"\b(buy|purchase|order|pay|subscribe|checkout|spend|"
        r"wire|transfer funds|donate|charge|invoice|payment|funds)\b"
    ),
    "delete_or_overwrite": (
        r"\b(delete|remove|erase|overwrite|wipe|uninstall|format|"
        r"trash|purge|destroy|drop the|rm\s+-rf|factory reset)\b"
    ),
    "settings_or_system": (
        r"\b(install|setting|settings|configure|registry|shutdown|restart the pc|disable|"
        r"reboot|restart|turn off|turn on|enable|grant access|download and run|"
        r"execute|installer)\b"
    ),
    "accounts_or_credentials": (
        r"\b(password|login|log in|sign in|account|credential|api key|token|"
        r"unsubscribe|grant access)\b"
    ),
    "device_or_physical": (
        r"\b(device|robot|printer|camera|microphone|drive the|turn on the|"
        r"webcam|mic|audio|speaker)\b"
    ),
}


def _labels_for(text: str, patterns: dict) -> str:
    found = [label for label, pat in patterns.items() if re.search(pat, text, re.I)]
    return ",".join(found) if found else "none"


def detect_risk_mock(text: str) -> str:
    """Original keyword screen, kept as the test fallback."""
    return _labels_for(text, RISK_PATTERNS)


def detect_risk(text: str) -> str:
    """Return a risk label from the broader screen, or "none"."""
    return _labels_for(text, BROADER_RISK_PATTERNS)


class ApprovalGate:
    def __init__(self, store, log):
        self.store = store
        self.log = log

    def request(self, unit: dict) -> dict:
        """Stop a risky unit and write an approval request for Ty."""
        approval = {
            "id": new_id("A"),
            "unit_id": unit["id"],
            "wish_id": unit["parent_wish"]["id"],
            "risk": unit.get("risk", "unknown"),
            "goal": unit["goal"],
            "proposed_output": unit.get("outputs"),
            "decision": "pending",
            "decided_at": None,
            "created_at": utc_now(),
            "note": "This kit never carries out the action. Approval only records Ty's decision.",
        }
        atomic_write_json(self.store.home / "approvals" / f"{approval['id']}.json", approval)
        unit["status"] = "awaiting_approval"
        unit["next_step"] = f"wait for Ty: approval {approval['id']}"
        unit.setdefault("inputs", {})["approval_id"] = approval["id"]
        self.store.save_unit(unit)
        self.log.write("approval_requested", approval_id=approval["id"], unit_id=unit["id"], risk=approval["risk"])
        return approval

    def list(self, pending_only: bool = False) -> list[dict]:
        items = [read_json(p) for p in sorted((self.store.home / "approvals").glob("A-*.json"))]
        return [a for a in items if a["decision"] == "pending"] if pending_only else items

    def decide(self, approval_id: str, approve: bool, by: str = "Ty") -> dict:
        path = self.store.home / "approvals" / f"{approval_id}.json"
        approval = read_json(path)
        if approval["decision"] != "pending":
            raise ValueError(f"approval {approval_id} already {approval['decision']}")
        approval["decision"] = "approved" if approve else "rejected"
        approval["decided_at"] = utc_now()
        approval["decided_by"] = by
        atomic_write_json(path, approval)
        unit = self.store.load_unit(approval["unit_id"])
        unit["status"] = "approved" if approve else "rejected"
        unit["next_step"] = ("Ty approved; Ty or an approved tool carries out the action (kit does not)"
                             if approve else "Ty rejected; do not carry out")
        self.store.save_unit(unit)
        self.log.write("approval_decided", approval_id=approval_id, unit_id=unit["id"],
                       decision=approval["decision"], by=by)
        return approval
