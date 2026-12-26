"""Constitutive gene-expression ODE calculator (systems biology).

Simple production-removal model (Alon, An Introduction to Systems
Biology, section 1.4; Lu, Numerical ReciPy, sections 2A and 2B):

    dX/dt = production - removal * X

Steady state:

    X* = production / removal

Exact solution from initial level X0:

    X(t) = X* + (X0 - X*) * exp(-removal * t)

One explicit Euler step of length dt:

    X(t + dt) = X(t) + dt * (production - removal * X(t))

Alon response time, the time to move halfway from the initial
level toward the final level:

    T_1/2 = ln(2) / removal

Exact Euler and steady-state values use fractions.Fraction.
The analytic trajectory and response time use math.exp and
math.log. Results are labelled "computed". On the science
evidence ladder that is at most simulated. This is classroom
systems-biology arithmetic for a lumped concentration, not a
lab measurement and not a design of a gene, protein, molecule,
pathogen, or organism.
"""
from __future__ import annotations

import math
from fractions import Fraction

# Lu, Numerical ReciPy, section 2A.1.
# g = 50 nM/min, k = 0.1 /min. Published steady state g/k = 500 nM.
RECIPY_PRODUCTION = Fraction(50)
RECIPY_REMOVAL = Fraction(1, 10)
RECIPY_X0 = Fraction(300)
RECIPY_STEADY_STATE = Fraction(500)

# Python for Synthetic Biology, chapter 10.
# beta = 4.0, gamma = 0.5, p0 = 0, dt = 0.1.
# Published Euler values: 0.40000, 0.78000, 1.14100, 1.48395.
# Published analytic values: 0.390165, 0.761301, 1.114336, 1.450154.
# Steady state beta/gamma = 8.
SYNTH_PRODUCTION = Fraction(4)
SYNTH_REMOVAL = Fraction(1, 2)
SYNTH_X0 = Fraction(0)
SYNTH_DT = Fraction(1, 10)
SYNTH_STEADY_STATE = Fraction(8)
SYNTH_EULER_T1 = Fraction(2, 5)
SYNTH_EULER_T2 = Fraction(39, 50)
SYNTH_EULER_T3 = Fraction(1141, 1000)
SYNTH_EULER_T4 = Fraction(29679, 20000)
SYNTH_ANALYTIC_T1 = 0.390165
SYNTH_ANALYTIC_T2 = 0.761301
SYNTH_ANALYTIC_T3 = 1.114336
SYNTH_ANALYTIC_T4 = 1.450154


class ConstitutiveExpressionError(ValueError):
    """Input cannot be used for a constitutive-expression calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise ConstitutiveExpressionError(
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
            raise ConstitutiveExpressionError(
                f"{name} is not a valid fraction"
            ) from exc
    raise ConstitutiveExpressionError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _as_time(value, name: str) -> float:
    if isinstance(value, bool):
        raise ConstitutiveExpressionError(f"{name} must be a real number")
    if isinstance(value, Fraction):
        number = float(value)
    elif isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        try:
            number = float(Fraction(value))
        except (ValueError, ZeroDivisionError) as exc:
            raise ConstitutiveExpressionError(
                f"{name} is not a valid number"
            ) from exc
    else:
        raise ConstitutiveExpressionError(f"{name} must be a real number")
    if not math.isfinite(number):
        raise ConstitutiveExpressionError(f"{name} must be finite")
    return number


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise ConstitutiveExpressionError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise ConstitutiveExpressionError(f"{name} must be greater than 0")
    return value


def _as_steps(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConstitutiveExpressionError("steps must be a non-negative integer")
    if value < 0:
        raise ConstitutiveExpressionError("steps must be a non-negative integer")
    return value


def rate(concentration, production, removal) -> dict:
    """Return the instantaneous rate dX/dt = production - removal * X."""
    concentration = _non_negative(
        _as_fraction(concentration, "concentration"), "concentration"
    )
    production = _non_negative(_as_fraction(production, "production"), "production")
    removal = _non_negative(_as_fraction(removal, "removal"), "removal")
    dx_dt = production - removal * concentration
    return {
        "concentration": concentration,
        "production": production,
        "removal": removal,
        "rate": dx_dt,
        "formula": "dX/dt = production - removal * X",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def euler_step(concentration, production, removal, dt) -> dict:
    """Advance one explicit Euler step of length dt."""
    dt = _positive(_as_fraction(dt, "dt"), "dt")
    current = rate(concentration, production, removal)
    next_concentration = current["concentration"] + dt * current["rate"]
    return {
        "concentration": current["concentration"],
        "production": current["production"],
        "removal": current["removal"],
        "dt": dt,
        "rate": current["rate"],
        "next_concentration": next_concentration,
        "formula": "X(t+dt) = X + dt (production - removal * X)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def euler_steps(concentration, production, removal, dt, steps) -> dict:
    """Apply the Euler step a whole number of times."""
    steps = _as_steps(steps)
    concentration = _non_negative(
        _as_fraction(concentration, "concentration"), "concentration"
    )
    history = [concentration]
    for _ in range(steps):
        stepped = euler_step(concentration, production, removal, dt)
        concentration = stepped["next_concentration"]
        history.append(concentration)
    return {
        "concentration0": history[0],
        "production": _non_negative(_as_fraction(production, "production"), "production"),
        "removal": _non_negative(_as_fraction(removal, "removal"), "removal"),
        "dt": _positive(_as_fraction(dt, "dt"), "dt"),
        "steps": steps,
        "concentration": concentration,
        "history": tuple(history),
        "formula": "X(t+dt) = X + dt (production - removal * X)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def steady_state(production, removal) -> dict:
    """Return the steady state X* = production / removal."""
    production = _non_negative(_as_fraction(production, "production"), "production")
    removal = _positive(_as_fraction(removal, "removal"), "removal")
    concentration = production / removal
    at_rest = rate(concentration, production, removal)
    return {
        "production": production,
        "removal": removal,
        "concentration": concentration,
        "rate": at_rest["rate"],
        "formula": "X* = production / removal",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def analytic(concentration0, production, removal, t) -> dict:
    """Return the exact trajectory X(t) = X* + (X0 - X*) exp(-removal t)."""
    concentration0 = _non_negative(
        _as_fraction(concentration0, "concentration0"), "concentration0"
    )
    rest = steady_state(production, removal)
    t = _as_time(t, "t")
    if t < 0:
        raise ConstitutiveExpressionError("t must be 0 or greater")
    removal_f = float(rest["removal"])
    x0 = float(concentration0)
    x_star = float(rest["concentration"])
    concentration = x_star + (x0 - x_star) * math.exp(-removal_f * t)
    return {
        "concentration0": concentration0,
        "production": rest["production"],
        "removal": rest["removal"],
        "t": t,
        "steady_state": rest["concentration"],
        "concentration": concentration,
        "formula": "X(t) = X* + (X0 - X*) exp(-removal * t)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def response_time(removal) -> dict:
    """Return Alon's response time T_1/2 = ln(2) / removal."""
    removal = _positive(_as_fraction(removal, "removal"), "removal")
    half_time = math.log(2.0) / float(removal)
    return {
        "removal": removal,
        "response_time": half_time,
        "formula": "T_1/2 = ln(2) / removal",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
