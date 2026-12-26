"""Michaelis-Menten enzyme-kinetics calculator.

Initial velocity for a one-substrate enzyme (Michaelis and Menten 1913;
Briggs and Haldane steady-state form; Berg, Tymoczko, Stryer,
Biochemistry, Chapter 8):

    v = Vmax * [S] / (Km + [S])

When [S] = Km, v = Vmax / 2. Km is the substrate concentration at
which the initial rate is half maximal.

Lineweaver-Burk double-reciprocal form (Berg Chapter 8 appendix):

    1/v = (Km / Vmax) * (1/[S]) + 1/Vmax

The y-intercept is 1/Vmax. The x-intercept is -1/Km.

Inputs must use consistent concentration and rate units. Results are
labelled "computed". On the science evidence ladder that is at most
simulated. This is classroom biochemistry arithmetic, not a lab
measurement, not medical advice, and it does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

# Berg, Tymoczko, Stryer, Biochemistry, 5th edition, Chapter 8,
# Table 8.5: chymotrypsin with acetyl-L-tryptophanamide has
# KM = 5000 µM. When [S] = KM, V0 = Vmax / 2.
BERG_CHYMOTRYPSIN_KM_UM = 5000.0

# Same table: lysozyme with hexa-N-acetylglucosamine has KM = 6 µM.
BERG_LYSOZYME_KM_UM = 6.0

# Lehninger, Biochemistry, 1979, Chapter 8, Table 8-5: hexokinase
# with glucose has KM = 0.15 mM. Same half-maximal definition.
LEHNINGER_HEXOKINASE_GLUCOSE_KM_MM = 0.15


class MichaelisMentenError(ValueError):
    """Input cannot be used for a Michaelis-Menten calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise MichaelisMentenError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise MichaelisMentenError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise MichaelisMentenError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number < 0:
        raise MichaelisMentenError(f"{name} must be a non-negative number")
    return number


def michaelis_menten_velocity(substrate, vmax, km) -> dict:
    """Return initial velocity v from the Michaelis-Menten equation.

    substrate and km must use the same concentration units. vmax uses
    the same rate units as the returned velocity. substrate may be 0,
    which gives v = 0.
    """
    substrate = _as_non_negative_float(substrate, "substrate")
    vmax = _as_positive_float(vmax, "vmax")
    km = _as_positive_float(km, "km")

    velocity = vmax * substrate / (km + substrate)
    fraction_of_vmax = velocity / vmax
    return {
        "velocity": velocity,
        "fraction_of_vmax": fraction_of_vmax,
        "substrate": substrate,
        "vmax": vmax,
        "km": km,
        "formula": "v = Vmax * [S] / (Km + [S])",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def lineweaver_burk(substrate, velocity) -> dict:
    """Return the Lineweaver-Burk coordinates 1/[S] and 1/v.

    substrate and velocity must both be strictly positive.
    """
    substrate = _as_positive_float(substrate, "substrate")
    velocity = _as_positive_float(velocity, "velocity")
    inverse_substrate = 1.0 / substrate
    inverse_velocity = 1.0 / velocity
    return {
        "inverse_substrate": inverse_substrate,
        "inverse_velocity": inverse_velocity,
        "substrate": substrate,
        "velocity": velocity,
        "formula": "1/v = (Km / Vmax) * (1/[S]) + 1/Vmax",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def lineweaver_burk_from_points(
    substrate_a, velocity_a, substrate_b, velocity_b
) -> dict:
    """Return Km and Vmax from two Lineweaver-Burk points.

    Fits the straight line through (1/[S], 1/v) for the two points.
    y-intercept = 1/Vmax. slope = Km/Vmax. x-intercept = -1/Km.
    """
    point_a = lineweaver_burk(substrate_a, velocity_a)
    point_b = lineweaver_burk(substrate_b, velocity_b)
    dx = point_b["inverse_substrate"] - point_a["inverse_substrate"]
    if dx == 0.0:
        raise MichaelisMentenError("substrate_a and substrate_b must differ")
    slope = (point_b["inverse_velocity"] - point_a["inverse_velocity"]) / dx
    y_intercept = point_a["inverse_velocity"] - slope * point_a["inverse_substrate"]
    if y_intercept <= 0.0 or slope <= 0.0:
        raise MichaelisMentenError(
            "the two points must give a positive Vmax and a positive Km"
        )
    vmax = 1.0 / y_intercept
    km = slope * vmax
    x_intercept = -1.0 / km
    return {
        "km": km,
        "vmax": vmax,
        "slope": slope,
        "y_intercept": y_intercept,
        "x_intercept": x_intercept,
        "substrate_a": float(substrate_a),
        "velocity_a": float(velocity_a),
        "substrate_b": float(substrate_b),
        "velocity_b": float(velocity_b),
        "formula": (
            "Km and Vmax from Lineweaver-Burk slope Km/Vmax "
            "and y-intercept 1/Vmax"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
