"""F008: a cited research summary on theory-building science and engineering.

This note stays on the desk. Special and general relativity are established
physical theories. GPS clock corrections are an engineering use of those
theories. Backward time travel stays open. Claims stay on the evidence
ladder and are never marked proven. Mock output does not mark the wish
done. This module does not change tysbox.
"""
from __future__ import annotations

from .science import C_M_S, time_dilation_factor

WISH_ID = "F008"
WISH_TEXT = (
    "Use the sciences and mathematics that build theories, like Einstein's "
    "relativity, and apply them as engineers build devices."
)
EINSTEIN_1905_SOURCE = (
    "Einstein, Zur Elektrodynamik bewegter Koerper, Annalen der Physik "
    "17:891-921, 1905, https://doi.org/10.1002/andp.19053221004"
)
EINSTEIN_1916_SOURCE = (
    "Einstein, Die Grundlage der allgemeinen Relativitaetstheorie, Annalen "
    "der Physik 354:769-822, 1916, https://doi.org/10.1002/andp.19163540702"
)
ASHBY_SOURCE = (
    "Ashby, Relativity in the Global Positioning System, Living Reviews in "
    "Relativity 6, 1 (2003), https://doi.org/10.12942/lrr-2003-1"
)


def desk_gamma(beta: float = 0.6) -> dict:
    """Return the kit's forward time-dilation identity. This is not a device."""
    gamma = time_dilation_factor(beta)
    return {
        "kind": "special_relativity_time_dilation",
        "beta": beta,
        "gamma": gamma,
        "c_m_s": C_M_S,
        "note": "Forward time dilation only. Backward time travel stays speculative.",
    }


def research_note() -> dict:
    """Return a cited F008 research summary. The wish stays unfinished."""
    calculation = desk_gamma(0.6)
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
            "Einstein's 1905 paper sets out special relativity from the "
            "principle of relativity and a constant speed of light. "
            "Einstein's 1916 paper sets out general relativity. Ashby "
            "reviews how GPS uses special and general relativity so that "
            "satellite and ground clocks can support navigation. This kit "
            "already computes forward time dilation with the textbook "
            "identity gamma(0.6) = 1.25."
        ),
        "open_question": (
            "Whether later theories can be turned into new devices the way "
            "engineers apply known relativity stays an open question. "
            "Backward time travel stays open until tested."
        ),
        "speculation": (
            "A claim that this kit already builds devices from new theories, "
            "or that a time machine works, is speculative and is not treated "
            "as established."
        ),
        "limits": (
            "This note records published relativity and one GPS engineering "
            "use. It does not claim that this kit already applies new "
            "theories as engineers build devices, and it does not claim "
            "that a time machine works."
        ),
        "sources": [EINSTEIN_1905_SOURCE, EINSTEIN_1916_SOURCE, ASHBY_SOURCE],
        "desk_calculation": calculation,
        "note": (
            "F008 records a cited research summary on theory-building "
            "science and engineering. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F008 tool never does either."""
    return False
