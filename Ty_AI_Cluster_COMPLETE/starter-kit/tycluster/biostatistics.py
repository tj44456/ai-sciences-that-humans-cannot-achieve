"""Biostatistics mean and sample-variance calculator.

Sample mean and unbiased sample variance for a finite numeric sample
(OpenStax Introductory Statistics 2e; standard biostatistics):

    mean = (sum of observations) / n

    sample_variance = sum((x_i - mean)^2) / (n - 1)

The sample variance uses the n - 1 divisor. Values use
fractions.Fraction so textbook integer and decimal inputs stay exact.
Results are labelled "computed". On the science evidence ladder that
is at most simulated. This is classroom biostatistics arithmetic on
published plant measurements, not a field survey, not personal or
biometric data, not medical advice, and it does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax, Introductory Statistics 2e, section 13.3, Example 13.4,
# Table 13.9 and Table 13.10. Bean-plant heights in inches.
# Tommy: 24, 21, 23, 30, 23; published sample mean 24.2 and
# sample variance 11.7.
# Tara: 25, 31, 23, 20, 28; published sample mean 25.4 and
# sample variance 18.3.
# Nick: 23, 27, 22, 30, 20; published sample mean 24.4 and
# sample variance 16.3.
OPENSTAX_TOMMY_HEIGHTS = (24, 21, 23, 30, 23)
OPENSTAX_TARA_HEIGHTS = (25, 31, 23, 20, 28)
OPENSTAX_NICK_HEIGHTS = (23, 27, 22, 30, 20)
OPENSTAX_TOMMY_MEAN = Fraction(242, 10)
OPENSTAX_TARA_MEAN = Fraction(254, 10)
OPENSTAX_NICK_MEAN = Fraction(244, 10)
OPENSTAX_TOMMY_VARIANCE = Fraction(117, 10)
OPENSTAX_TARA_VARIANCE = Fraction(183, 10)
OPENSTAX_NICK_VARIANCE = Fraction(163, 10)


class BiostatisticsError(ValueError):
    """Input cannot be used for a mean or sample-variance calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise BiostatisticsError(
            f"{name} must be an int, Fraction, or fraction string"
        )
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise BiostatisticsError(f"{name} is not a valid fraction") from exc
    raise BiostatisticsError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _as_sample(values, minimum: int) -> tuple[Fraction, ...]:
    if isinstance(values, (str, bytes)) or not isinstance(values, (list, tuple)):
        raise BiostatisticsError("sample must be a list or tuple of numbers")
    if len(values) < minimum:
        raise BiostatisticsError(
            f"sample must contain at least {minimum} observation"
            + ("s" if minimum != 1 else "")
        )
    return tuple(
        _as_fraction(value, f"observation {index}")
        for index, value in enumerate(values)
    )


def sample_mean(values) -> dict:
    """Return the exact sample mean of a non-empty numeric sample."""
    sample = _as_sample(values, 1)
    n = len(sample)
    total = sum(sample, Fraction(0))
    mean = total / n
    return {
        "n": n,
        "sum": total,
        "mean": mean,
        "observations": sample,
        "formula": "mean = (sum of observations) / n",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def sample_variance(values) -> dict:
    """Return the exact unbiased sample variance with divisor n - 1."""
    sample = _as_sample(values, 2)
    mean_result = sample_mean(sample)
    mean = mean_result["mean"]
    sum_squares = sum((value - mean) ** 2 for value in sample)
    variance = sum_squares / (mean_result["n"] - 1)
    return {
        "n": mean_result["n"],
        "sum": mean_result["sum"],
        "mean": mean,
        "sum_squares": sum_squares,
        "sample_variance": variance,
        "observations": sample,
        "formula": "sample_variance = sum((x_i - mean)^2) / (n - 1)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def summarize(values) -> dict:
    """Return the sample mean and sample variance together."""
    variance = sample_variance(values)
    return {
        "n": variance["n"],
        "sum": variance["sum"],
        "mean": variance["mean"],
        "sum_squares": variance["sum_squares"],
        "sample_variance": variance["sample_variance"],
        "observations": variance["observations"],
        "formula": (
            "mean = (sum of observations) / n; "
            "sample_variance = sum((x_i - mean)^2) / (n - 1)"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
