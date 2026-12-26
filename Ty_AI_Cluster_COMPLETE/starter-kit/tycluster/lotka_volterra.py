"""Lotka-Volterra predator-prey ecology calculator.

Classic two-species Lotka-Volterra equations (Lotka 1925; Volterra
1926; Jones, BB512 Population Biology and Evolution, chapter 22):

    dH/dt = r H - a H P

    dP/dt = c H P - d P

One explicit Euler ecology step of length dt:

    H(t + dt) = H(t) + dt * (r H - a H P)

    P(t + dt) = P(t) + dt * (c H P - d P)

Coexistence equilibrium of the continuous model:

    H* = d / c

    P* = r / a

Values use fractions.Fraction so textbook integer and decimal
inputs stay exact. Results are labelled "computed". On the
science evidence ladder that is at most simulated. This is
classroom ecology arithmetic, not a field count and not a
forecast of a real species. It does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# Jones, BB512 Population Biology and Evolution, chapter 22.
# Worksheet parameters: r = 0.25, a = 0.01, c = 0.00008, d = 0.1,
# H(0) = 1000, P(0) = 20, dt = 1.
# Published checks: time 1 gives H = 1050 and P = 19.6;
# time 2 gives H = 1106.7 and P = 19.286.
# Equilibrium: H* = d/c = 1250, P* = r/a = 25.
BB512_PREY_GROWTH = Fraction(1, 4)
BB512_ATTACK_RATE = Fraction(1, 100)
BB512_CONVERSION = Fraction(8, 100000)
BB512_PREDATOR_DEATH = Fraction(1, 10)
BB512_PREY0 = Fraction(1000)
BB512_PREDATOR0 = Fraction(20)
BB512_DT = Fraction(1)
BB512_TIME1_PREY = Fraction(1050)
BB512_TIME1_PREDATOR = Fraction(196, 10)
BB512_TIME2_PREY = Fraction(11067, 10)
BB512_TIME2_PREDATOR_PUBLISHED = Fraction(19286, 1000)
BB512_EQUILIBRIUM_PREY = Fraction(1250)
BB512_EQUILIBRIUM_PREDATOR = Fraction(25)

# Nam Sun Wang, University of Maryland CHBE 250, Predator-Prey Dynamics.
# a = 2, b = 2, c = 1, d = 1, r(0) = 3, f(0) = 2, Euler h = 0.1.
# Published slopes: dr/dt = -6, df/dt = 4.
# Published Euler values: r(0.1) = 2.4, f(0.1) = 2.4.
UMD_PREY_GROWTH = Fraction(2)
UMD_ATTACK_RATE = Fraction(2)
UMD_CONVERSION = Fraction(1)
UMD_PREDATOR_DEATH = Fraction(1)
UMD_PREY0 = Fraction(3)
UMD_PREDATOR0 = Fraction(2)
UMD_DT = Fraction(1, 10)
UMD_PREY_SLOPE = Fraction(-6)
UMD_PREDATOR_SLOPE = Fraction(4)
UMD_TIME_H_PREY = Fraction(24, 10)
UMD_TIME_H_PREDATOR = Fraction(24, 10)


class LotkaVolterraError(ValueError):
    """Input cannot be used for a Lotka-Volterra calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise LotkaVolterraError(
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
            raise LotkaVolterraError(f"{name} is not a valid fraction") from exc
    raise LotkaVolterraError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise LotkaVolterraError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise LotkaVolterraError(f"{name} must be greater than 0")
    return value


def _as_steps(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise LotkaVolterraError("steps must be a non-negative integer")
    if value < 0:
        raise LotkaVolterraError("steps must be a non-negative integer")
    return value


def rates(
    prey,
    predator,
    prey_growth,
    attack_rate,
    conversion,
    predator_death,
) -> dict:
    """Return the instantaneous Lotka-Volterra rates dH/dt and dP/dt."""
    prey = _non_negative(_as_fraction(prey, "prey"), "prey")
    predator = _non_negative(_as_fraction(predator, "predator"), "predator")
    prey_growth = _as_fraction(prey_growth, "prey_growth")
    attack_rate = _non_negative(_as_fraction(attack_rate, "attack_rate"), "attack_rate")
    conversion = _non_negative(_as_fraction(conversion, "conversion"), "conversion")
    predator_death = _as_fraction(predator_death, "predator_death")
    prey_rate = prey_growth * prey - attack_rate * prey * predator
    predator_rate = conversion * prey * predator - predator_death * predator
    return {
        "prey": prey,
        "predator": predator,
        "prey_growth": prey_growth,
        "attack_rate": attack_rate,
        "conversion": conversion,
        "predator_death": predator_death,
        "prey_rate": prey_rate,
        "predator_rate": predator_rate,
        "formula": "dH/dt = r H - a H P; dP/dt = c H P - d P",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def euler_step(
    prey,
    predator,
    prey_growth,
    attack_rate,
    conversion,
    predator_death,
    dt,
) -> dict:
    """Advance one explicit Euler ecology step of length dt."""
    dt = _positive(_as_fraction(dt, "dt"), "dt")
    current = rates(
        prey,
        predator,
        prey_growth,
        attack_rate,
        conversion,
        predator_death,
    )
    next_prey = current["prey"] + dt * current["prey_rate"]
    next_predator = current["predator"] + dt * current["predator_rate"]
    return {
        "prey": current["prey"],
        "predator": current["predator"],
        "prey_growth": current["prey_growth"],
        "attack_rate": current["attack_rate"],
        "conversion": current["conversion"],
        "predator_death": current["predator_death"],
        "dt": dt,
        "prey_rate": current["prey_rate"],
        "predator_rate": current["predator_rate"],
        "next_prey": next_prey,
        "next_predator": next_predator,
        "formula": (
            "H(t+dt) = H + dt (r H - a H P); "
            "P(t+dt) = P + dt (c H P - d P)"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def euler_steps(
    prey,
    predator,
    prey_growth,
    attack_rate,
    conversion,
    predator_death,
    dt,
    steps,
) -> dict:
    """Apply the Euler ecology step a whole number of times."""
    steps = _as_steps(steps)
    prey = _non_negative(_as_fraction(prey, "prey"), "prey")
    predator = _non_negative(_as_fraction(predator, "predator"), "predator")
    history = [(prey, predator)]
    for _ in range(steps):
        stepped = euler_step(
            prey,
            predator,
            prey_growth,
            attack_rate,
            conversion,
            predator_death,
            dt,
        )
        prey = stepped["next_prey"]
        predator = stepped["next_predator"]
        history.append((prey, predator))
    return {
        "prey0": history[0][0],
        "predator0": history[0][1],
        "prey_growth": _as_fraction(prey_growth, "prey_growth"),
        "attack_rate": _as_fraction(attack_rate, "attack_rate"),
        "conversion": _as_fraction(conversion, "conversion"),
        "predator_death": _as_fraction(predator_death, "predator_death"),
        "dt": _positive(_as_fraction(dt, "dt"), "dt"),
        "steps": steps,
        "prey": prey,
        "predator": predator,
        "history": tuple(history),
        "formula": (
            "H(t+dt) = H + dt (r H - a H P); "
            "P(t+dt) = P + dt (c H P - d P)"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def equilibrium(prey_growth, attack_rate, conversion, predator_death) -> dict:
    """Return the coexistence equilibrium H* = d/c, P* = r/a."""
    prey_growth = _as_fraction(prey_growth, "prey_growth")
    attack_rate = _positive(_as_fraction(attack_rate, "attack_rate"), "attack_rate")
    conversion = _positive(_as_fraction(conversion, "conversion"), "conversion")
    predator_death = _as_fraction(predator_death, "predator_death")
    prey_star = predator_death / conversion
    predator_star = prey_growth / attack_rate
    at_rest = rates(
        prey_star,
        predator_star,
        prey_growth,
        attack_rate,
        conversion,
        predator_death,
    )
    return {
        "prey_growth": prey_growth,
        "attack_rate": attack_rate,
        "conversion": conversion,
        "predator_death": predator_death,
        "prey": prey_star,
        "predator": predator_star,
        "prey_rate": at_rest["prey_rate"],
        "predator_rate": at_rest["predator_rate"],
        "formula": "H* = d / c; P* = r / a",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
