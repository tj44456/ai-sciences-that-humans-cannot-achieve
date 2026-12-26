"""F018: small spacetime simulations of Einstein relativity.

Forward time dilation is simulated with the textbook gamma identity and
compared with published flying-clock results. Backward traversal is not
known to be possible and is refused. Claims stay on the evidence ladder
and are never marked proven. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

from .science import C_M_S, ScienceRuleError, time_dilation_factor

WISH_ID = "F018"
WISH_TEXT = (
    "Use scientifically accurate simulations of Einstein theories of "
    "spacetime, testing forward and backward traversal, confirmed by "
    "experiments."
)
EINSTEIN_1905_SOURCE = (
    "Einstein, Zur Elektrodynamik bewegter Koerper, Annalen der Physik "
    "17:891-921, 1905, https://doi.org/10.1002/andp.19053221004"
)
HAFELE_PREDICTED_SOURCE = (
    "Hafele and Keating, Around-the-World Atomic Clocks: Predicted "
    "Relativistic Time Gains, Science 177:166-168, 1972, "
    "https://doi.org/10.1126/science.177.4044.166"
)
HAFELE_OBSERVED_SOURCE = (
    "Hafele and Keating, Around-the-World Atomic Clocks: Observed "
    "Relativistic Time Gains, Science 177:168-170, 1972, "
    "https://doi.org/10.1126/science.177.4044.168"
)
HAWKING_SOURCE = (
    "Hawking, Chronology protection conjecture, Physical Review D "
    "46:603-611, 1992, https://doi.org/10.1103/PhysRevD.46.603"
)


class SpacetimeError(ValueError):
    """A requested spacetime step is refused."""


def simulate_forward(beta: float = 0.6, coordinate_time_s: float = 1.0) -> dict:
    """Return a forward proper-time simulation. This is not a device."""
    if not isinstance(coordinate_time_s, (int, float)) or isinstance(
        coordinate_time_s, bool
    ):
        raise SpacetimeError("coordinate_time_s must be a number")
    if coordinate_time_s < 0:
        raise SpacetimeError("coordinate_time_s must be non-negative")
    try:
        gamma = time_dilation_factor(beta)
    except ScienceRuleError as exc:
        raise SpacetimeError(str(exc)) from exc
    proper_time_s = float(coordinate_time_s) / gamma
    return {
        "kind": "forward_time_dilation",
        "beta": float(beta),
        "gamma": gamma,
        "c_m_s": C_M_S,
        "coordinate_time_s": float(coordinate_time_s),
        "proper_time_s": proper_time_s,
        "direction": "forward",
        "note": "Forward time dilation only. Backward time travel stays speculative.",
    }


def refuse_backward_traversal() -> None:
    """Refuse a backward-traversal simulation. Backward time travel is not known to work."""
    raise SpacetimeError(
        "Backward traversal is not known to be possible. This kit does not "
        "simulate a working time machine."
    )


def research_note() -> dict:
    """Return a cited F018 research summary. The wish stays unfinished."""
    simulation = simulate_forward(0.6, 1.25)
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "established": (
            "Einstein's 1905 paper sets out special relativity, including "
            "time dilation for moving clocks. Hafele and Keating flew "
            "cesium clocks around the world in 1971. Relative to the "
            "atomic time scale of the U.S. Naval Observatory, the flying "
            "clocks lost 59 plus or minus 10 nanoseconds during the "
            "eastward trip and gained 273 plus or minus 7 nanoseconds "
            "during the westward trip, in agreement with relativity. "
            "This kit already computes the textbook identity "
            "gamma(0.6) = 1.25."
        ),
        "open_question": (
            "Whether backward traversal of spacetime is possible stays an "
            "open question. Hawking argued that the laws of physics do not "
            "allow closed timelike curves. That argument is not treated as "
            "a completed experimental disproof."
        ),
        "speculation": (
            "A claim that this kit already confirms backward time travel, "
            "or that a time machine works, is speculative and is not "
            "treated as established."
        ),
        "limits": (
            "This note records a small forward-dilation simulation and "
            "published flying-clock results. It refuses backward "
            "traversal, does not claim that a time machine works, and "
            "does not run a real-world experiment."
        ),
        "sources": [
            EINSTEIN_1905_SOURCE,
            HAFELE_PREDICTED_SOURCE,
            HAFELE_OBSERVED_SOURCE,
            HAWKING_SOURCE,
        ],
        "forward_simulation": simulation,
        "backward_traversal": False,
        "note": (
            "F018 records a cited research summary and a small forward "
            "spacetime simulation. Backward traversal stays refused. This "
            "is not a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F018 tool never does either."""
    return False
