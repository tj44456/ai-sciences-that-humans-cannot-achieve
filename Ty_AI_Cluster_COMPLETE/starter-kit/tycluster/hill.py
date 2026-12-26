"""Hill binding calculator.

Fractional saturation for cooperative ligand binding (Hill 1913;
Berg, Tymoczko, Gatto, Stryer, Biochemistry):

    Y = [L]^n / ([L]^n + P50^n)

Hill-plot form:

    log10(Y / (1 - Y)) = n * log10([L]) - n * log10(P50)

When n = 1 this is the hyperbolic (non-cooperative) binding curve.
Inputs must use consistent concentration or partial-pressure units.
Results are labelled "computed". On the science evidence ladder that
is at most simulated. This is classroom biochemistry arithmetic, not
a lab measurement, not medical advice, and it does not design
proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

# Berg et al., Biochemistry, Chapter 7: hemoglobin in red blood cells
# has P50 = 26 torr. The Hill plot is approximately linear in the
# center with slope (Hill coefficient) 2.8.
BERG_HEMOGLOBIN_P50_TORR = 26.0
BERG_HEMOGLOBIN_HILL_N = 2.8

# Same chapter: myoglobin half-saturation is 2 torr, and the
# myoglobin Hill plot is linear with slope 1.
BERG_MYOGLOBIN_P50_TORR = 2.0
BERG_MYOGLOBIN_HILL_N = 1.0


class HillError(ValueError):
    """Input cannot be used for a Hill calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HillError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise HillError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise HillError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number < 0:
        raise HillError(f"{name} must be a non-negative number")
    return number


def hill_saturation(ligand, p50, hill_n) -> dict:
    """Return fractional saturation Y from the Hill equation.

    ligand and p50 must use the same units. hill_n is the Hill
    coefficient. ligand may be 0, which gives Y = 0.
    """
    ligand = _as_non_negative_float(ligand, "ligand")
    p50 = _as_positive_float(p50, "p50")
    hill_n = _as_positive_float(hill_n, "hill_n")

    if ligand == 0.0:
        saturation = 0.0
    else:
        ligand_n = ligand ** hill_n
        p50_n = p50 ** hill_n
        saturation = ligand_n / (ligand_n + p50_n)

    return {
        "saturation": saturation,
        "ligand": ligand,
        "p50": p50,
        "hill_n": hill_n,
        "formula": "Y = [L]^n / ([L]^n + P50^n)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def hill_plot_ordinate(saturation) -> dict:
    """Return log10(Y / (1 - Y)) for a Hill plot.

    saturation must lie strictly between 0 and 1.
    """
    saturation = _as_finite_float(saturation, "saturation")
    if saturation <= 0.0 or saturation >= 1.0:
        raise HillError("saturation must be strictly between 0 and 1")
    ordinate = math.log10(saturation / (1.0 - saturation))
    return {
        "ordinate": ordinate,
        "saturation": saturation,
        "formula": "log10(Y / (1 - Y))",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def hill_coefficient_from_points(ligand_a, saturation_a, ligand_b, saturation_b) -> dict:
    """Return the Hill-plot slope between two binding points.

    slope = (log10(Y_b/(1-Y_b)) - log10(Y_a/(1-Y_a)))
            / (log10([L]_b) - log10([L]_a))
    """
    ligand_a = _as_positive_float(ligand_a, "ligand_a")
    ligand_b = _as_positive_float(ligand_b, "ligand_b")
    if ligand_a == ligand_b:
        raise HillError("ligand_a and ligand_b must differ")
    ordinate_a = hill_plot_ordinate(saturation_a)["ordinate"]
    ordinate_b = hill_plot_ordinate(saturation_b)["ordinate"]
    slope = (ordinate_b - ordinate_a) / (
        math.log10(ligand_b) - math.log10(ligand_a)
    )
    return {
        "hill_n": slope,
        "ligand_a": ligand_a,
        "ligand_b": ligand_b,
        "saturation_a": float(saturation_a),
        "saturation_b": float(saturation_b),
        "formula": (
            "n = (log10(Y_b/(1-Y_b)) - log10(Y_a/(1-Y_a)))"
            " / (log10([L]_b) - log10([L]_a))"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
