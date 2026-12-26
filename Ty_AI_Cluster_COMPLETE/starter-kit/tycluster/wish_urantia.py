"""F016: a cited study summary of the Urantia Book as a text.

This note treats the Urantia Book as a published religious text and compares
its free-will language with scientific and philosophical sources. Belief
claims stay labeled as belief. Free will stays an open question. Claims stay
on the evidence ladder and are never marked proven. Mock output does not
mark the wish done. This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F016"
WISH_TEXT = (
    "Combine the Urantia Book's ideas with scientific theories, advancing "
    "while resembling human free-will choice."
)
URANTIA_SOURCE = (
    "Urantia Foundation, The Urantia Book, Standard Reference Text "
    "UF-ENG-001-1955-1.22, first published 1955, "
    "https://www.urantia.org/read"
)
SEP_SOURCE = (
    "O'Connor, Timothy and Christopher Franklin, Free Will, The Stanford "
    "Encyclopedia of Philosophy, revised 3 November 2022, "
    "https://plato.stanford.edu/entries/freewill/"
)
LIBET_SOURCE = (
    "Libet, B., Gleason, C. A., Wright, E. W., and Pearl, D. K. (1983). "
    "Time of conscious intention to act in relation to onset of cerebral "
    "activity (readiness-potential): The unconscious initiation of a "
    "freely voluntary act. Brain 106(3):623-642, "
    "https://doi.org/10.1093/brain/106.3.623"
)


def research_note() -> dict:
    """Return a cited F016 study summary. The wish stays unfinished."""
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "text_treated_as_text": True,
        "established": (
            "The Urantia Book is a published religious text. Urantia "
            "Foundation first published it in 1955 and hosts the Standard "
            "Reference Text. The Foundation offers no official "
            "interpretation. The Stanford Encyclopedia of Philosophy "
            "records that free will is a long-standing philosophical "
            "question about control over one's actions, including "
            "empirical questions that the human sciences have begun to "
            "explore. Libet and colleagues reported in 1983 that a "
            "readiness-potential can begin before a person's reported "
            "conscious intention to act."
        ),
        "belief": (
            "The Urantia Book discusses free will and will creatures. "
            "Those passages are recorded as belief content in a religious "
            "text. They are not treated as measured science."
        ),
        "open_question": (
            "Whether human beings have free will, and how a system could "
            "resemble human free-will choice, stay open questions. "
            "Combining a religious text with scientific theories does not "
            "settle those questions."
        ),
        "speculation": (
            "A claim that this kit already combines the Urantia Book with "
            "scientific theories, or that it already resembles human "
            "free-will choice, is speculative and is not treated as "
            "established."
        ),
        "limits": (
            "This note treats the Urantia Book as a text. It does not "
            "present belief claims as measured science, does not mark "
            "free will as proven, and does not claim that this kit has "
            "human free will."
        ),
        "sources": [URANTIA_SOURCE, SEP_SOURCE, LIBET_SOURCE],
        "note": (
            "F016 records a cited study summary of the Urantia Book as a "
            "text, compared with scientific and philosophical sources on "
            "free will. This is not a finished wish, and mock output does "
            "not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F016 tool never does either."""
    return False
