"""F020: a cited research summary of mathematics in finished and unfinished work.

This note records published finished works that used mathematics, and one
unfinished mathematical statement. A small Kepler third-law check and a
least-squares mean use published numbers. Claims stay on the evidence
ladder and are never marked proven. Mock output does not mark the wish
done. This module does not change tysbox.
"""
from __future__ import annotations

WISH_ID = "F020"
WISH_TEXT = (
    "Use mathematics as great scientists did in their finished and "
    "unfinished works."
)
KEPLER_SOURCE = (
    "NASA Science, Orbits and Kepler's Laws, 2 May 2024, "
    "https://science.nasa.gov/solar-system/orbits-and-keplers-laws/"
)
NEWTON_SOURCE = (
    "Newton, Philosophiae Naturalis Principia Mathematica, London, 1687, "
    "Royal Society catalogue record 18577, "
    "https://catalogues.royalsociety.org/CalmView/Record.aspx?id=18577"
)
GAUSS_SOURCE = (
    "Gauss, Theoria Motus Corporum Coelestium, Hamburg, 1809, recorded in "
    "the Royal Astronomical Society obituary, MacTutor History of "
    "Mathematics, https://mathshistory.st-andrews.ac.uk/Obituaries/Gauss_RAS/"
)
LAPLACE_SOURCE = (
    "Laplace, Theorie analytique des probabilites, Paris, Courcier, 1812, "
    "https://eudml.org/doc/203064"
)
NASA_FACT_SOURCE = (
    "NASA NSSDCA, Planetary Fact Sheet - Metric, "
    "https://nssdc.gsfc.nasa.gov/planetary/factsheet/"
)
RIEMANN_SOURCE = (
    "Clay Mathematics Institute, Riemann's 1859 Manuscript, "
    "https://www.claymath.org/collections/riemanns-1859-manuscript/"
)

# NASA Planetary Fact Sheet - Metric, rounded published values.
EARTH_DISTANCE_MKM = 149.6
EARTH_PERIOD_DAYS = 365.2
MARS_DISTANCE_MKM = 228.0
MARS_PERIOD_DAYS = 687.0
KEPLER_RELATIVE_TOLERANCE = 0.01


class MathNoteError(ValueError):
    """A requested F020 calculation cannot be completed."""


def kepler_third_law_check() -> dict:
    """Compare Kepler's third law with NASA Earth and Mars table values."""
    period_ratio = MARS_PERIOD_DAYS / EARTH_PERIOD_DAYS
    axis_ratio = MARS_DISTANCE_MKM / EARTH_DISTANCE_MKM
    period_squared = period_ratio ** 2
    axis_cubed = axis_ratio ** 3
    relative_difference = abs(period_squared - axis_cubed) / axis_cubed
    return {
        "earth_distance_mkm": EARTH_DISTANCE_MKM,
        "earth_period_days": EARTH_PERIOD_DAYS,
        "mars_distance_mkm": MARS_DISTANCE_MKM,
        "mars_period_days": MARS_PERIOD_DAYS,
        "period_squared": period_squared,
        "axis_cubed": axis_cubed,
        "relative_difference": relative_difference,
        "matches_within_table_rounding": (
            relative_difference <= KEPLER_RELATIVE_TOLERANCE
        ),
        "source": NASA_FACT_SOURCE,
    }


def least_squares_mean(values: list[float]) -> dict:
    """Return the arithmetic mean and its sum of squared residuals."""
    if not isinstance(values, list) or not values:
        raise MathNoteError("values must be a non-empty list of numbers")
    numbers = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise MathNoteError("values must be numbers")
        numbers.append(float(value))
    mean = sum(numbers) / len(numbers)
    residual_sum = sum((value - mean) ** 2 for value in numbers)
    return {
        "mean": mean,
        "residual_sum": residual_sum,
        "count": len(numbers),
    }


def research_note() -> dict:
    """Return a cited F020 research summary. The wish stays unfinished."""
    kepler = kepler_third_law_check()
    squares = least_squares_mean([1.0, 2.0, 3.0])
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "research_note",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "proven": False,
        "evidence_status": "literature",
        "finished_work": (
            "Kepler published Harmonices Mundi in 1619 and stated that the "
            "square of a planet's orbital period is proportional to the cube "
            "of its semi-major axis. Newton published Philosophiae Naturalis "
            "Principia Mathematica in 1687 and used mathematics for the laws "
            "of motion and gravitation. Gauss published Theoria Motus in 1809 "
            "with formulas for motion in a conic section and an exposition of "
            "least squares. Laplace published Theorie analytique des "
            "probabilites in 1812."
        ),
        "unfinished_work": (
            "Riemann's 1859 paper stated that the non-obvious zeros of the "
            "zeta function have real part 1/2. The Clay Mathematics Institute "
            "records that this hypothesis remains unproved. Finished works "
            "and unfinished statements stay apart."
        ),
        "established": (
            "NASA's Planetary Fact Sheet lists Earth at 149.6 million km and "
            "365.2 days, and Mars at 228.0 million km and 687.0 days. With "
            "those rounded table values, the Mars-to-Earth period ratio "
            "squared and axis ratio cubed agree within 1 percent. For the "
            "fixture observations 1, 2, and 3, the arithmetic mean is 2 and "
            "the sum of squared residuals is 2."
        ),
        "open_question": (
            "Whether a later proof of Riemann's 1859 hypothesis will gain "
            "independent checking and general acceptance stays an open "
            "question. Using mathematics as those scientists did is not the "
            "same as finishing their unfinished work."
        ),
        "speculation": (
            "A claim that this kit has already used mathematics as great "
            "scientists did in their finished and unfinished works, or that "
            "Riemann's hypothesis is already proved, is speculative and is "
            "not treated as established."
        ),
        "limits": (
            "This note records published finished works, one unfinished "
            "mathematical statement, and two small numerical checks. It does "
            "not claim that this kit has already used mathematics as those "
            "scientists did, and it does not mark Riemann's hypothesis as "
            "proven."
        ),
        "kepler_check": kepler,
        "least_squares_check": squares,
        "sources": [
            KEPLER_SOURCE,
            NEWTON_SOURCE,
            GAUSS_SOURCE,
            LAPLACE_SOURCE,
            NASA_FACT_SOURCE,
            RIEMANN_SOURCE,
        ],
        "note": (
            "F020 records a cited research summary of mathematics in the "
            "finished and unfinished works of great scientists. This is not "
            "a finished wish, and mock output does not make it done."
        ),
    }


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F020 tool never does either."""
    return False
