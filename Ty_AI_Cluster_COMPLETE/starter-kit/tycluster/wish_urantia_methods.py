"""F037: a cited study summary of sciences and methods and the Urantia Book.

This note treats the Urantia Book as a published religious text and
compares a request to develop sciences in accordance with that text
against published scientific method. Belief claims stay labeled as
belief. The note does not treat the book's cosmology as measured
science, and it does not claim that a new science has been developed.
Claims stay on the evidence ladder and are never marked proven. Mock
output does not mark the wish done. This module does not change
tysbox. F016 stays a separate unfinished wish.
"""
from __future__ import annotations

WISH_ID = "F037"
WISH_TEXT = (
    "Develop sciences and methods in accordance with the Urantia Book."
)
URANTIA_SOURCE = (
    "Urantia Foundation, The Urantia Book, Standard Reference Text, "
    "https://www.urantia.org/read"
)
FOUNDATION_SOURCE = (
    "Urantia Foundation, Who We Are, first printing of The Urantia "
    "Book on 12 October 1955, "
    "https://www.urantia.org/about-us/who-we-are"
)
METHOD_SOURCE = (
    "Hepburn and Andersen, Scientific Method, Stanford Encyclopedia of "
    "Philosophy, first published 13 November 2015, "
    "https://plato.stanford.edu/entries/scientific-method/"
)


def research_note() -> dict:
    """Return a cited F037 study summary. The wish stays unfinished."""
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
        "develops_science_from_belief": False,
        "established": (
            "Urantia Foundation records that the first printing of The "
            "Urantia Book became available on 12 October 1955. The "
            "Foundation hosts the Standard Reference Text. Hepburn and "
            "Andersen describe the study of scientific method as the "
            "attempt to discern the activities by which science "
            "succeeds, including systematic observation and "
            "experimentation, inductive and deductive reasoning, the "
            "construction of models, and the formation and testing of "
            "hypotheses and theories."
        ),
        "belief": (
            "The Urantia Book is a published religious text. Its "
            "cosmology, history, and statements about science and "
            "religion are recorded as belief content in that text. "
            "They are not treated as measured science."
        ),
        "open_question": (
            "Whether sciences and methods can be developed in "
            "accordance with the Urantia Book stays an open question. "
            "This note records published descriptions. It does not "
            "claim that such a science has been developed."
        ),
        "speculation": (
            "A claim that this kit has already developed sciences in "
            "accordance with the Urantia Book, or that belief content "
            "in that text is measured science, is speculative and is "
            "not treated as established."
        ),
        "limits": (
            "This note treats the Urantia Book as a text. It does not "
            "present belief claims as measured science, does not "
            "develop a science from that belief content, and does not "
            "claim that the catalog wish is done. F016 stays a "
            "separate unfinished wish."
        ),
        "sources": [
            URANTIA_SOURCE,
            FOUNDATION_SOURCE,
            METHOD_SOURCE,
        ],
        "note": (
            "F037 records a cited study summary of a request to "
            "develop sciences and methods in accordance with the "
            "Urantia Book. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F037 tool never does either."""
    return False
