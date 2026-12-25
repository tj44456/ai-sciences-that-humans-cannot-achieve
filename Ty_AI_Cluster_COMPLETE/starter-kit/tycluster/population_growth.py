"""Exact population-growth calculator for classroom arithmetic.

Results are labelled "computed". They are arithmetic, not a field count and
not a forecast of a real species. This module does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction


class PopulationGrowthError(ValueError):
    """Input cannot be used for an exact population-growth calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise PopulationGrowthError(f"{name} must be an int, Fraction, or fraction string")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise PopulationGrowthError(f"{name} is not a valid fraction") from exc
    raise PopulationGrowthError(f"{name} must be an int, Fraction, or fraction string")


def _as_generations(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise PopulationGrowthError("generations must be a non-negative integer")
    if value < 0:
        raise PopulationGrowthError("generations must be a non-negative integer")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise PopulationGrowthError(f"{name} must be greater than 0")
    return value


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise PopulationGrowthError(f"{name} must be 0 or greater")
    return value


def exponential(n0, growth, generations) -> dict:
    """N(t) = N0 * growth^t for discrete generations."""
    n0 = _non_negative(_as_fraction(n0, "n0"), "n0")
    growth = _positive(_as_fraction(growth, "growth"), "growth")
    generations = _as_generations(generations)
    size = n0 * (growth ** generations)
    return {
        "n0": n0,
        "growth": growth,
        "generations": generations,
        "size": size,
        "label": "computed",
    }


def logistic_step(n, rate, carrying_capacity) -> dict:
    """One discrete logistic step: N + r*N*(1 - N/K)."""
    n = _non_negative(_as_fraction(n, "n"), "n")
    rate = _as_fraction(rate, "rate")
    carrying_capacity = _positive(_as_fraction(carrying_capacity, "carrying_capacity"), "carrying_capacity")
    size = n + rate * n * (1 - n / carrying_capacity)
    return {
        "n": n,
        "rate": rate,
        "carrying_capacity": carrying_capacity,
        "size": size,
        "label": "computed",
    }


def logistic(n0, rate, carrying_capacity, generations) -> dict:
    """Apply the discrete logistic step for a whole number of generations."""
    n0 = _non_negative(_as_fraction(n0, "n0"), "n0")
    rate = _as_fraction(rate, "rate")
    carrying_capacity = _positive(_as_fraction(carrying_capacity, "carrying_capacity"), "carrying_capacity")
    generations = _as_generations(generations)
    size = n0
    for _ in range(generations):
        size = logistic_step(size, rate, carrying_capacity)["size"]
    return {
        "n0": n0,
        "rate": rate,
        "carrying_capacity": carrying_capacity,
        "generations": generations,
        "size": size,
        "label": "computed",
    }
