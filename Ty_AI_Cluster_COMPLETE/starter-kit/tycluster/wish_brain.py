"""F007: a cited research summary on brain-inspired AI.

This note stays on the desk. Current AI does not work like a human brain.
The catalog note about a jimsonweed comparison is recorded only as unsafe.
This module has no drug content. Claims stay on the evidence ladder and
are never marked proven. Mock output does not mark the wish done. This
module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F007"
WISH_TEXT = (
    "Combine technologies that most resemble male and female human brains "
    "so they work like those brains, and upgrade to newer models."
)
HASSABIS_SOURCE = (
    "Hassabis, Kumaran, Summerfield, and Botvinick, Neuroscience-Inspired "
    "Artificial Intelligence, Neuron 95(2):245-258, 2017, "
    "https://doi.org/10.1016/j.neuron.2017.06.011"
)
LECUN_SOURCE = (
    "LeCun, Bengio, and Hinton, Deep learning, Nature 521:436-444, 2015, "
    "https://doi.org/10.1038/nature14539"
)


def research_note() -> dict:
    """Return a cited F007 research summary. The wish stays unfinished."""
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
            "Hassabis and colleagues review how neuroscience and AI have "
            "informed each other, and they treat brain findings as a guide "
            "for algorithms rather than a claim that current machines work "
            "like human brains. LeCun, Bengio, and Hinton review deep "
            "learning as layered models trained with backpropagation. "
            "This kit already has a leaky integrate-and-fire calculator "
            "based on published neuron-model equations."
        ),
        "open_question": (
            "Whether later systems can work like male and female human "
            "brains stays an open question. Sex-related brain findings do "
            "not establish two AI systems that work like those brains."
        ),
        "speculation": (
            "A claim that this kit already combines technologies so they "
            "work like male and female human brains is speculative and is "
            "not treated as established."
        ),
        "limits": (
            "The jimsonweed comparison is noted only as unsafe. This note "
            "has no drug content, does not upgrade models on tysbox, and "
            "does not claim that current AI works like a human brain."
        ),
        "sources": [HASSABIS_SOURCE, LECUN_SOURCE],
        "note": (
            "F007 records a cited research summary on brain-inspired AI. "
            "This is not a finished wish, and mock output does not make "
            "it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F007 tool never does either."""
    return False
