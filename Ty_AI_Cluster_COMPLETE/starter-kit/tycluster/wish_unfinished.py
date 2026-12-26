"""F017: a cited research summary of unfinished scientific work.

This note records published lists of open problems and one unfinished
research program. Claimed solutions stay open until independent
replication and general acceptance. Claims stay on the evidence ladder
and are never marked proven. Mock output does not mark the wish done.
This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F017"
WISH_TEXT = (
    "Study sciences on the verge of new discoveries and unfinished work "
    "of great scientists, and what they were trying to achieve."
)
HILBERT_SOURCE = (
    "Hilbert, Mathematical Problems, lecture delivered in Paris 1900, "
    "English translation by Mary Winston Newson, Bulletin of the "
    "American Mathematical Society 8:437-479, 1902, "
    "https://doi.org/10.1090/s0002-9904-1902-00923-3"
)
CLAY_SOURCE = (
    "Clay Mathematics Institute, The Millennium Prize Problems, "
    "https://www.claymath.org/millennium-problems/"
)
CLAY_UPDATE_SOURCE = (
    "Clay Mathematics Institute, Millennium Prize Problems Update, "
    "23 December 2026, "
    "https://www.claymath.org/news/millennium-prize-problems-update-2/"
)
CLAY_RULES_SOURCE = (
    "Clay Mathematics Institute, Rules for the Millennium Prize Problems, "
    "revised 26 September 2018, "
    "https://www.claymath.org/millennium-problems/rules/"
)
PAIS_SOURCE = (
    "Pais, Subtle is the Lord: The Science and the Life of Albert "
    "Einstein, Oxford University Press, 1982, ISBN 019853907X"
)


def research_note() -> dict:
    """Return a cited F017 research summary. The wish stays unfinished."""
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
            "Hilbert's 1900 Paris lecture listed unsettled mathematical "
            "problems, including Riemann's statement about the zeros of "
            "the zeta function. The Clay Mathematics Institute announced "
            "seven Millennium Prize Problems in 2000. Its official page "
            "lists the Poincare conjecture as solved and still lists the "
            "other six problems as active or unsolved. Pais records that "
            "Einstein spent his later years on a unified field theory and "
            "that this work remained unfinished."
        ),
        "open_question": (
            "Whether claimed 2026 solutions of the Riemann hypothesis, "
            "the Birch and Swinnerton-Dyer conjecture, or the "
            "Navier-Stokes problem will gain independent replication and "
            "general acceptance stays an open question. The Clay "
            "Mathematics Institute reported those claims and said the "
            "path to rigorous human understanding remains unfinished. "
            "Prize rules still require publication, two years, and "
            "general acceptance."
        ),
        "speculation": (
            "A claim that this kit has already finished the unfinished "
            "work of great scientists, or that a 2026 claimed proof is "
            "already established, is speculative and is not treated as "
            "established."
        ),
        "limits": (
            "This note records published open problems and one unfinished "
            "research program. It does not mark a claimed proof as "
            "proven, and it does not claim that this kit has completed "
            "unfinished scientific work."
        ),
        "sources": [
            HILBERT_SOURCE,
            CLAY_SOURCE,
            CLAY_UPDATE_SOURCE,
            CLAY_RULES_SOURCE,
            PAIS_SOURCE,
        ],
        "note": (
            "F017 records a cited research summary of sciences on the "
            "verge of new discoveries and unfinished work of great "
            "scientists. This is not a finished wish, and mock output "
            "does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F017 tool never does either."""
    return False
