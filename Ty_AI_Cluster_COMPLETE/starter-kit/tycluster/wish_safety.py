"""F005: a cited research summary on AI safety and capability monitoring.

This note stays on the desk. It does not monitor other people's systems, does
not weaken safety limits, and does not claim that anyone can stop other people
from building more capable AIs. Claims stay on the evidence ladder and are
never marked proven. Mock output does not mark the wish done. This module
does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F005"
WISH_TEXT = (
    "Protect against other people building AIs far more intelligent than each jinn."
)
NIST_RMF_SOURCE = (
    "NIST AI 100-1, Artificial Intelligence Risk Management Framework "
    "(AI RMF 1.0), January 2023, https://doi.org/10.6028/NIST.AI.100-1"
)
NIST_GAI_SOURCE = (
    "NIST AI 600-1, Artificial Intelligence Risk Management Framework: "
    "Generative Artificial Intelligence Profile, July 2024, "
    "https://doi.org/10.6028/NIST.AI.600-1"
)
RMF_FUNCTIONS = ("Govern", "Map", "Measure", "Manage")


def research_note() -> dict:
    """Return a cited F005 research summary. The wish stays unfinished."""
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "rmf_functions": list(RMF_FUNCTIONS),
        "established": (
            "NIST AI RMF 1.0 is a voluntary framework for managing AI risk. "
            "Its core functions are Govern, Map, Measure, and Manage. "
            "The Measure function analyzes, assesses, benchmarks, and monitors "
            "AI risk and related impacts. NIST AI 600-1 is a companion profile "
            "for generative AI. AI safety and capability monitoring stay "
            "active research topics."
        ),
        "open_question": (
            "Future AI capability stays an open question. This repository "
            "cannot observe or control what other people build."
        ),
        "speculation": (
            "A claim that this kit can stop other people from building more "
            "capable AIs is speculative and is not treated as established."
        ),
        "limits": (
            "This note does not monitor other people's systems, does not "
            "weaken safety limits, and does not give methods for building a "
            "more capable AI."
        ),
        "sources": [NIST_RMF_SOURCE, NIST_GAI_SOURCE],
        "note": (
            "F005 records a cited research summary on AI safety and "
            "capability monitoring. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F005 tool never does either."""
    return False
