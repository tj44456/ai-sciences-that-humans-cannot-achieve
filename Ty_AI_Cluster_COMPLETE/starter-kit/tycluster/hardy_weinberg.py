"""Exact Hardy-Weinberg calculator for one autosomal locus with two alleles.

Results are labelled "computed". They are arithmetic, not a lab measurement
and not a claim that any real population is in equilibrium. This module does
not design proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction


class HardyWeinbergError(ValueError):
    """Input cannot be used for an exact Hardy-Weinberg calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise HardyWeinbergError(f"{name} must be an int, Fraction, or fraction string")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise HardyWeinbergError(f"{name} is not a valid fraction") from exc
    raise HardyWeinbergError(f"{name} must be an int, Fraction, or fraction string")


def _as_count(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise HardyWeinbergError(f"{name} must be a non-negative integer")
    if value < 0:
        raise HardyWeinbergError(f"{name} must be a non-negative integer")
    return value


def _check_unit_interval(value: Fraction, name: str) -> Fraction:
    if value < 0 or value > 1:
        raise HardyWeinbergError(f"{name} must be between 0 and 1")
    return value


def _frequencies(p: Fraction, q: Fraction) -> dict:
    p2 = p * p
    two_pq = 2 * p * q
    q2 = q * q
    total = p2 + two_pq + q2
    return {
        "p": p,
        "q": q,
        "p2": p2,
        "two_pq": two_pq,
        "q2": q2,
        "sum": total,
        "label": "computed",
    }


def from_q(q) -> dict:
    """Genotype frequencies from the recessive allele frequency q."""
    q = _check_unit_interval(_as_fraction(q, "q"), "q")
    return _frequencies(1 - q, q)


def from_p(p) -> dict:
    """Genotype frequencies from the dominant allele frequency p."""
    p = _check_unit_interval(_as_fraction(p, "p"), "p")
    return _frequencies(p, 1 - p)


def from_counts(hom_dom: int, het: int, hom_rec: int) -> dict:
    """Allele frequencies, expected counts, and chi-square from genotype counts.

    Chi-square uses the usual one-locus formula with expected counts from the
    allele frequencies estimated from the same counts. A population already in
    Hardy-Weinberg proportions has chi-square 0. This is a classroom check, not
    proof of equilibrium, and it is not medical advice.
    """
    hom_dom = _as_count(hom_dom, "AA")
    het = _as_count(het, "Aa")
    hom_rec = _as_count(hom_rec, "aa")
    n = hom_dom + het + hom_rec
    if n <= 0:
        raise HardyWeinbergError("population size must be greater than 0")
    p = Fraction(2 * hom_dom + het, 2 * n)
    q = 1 - p
    freq = _frequencies(p, q)
    expected = {
        "AA": freq["p2"] * n,
        "Aa": freq["two_pq"] * n,
        "aa": freq["q2"] * n,
    }
    observed = {"AA": hom_dom, "Aa": het, "aa": hom_rec}
    chi = Fraction(0)
    for key in ("AA", "Aa", "aa"):
        exp = expected[key]
        if exp == 0:
            if observed[key] != 0:
                raise HardyWeinbergError(f"expected count for {key} is 0")
            continue
        diff = Fraction(observed[key]) - exp
        chi += (diff * diff) / exp
    out = dict(freq)
    out.update({
        "n": n,
        "observed": observed,
        "expected": expected,
        "chi_square": chi,
        "label": "computed",
    })
    return out
