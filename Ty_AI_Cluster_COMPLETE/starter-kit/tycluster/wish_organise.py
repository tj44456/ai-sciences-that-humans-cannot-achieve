"""F031: a cited research summary that arranges catalog wishes.

This note uses published sciences that organise other sciences:
meta-research, the OECD Fields of Research and Development, and the
study of scientific method. It arranges a fixture of catalog wishes
by those published groupings. Category E stays excluded. Category C
stays parked. Held wishes stay held. Arranging a wish does not mark
it done. Claims stay on the evidence ladder and are never marked
proven. Mock output does not mark the wish done. This module does
not change tysbox.
"""
from __future__ import annotations

from .wishes import ExcludedWishError, is_excluded, load_catalog

WISH_ID = "F031"
WISH_TEXT = (
    "Use sciences that organise other sciences to arrange the wishes."
)
METARESEARCH_SOURCE = (
    "Ioannidis, Fanelli, Dunne, and Goodman, Meta-research: Evaluation "
    "and Improvement of Research Methods and Practices, PLOS Biology "
    "13(10):e1002264, 2 October 2015, "
    "https://doi.org/10.1371/journal.pbio.1002264"
)
FRASCATI_SOURCE = (
    "OECD, Frascati Manual 2015: Guidelines for Collecting and Reporting "
    "Data on Research and Experimental Development, OECD Publishing, "
    "Paris, 2015, https://doi.org/10.1787/9789264239012-en"
)
METHOD_SOURCE = (
    "Hepburn and Andersen, Scientific Method, Stanford Encyclopedia of "
    "Philosophy, first published 13 November 2015, "
    "https://plato.stanford.edu/entries/scientific-method/"
)

# Published Ioannidis et al. 2015 meta-research areas.
METARESEARCH_AREAS = (
    "Methods",
    "Reporting",
    "Reproducibility",
    "Evaluation",
    "Incentives",
)

# Published OECD Frascati Manual 2015 FORD broad fields.
FORD_FIELDS = (
    "Natural sciences",
    "Engineering and technology",
    "Medical and health sciences",
    "Agricultural and veterinary sciences",
    "Social sciences",
    "Humanities and the arts",
)

HELD_WISHES = ("F004", "F023", "F151", "F229", "F165")

# Small catalog fixture used to check the published arrangement.
FIXTURE_WISHES = (
    {
        "wish_id": "F030",
        "category": "B",
        "ford_field": "Engineering and technology",
        "metaresearch_area": "Methods",
    },
    {
        "wish_id": "F031",
        "category": "B",
        "ford_field": "Humanities and the arts",
        "metaresearch_area": "Methods",
    },
    {
        "wish_id": "F032",
        "category": "C",
        "ford_field": "Social sciences",
        "metaresearch_area": "Evaluation",
    },
    {
        "wish_id": "F004",
        "category": "B",
        "ford_field": "Natural sciences",
        "metaresearch_area": "Methods",
    },
    {
        "wish_id": "F003",
        "category": "A",
        "ford_field": "Natural sciences",
        "metaresearch_area": "Methods",
    },
)


def _catalog_by_id() -> dict:
    return {entry["wish"]: entry for entry in load_catalog()}


def _catalog_entry(wish_id: str, catalog_by_id: dict | None = None) -> dict:
    if catalog_by_id is None:
        catalog_by_id = _catalog_by_id()
    entry = catalog_by_id.get(wish_id)
    if entry is None:
        raise OrganiseError(f"{wish_id or 'wish'}: not in the catalog")
    return entry


class OrganiseError(ValueError):
    """The F031 arrangement is missing a published grouping, or a wish is excluded."""


