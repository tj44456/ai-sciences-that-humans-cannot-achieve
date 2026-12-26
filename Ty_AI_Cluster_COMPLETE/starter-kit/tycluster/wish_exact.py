"""F178: exact integer, rational, and interval arithmetic.

Values stay as integers or fractions. Interval results keep the exact bounds.
This module does not use binary floating point, does not treat mock output as
finished work, and does not change tysbox.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from fractions import Fraction

WISH_ID = "F178"
WISH_TEXT = (
    "Do exact calculations with integers, rationals and interval arithmetic "
    "(Julia-style)."
)


class ExactError(ValueError):
    """The exact-arithmetic request cannot be completed."""


def exact_number(value) -> Fraction:
    """Parse an integer, rational string, Decimal, or Fraction. Refuse float."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ExactError("exact arithmetic refuses binary floating point")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, Fraction):
        return value
    if isinstance(value, Decimal):
        return Fraction(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise ExactError("exact number is empty")
        try:
            if "/" in text:
                return Fraction(text)
            return Fraction(Decimal(text))
        except (InvalidOperation, ValueError, ZeroDivisionError) as exc:
            raise ExactError(f"exact number does not parse: {value}") from exc
    raise ExactError("exact number must be an integer, rational, or decimal string")


def _interval(bounds) -> tuple[Fraction, Fraction]:
    if not isinstance(bounds, (list, tuple)) or len(bounds) != 2:
        raise ExactError("interval must have a low bound and a high bound")
    low = exact_number(bounds[0])
    high = exact_number(bounds[1])
    if low > high:
        raise ExactError("interval low bound is above the high bound")
    return low, high


def _report(label: str, result) -> dict:
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": label,
        "done": False,
        "mock_output_accepted": False,
        "result": result,
        "note": (
            "F178 computes with integers, rationals, and intervals. This result "
            "is not a finished wish, and mock output does not make it done."
        ),
    }


def add_exact(left, right) -> dict:
    """Add two exact numbers and return the rational result."""
    total = exact_number(left) + exact_number(right)
    return _report("exact_sum", str(total))


def multiply_exact(left, right) -> dict:
    """Multiply two exact numbers and return the rational result."""
    product = exact_number(left) * exact_number(right)
    return _report("exact_product", str(product))


def add_intervals(left, right) -> dict:
    """Add two intervals and keep the exact bounds."""
    left_low, left_high = _interval(left)
    right_low, right_high = _interval(right)
    return _report(
        "interval_sum",
        [str(left_low + right_low), str(left_high + right_high)],
    )


def multiply_intervals(left, right) -> dict:
    """Multiply two intervals and keep the exact bounds."""
    left_low, left_high = _interval(left)
    right_low, right_high = _interval(right)
    products = (
        left_low * right_low,
        left_low * right_high,
        left_high * right_low,
        left_high * right_high,
    )
    return _report("interval_product", [str(min(products)), str(max(products))])


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F178 tool never does either."""
    return False
