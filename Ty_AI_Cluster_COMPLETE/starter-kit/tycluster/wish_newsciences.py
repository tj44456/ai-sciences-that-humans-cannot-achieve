"""F033: a cited research summary of sciences that create new sciences.

This note records published descriptions of metascience, convergence
research, design science, and systems engineering. It does not claim
that this kit has created a new science. Claims stay on the evidence
ladder and are never marked proven. Mock output does not mark the
wish done. This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F033"
WISH_TEXT = (
    "Use sciences that create new sciences: metascience, convergence "
    "research, design science, systems engineering."
)
SCISCI_SOURCE = (
    "Fortunato, Bergstrom, Borner, Evans, Helbing, Milojevic, Petersen, "
    "Radicchi, Sinatra, Uzzi, Vespignani, Waltman, Wang, and Barabasi, "
    "Science of science, Science 359(6379):eaao0185, 2 March 2018, "
    "https://doi.org/10.1126/science.aao0185"
)
CONVERGENCE_SOURCE = (
    "National Research Council, Convergence: Facilitating "
    "Transdisciplinary Integration of Life Sciences, Physical Sciences, "
    "Engineering, and Beyond, National Academies Press, 2014, "
    "https://doi.org/10.17226/18722"
)
DESIGN_SOURCE = (
    "Hevner, March, Park, and Ram, Design Science in Information "
    "Systems Research, MIS Quarterly 28(1):75-105, March 2004, "
    "https://doi.org/10.2307/25148625"
)
NASA_SE_SOURCE = (
    "NASA, NASA Systems Engineering Handbook, NASA/SP-2016-6105 "
    "Rev 2, 2017, "
    "https://www.nasa.gov/reference/systems-engineering-handbook/"
)

# Published Hevner et al. 2004 design-science guidelines.
DESIGN_GUIDELINES = (
    "Design as an Artifact",
    "Problem Relevance",
    "Design Evaluation",
    "Research Contributions",
    "Research Rigor",
    "Design as a Search Process",
    "Communication of Research",
)


def research_note() -> dict:
    """Return a cited F033 research summary. The wish stays unfinished."""
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "creates_new_science": False,
        "design_guidelines": list(DESIGN_GUIDELINES),
        "established": (
            "Fortunato and colleagues describe the science of science "
            "as a transdisciplinary field that uses large-scale data "
            "on the production of science to search for universal and "
            "domain-specific patterns. They report that this "
            "representation has unveiled patterns characterizing the "
            "emergence of new scientific fields through collaboration "
            "networks and citation networks. The National Research "
            "Council defines convergence as an approach to problem "
            "solving that cuts across disciplinary boundaries and "
            "integrates knowledge, tools, and ways of thinking from "
            "life and health sciences, physical, mathematical, and "
            "computational sciences, engineering disciplines, and "
            "beyond. Hevner, March, Park, and Ram describe design "
            "science as a paradigm that seeks to extend the "
            "boundaries of human and organizational capabilities by "
            "creating new and innovative artifacts, and they give "
            "seven guidelines for that research. NASA describes "
            "systems engineering as the art and science of developing "
            "an operable system capable of meeting requirements "
            "within often opposed constraints."
        ),
        "open_question": (
            "Whether these published fields have already created a "
            "new science that finishes Ty's catalog wishes stays an "
            "open question. This note records published descriptions. "
            "It does not claim that a new science has been created."
        ),
        "speculation": (
            "A claim that this kit has already created a new science, "
            "or that citing these fields makes every catalog wish "
            "done, is speculative and is not treated as established."
        ),
        "limits": (
            "This note is a cited research summary. It does not "
            "create a new science, and it does not claim that "
            "metascience, convergence research, design science, or "
            "systems engineering has already finished the catalog."
        ),
        "sources": [
            SCISCI_SOURCE,
            CONVERGENCE_SOURCE,
            DESIGN_SOURCE,
            NASA_SE_SOURCE,
        ],
        "note": (
            "F033 records a cited research summary of sciences that "
            "create new sciences: metascience, convergence research, "
            "design science, and systems engineering. This is not a "
            "finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F033 tool never does either."""
    return False