def _text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def arrange_wish(entry: dict, catalog_by_id: dict | None = None) -> dict:
    """Arrange one catalog wish by published groupings. Does not mark it done."""
    if catalog_by_id is None:
        catalog_by_id = _catalog_by_id()
    wish_id = _text(entry.get("wish_id") or entry.get("wish"))
    catalog_entry = _catalog_entry(wish_id, catalog_by_id)
    excluded, why = is_excluded(catalog_entry, catalog_by_id)
    if excluded or catalog_entry.get("category") == "E":
        raise ExcludedWishError(why or "category E")
    category = catalog_entry["category"]
    ford_field = _text(entry.get("ford_field"))
    metaresearch_area = _text(entry.get("metaresearch_area"))
    if ford_field not in FORD_FIELDS:
        raise OrganiseError("ford_field must be a published FORD broad field")
    if metaresearch_area not in METARESEARCH_AREAS:
        raise OrganiseError(
            "metaresearch_area must be a published meta-research area"
        )
    parked = category == "C"
    held = wish_id in HELD_WISHES
    return {
        "wish_id": wish_id,
        "category": category,
        "ford_field": ford_field,
        "metaresearch_area": metaresearch_area,
        "parked": parked,
        "held": held,
        "done": False,
        "proven": False,
    }


def arrange_wishes(entries=None, catalog_by_id: dict | None = None) -> dict:
    """Arrange a fixture of catalog wishes. Category E is refused."""
    if catalog_by_id is None:
        catalog_by_id = _catalog_by_id()
    if entries is None:
        entries = FIXTURE_WISHES
    arranged = []
    refused = []
    for entry in entries:
        try:
            arranged.append(arrange_wish(entry, catalog_by_id))
        except ExcludedWishError as exc:
            refused.append(
                {
                    "wish_id": _text(entry.get("wish_id") or entry.get("wish")),
                    "reason": str(exc),
                    "done": False,
                }
            )
    by_category = {}
    by_ford = {}
    by_metaresearch = {}
    for item in arranged:
        by_category.setdefault(item["category"], []).append(item["wish_id"])
        by_ford.setdefault(item["ford_field"], []).append(item["wish_id"])
        by_metaresearch.setdefault(item["metaresearch_area"], []).append(
            item["wish_id"]
        )
    return {
        "wish_id": WISH_ID,
        "label": "arrangement",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "arranged": arranged,
        "refused": refused,
        "by_category": by_category,
        "by_ford": by_ford,
        "by_metaresearch": by_metaresearch,
        "unparks_c": False,
        "runs_held": False,
    }


def research_note() -> dict:
    """Return a cited F031 research summary. The wish stays unfinished."""
    arrangement = arrange_wishes()
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "unparks_c": False,
        "runs_held": False,
        "arrangement": arrangement,
        "established": (
            "Ioannidis, Fanelli, Dunne, and Goodman define meta-research "
            "as an evolving scientific discipline that aims to evaluate "
            "and improve research practices. They group it into five "
            "areas: Methods, Reporting, Reproducibility, Evaluation, and "
            "Incentives. The OECD Frascati Manual 2015 classifies "
            "research by Fields of Research and Development. The six "
            "broad fields are Natural sciences, Engineering and "
            "technology, Medical and health sciences, Agricultural and "
            "veterinary sciences, Social sciences, and Humanities and "
            "the arts. Hepburn and Andersen describe the study of "
            "scientific method as the attempt to discern the activities "
            "by which science succeeds, including systematic observation "
            "and experimentation, inductive and deductive reasoning, the "
            "construction of models, and the formation and testing of "
            "hypotheses and theories."
        ),
        "open_question": (
            "Which published grouping best arranges every catalog wish "
            "stays an open question. This note arranges a small fixture. "
            "It does not claim that one classification finishes the "
            "catalog."
        ),
        "speculation": (
            "A claim that this kit has already arranged every catalog "
            "wish into a finished science of sciences, or that arranging "
            "a wish makes that wish done, is speculative and is not "
            "treated as established."
        ),
        "limits": (
            "This note is a cited research summary. It arranges a "
            "fixture of catalog wishes by published groupings. Category "
            "E stays excluded. Category C stays parked. Held wishes stay "
            "held. Arranging a wish does not mark it done."
        ),
        "sources": [
            METARESEARCH_SOURCE,
            FRASCATI_SOURCE,
            METHOD_SOURCE,
        ],
        "note": (
            "F031 records a cited research summary of sciences that "
            "organise other sciences and uses those groupings to arrange "
            "catalog wishes. This is not a finished wish, and mock "
            "output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F031 tool never does either."""
    return False
