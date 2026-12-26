"""F006: review a science claim against one of Ty's stated catalog wishes.

The review checklist marks a claim known, uncertain, or speculative. It also
marks a claim incomplete or outdated when those flags apply. A known mark
means the claim has a cited source. It does not mean the claim is proven.
Category E wishes stay excluded. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

from .wishes import ExcludedWishError, is_excluded, load_catalog

WISH_ID = "F006"
WISH_TEXT = (
    "Use Ty's stated wishes as the target, check the science used against them, "
    "and mark claims that are incomplete, outdated or speculative."
)
CLAIM_STATUSES = ("known", "uncertain", "speculative")
CHECKLIST = (
    "target_wish",
    "claim",
    "sources",
    "claim_status",
    "incomplete",
    "outdated",
    "speculative",
)


class ClaimReviewError(ValueError):
    """The claim review is missing a required part, or the wish is excluded."""


def _text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def _sources(value) -> list[str]:
    if isinstance(value, str):
        text = value.strip()
        return [text] if text else []
    if isinstance(value, (list, tuple)):
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]
    return []


def _catalog_entry(wish_id: str) -> dict:
    for entry in load_catalog():
        if entry.get("wish") == wish_id:
            return entry
    raise ClaimReviewError(f"unknown wish {wish_id}")


def review_claim(record: dict) -> dict:
    """Return a checklist report for one claim against a stated catalog wish."""
    if not isinstance(record, dict):
        raise ClaimReviewError("claim record must be an object")
    target = _text(record.get("target_wish"))
    claim = _text(record.get("claim"))
    if not target:
        raise ClaimReviewError("target_wish is required")
    if not claim:
        raise ClaimReviewError("claim is required")
    entry = _catalog_entry(target)
    excluded, why = is_excluded(entry)
    if excluded:
        raise ExcludedWishError(f"{target} is excluded: {why}")
    sources = _sources(record.get("sources"))
    incomplete = bool(record.get("incomplete")) or not sources
    outdated = bool(record.get("outdated"))
    newer_source = _text(record.get("newer_source"))
    if newer_source and newer_source not in sources:
        outdated = True
    speculative = bool(record.get("speculative")) or not sources
    if speculative:
        claim_status = "speculative"
    elif incomplete or outdated:
        claim_status = "uncertain"
    else:
        claim_status = "known"
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "claim_review",
        "done": False,
        "mock_output_accepted": False,
        "proven": False,
        "target_wish": target,
        "target_text": entry.get("paraphrase") or "",
        "claim": claim,
        "sources": sources,
        "claim_status": claim_status,
        "incomplete": incomplete,
        "outdated": outdated,
        "speculative": speculative,
        "checklist": list(CHECKLIST),
        "note": (
            "F006 reviews a science claim against one of Ty's stated catalog "
            "wishes and marks it known, uncertain, or speculative. A known "
            "mark is not proof. This is not a finished wish, and mock output "
            "does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F006 tool never does either."""
    return False
