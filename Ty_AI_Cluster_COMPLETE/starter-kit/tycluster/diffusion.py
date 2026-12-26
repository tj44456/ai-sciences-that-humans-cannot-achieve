"""Fick diffusion and mean-squared-displacement calculator.

Fick's first law, one-dimensional linear gradient:

    J = -D * (C_right - C_left) / dx

Mean squared displacement (Einstein 1905; Berg, Random Walks in Biology):

    1D: <x^2> = 2 D t
    2D: <r^2> = 4 D t
    3D: <r^2> = 6 D t

Inputs must use consistent units. Results are labelled "computed".
On the science evidence ladder that is at most simulated. This is
classroom biophysics arithmetic, not a lab measurement, not medical
advice, and it does not design proteins, molecules, pathogens, or
organisms.
"""
from __future__ import annotations

import math

# Berg, Random Walks in Biology, Chapter 1: small molecule in water
# at room temperature, D ≈ 10^-5 cm^2/s.
BERG_SMALL_MOLECULE_D_CM2_S = 1.0e-5


class DiffusionError(ValueError):
    """Input cannot be used for a diffusion calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DiffusionError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise DiffusionError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise DiffusionError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number < 0:
        raise DiffusionError(f"{name} must be a non-negative number")
    return number


def _as_dimensions(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise DiffusionError("dimensions must be 1, 2, or 3")
    if value not in (1, 2, 3):
        raise DiffusionError("dimensions must be 1, 2, or 3")
    return value


def fick_flux(diffusion_coefficient, conc_left, conc_right, distance) -> dict:
    """Return the 1D Fick flux for a linear concentration gradient.

    conc_left and conc_right must use the same concentration units.
    distance must use a length unit consistent with diffusion_coefficient.
    Positive flux points from left to right.
    """
    diffusion_coefficient = _as_positive_float(
        diffusion_coefficient, "diffusion_coefficient"
    )
    conc_left = _as_non_negative_float(conc_left, "conc_left")
    conc_right = _as_non_negative_float(conc_right, "conc_right")
    distance = _as_positive_float(distance, "distance")

    gradient = (conc_right - conc_left) / distance
    flux = -diffusion_coefficient * gradient
    return {
        "flux": flux,
        "gradient": gradient,
        "diffusion_coefficient": diffusion_coefficient,
        "conc_left": conc_left,
        "conc_right": conc_right,
        "distance": distance,
        "formula": "J = -D * (C_right - C_left) / dx",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def mean_squared_displacement(diffusion_coefficient, time, dimensions=1) -> dict:
    """Return mean squared displacement and RMS displacement.

    dimensions is 1, 2, or 3. The prefactor is 2, 4, or 6, matching
    Berg equations 1.10, 1.13, and 1.14.
    """
    diffusion_coefficient = _as_positive_float(
        diffusion_coefficient, "diffusion_coefficient"
    )
    time = _as_non_negative_float(time, "time")
    dimensions = _as_dimensions(dimensions)

    prefactor = 2 * dimensions
    msd = prefactor * diffusion_coefficient * time
    rms = math.sqrt(msd)
    return {
        "msd": msd,
        "rms": rms,
        "diffusion_coefficient": diffusion_coefficient,
        "time": time,
        "dimensions": dimensions,
        "prefactor": prefactor,
        "formula": "<r^2> = 2 n D t",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def time_for_rms(diffusion_coefficient, rms, dimensions=1) -> dict:
    """Return the time needed to reach a given RMS displacement.

    Inverts <r^2> = 2 n D t, so t = rms^2 / (2 n D).
    """
    diffusion_coefficient = _as_positive_float(
        diffusion_coefficient, "diffusion_coefficient"
    )
    rms = _as_non_negative_float(rms, "rms")
    dimensions = _as_dimensions(dimensions)

    prefactor = 2 * dimensions
    time = (rms * rms) / (prefactor * diffusion_coefficient)
    return {
        "time": time,
        "rms": rms,
        "diffusion_coefficient": diffusion_coefficient,
        "dimensions": dimensions,
        "prefactor": prefactor,
        "formula": "t = rms^2 / (2 n D)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
