"""F030: a cited study of how an ordinary sink faucet works.

This note records published descriptions of a compression faucet and
published faucet flow rates. Reverse engineering here means examining
an ordinary object and naming its parts. It does not reverse engineer
software, does not decompile, and does not bypass security. It does
not take a real faucet apart. Claims stay on the evidence ladder and
are never marked proven. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F030"
WISH_TEXT = (
    "Apply reverse-engineering methods, for example working out how a "
    "sink or faucet works."
)
CHIKOFSKY_SOURCE = (
    "Chikofsky and Cross, Reverse Engineering and Design Recovery: A "
    "Taxonomy, IEEE Software 7(1):13-17, January 1990, "
    "https://doi.org/10.1109/52.43044"
)
FAUCET_SOURCE = (
    "New Mexico Office of the State Engineer, Don't Waste a Drop, "
    "compression faucet description, "
    "https://www.ose.nm.gov/FixALeak/PDF/DWAD_2015.pdf"
)
WATERSENSE_SOURCE = (
    "U.S. Environmental Protection Agency, WaterSense High-Efficiency "
    "Lavatory Faucet Specification, Version 1.0, 1 October 2007, "
    "https://www.epa.gov/sites/default/files/2017-01/documents/"
    "ws-products-spec-faucets.pdf"
)

# Published WaterSense lavatory-faucet limits.
WATERSENSE_MAX_GPM = 1.5
WATERSENSE_MAX_PSI = 60
WATERSENSE_MIN_GPM = 0.8
WATERSENSE_MIN_PSI = 20
FEDERAL_MAX_GPM = 2.2

# Published leak example: one drop per second wastes 174 gallons a month.
LEAK_DROPS_PER_SECOND = 1
LEAK_GALLONS_PER_MONTH = 174


class ReverseStudyError(ValueError):
    """The F030 study refuses software reverse engineering."""


def refuse_software_reverse() -> None:
    """Refuse software reverse engineering, decompiling, or security bypass."""
    raise ReverseStudyError(
        "software reverse engineering, decompiling, and security bypass "
        "are outside this cited study of ordinary objects"
    )


def research_note() -> dict:
    """Return a cited F030 research summary. The wish stays unfinished."""
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "software_reverse_engineering": False,
        "decompiles": False,
        "bypasses_security": False,
        "takes_faucet_apart": False,
        "watersense_max_gpm": WATERSENSE_MAX_GPM,
        "watersense_max_psi": WATERSENSE_MAX_PSI,
        "watersense_min_gpm": WATERSENSE_MIN_GPM,
        "watersense_min_psi": WATERSENSE_MIN_PSI,
        "federal_max_gpm": FEDERAL_MAX_GPM,
        "leak_gallons_per_month": LEAK_GALLONS_PER_MONTH,
        "established": (
            "Chikofsky and Cross define reverse engineering as analyzing a "
            "subject system to identify its components and their "
            "interrelationships, and to create representations of the "
            "system in another form or at a higher level of abstraction. "
            "They say reverse engineering in and of itself does not "
            "involve changing the subject system. It is a process of "
            "examination, not a process of change or replication. The New "
            "Mexico Office of the State Engineer describes a compression "
            "faucet: turning the handle on rotates the stem, the threads "
            "raise the stem, and a rubber washer moves away from the "
            "faucet seat so water can flow. Turning the faucet off "
            "squeezes the washer against the seat and stops the flow. "
            "EPA WaterSense sets a lavatory-faucet maximum of 1.5 gallons "
            "per minute at 60 psi and a minimum of 0.8 gallons per minute "
            "at 20 psi. That 1.5 gpm maximum is a reduction from the "
            "2.2 gpm federal standard."
        ),
        "open_question": (
            "Which internal design a particular unmarked sink or faucet "
            "uses stays an open question until that object is examined. "
            "This note studies published descriptions of ordinary "
            "faucets. It does not identify one real faucet."
        ),
        "speculation": (
            "A claim that this kit has already reverse engineered every "
            "sink or faucet, or that a published faucet description "
            "identifies one unmarked fixture, is speculative and is not "
            "treated as established."
        ),
        "limits": (
            "This note is a cited study of ordinary objects. It does not "
            "reverse engineer software, does not decompile, and does not "
            "bypass security. It does not take a real faucet apart. "
            "Taking a real faucet apart waits for Ty."
        ),
        "sources": [
            CHIKOFSKY_SOURCE,
            FAUCET_SOURCE,
            WATERSENSE_SOURCE,
        ],
        "note": (
            "F030 records a cited study of how an ordinary sink faucet "
            "works. This is not a finished wish, and mock output does "
            "not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F030 tool never does either."""
    return False
