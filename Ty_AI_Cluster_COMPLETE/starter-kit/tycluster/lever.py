"""Biomechanics lever calculator.

Static equilibrium of a rigid lever (OpenStax College Physics 2e,
section 9.6; Body Physics 2.0, Body Levers):

    torque = lever_arm * force * sin(theta)

    F_effort * effort_arm = F_load * load_arm

    mechanical_advantage = effort_arm / load_arm

Two-load elbow (OpenStax Example 9.4), pivot at the elbow so the
joint force has zero torque:

    F_B = (r2 * w_a + r3 * w_b) / r1

    F_E = F_B - (w_a + w_b)

Values use fractions.Fraction so textbook integer and decimal
inputs stay exact. Results are labelled "computed". On the
science evidence ladder that is at most simulated. This is
classroom biomechanics arithmetic for a simplified lever, not a
lab measurement, not medical advice, and it does not design
proteins, molecules, pathogens, or organisms. No personal or
biometric measurements are used.
"""
from __future__ import annotations

from fractions import Fraction

# OpenStax College Physics 2e, section 9.6, Example 9.4.
# Biceps attachment r1 = 0.0400 m, forearm centre of gravity
# r2 = 0.160 m, load r3 = 0.380 m. Forearm mass 2.50 kg, load
# 4.00 kg, g = 9.80 m/s^2. Published biceps force F_B = 470 N.
# Combined weight 63.7 N. Published ratio 7.38. Published elbow
# joint force F_E = 407 N.
OPENSTAX_G = Fraction(49, 5)
OPENSTAX_BICEPS_ARM_M = Fraction(4, 100)
OPENSTAX_FOREARM_ARM_M = Fraction(16, 100)
OPENSTAX_LOAD_ARM_M = Fraction(38, 100)
OPENSTAX_FOREARM_MASS_KG = Fraction(5, 2)
OPENSTAX_LOAD_MASS_KG = Fraction(4)
OPENSTAX_BICEPS_FORCE_N = Fraction(470)
OPENSTAX_COMBINED_WEIGHT_N = Fraction(637, 10)
OPENSTAX_FORCE_RATIO = Fraction(738, 100)
OPENSTAX_ELBOW_FORCE_N = Fraction(407)

# Body Physics 2.0, Body Levers. Effort arm 1.5 in, load arm
# 13.0 in, load 50 lb. Published biceps tension 433 lb.
# Mechanical advantage = effort arm / load arm = 1.5 / 13.0.
BODY_PHYSICS_EFFORT_ARM_IN = Fraction(3, 2)
BODY_PHYSICS_LOAD_ARM_IN = Fraction(13)
BODY_PHYSICS_LOAD_LB = Fraction(50)
BODY_PHYSICS_BICEPS_LB = Fraction(433)
BODY_PHYSICS_MECHANICAL_ADVANTAGE = Fraction(3, 26)


class LeverError(ValueError):
    """Input cannot be used for a lever calculation."""


def _as_fraction(value, name: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        raise LeverError(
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
            raise LeverError(f"{name} is not a valid fraction") from exc
    raise LeverError(
        f"{name} must be an int, Fraction, or fraction string"
    )


def _non_negative(value: Fraction, name: str) -> Fraction:
    if value < 0:
        raise LeverError(f"{name} must be 0 or greater")
    return value


def _positive(value: Fraction, name: str) -> Fraction:
    if value <= 0:
        raise LeverError(f"{name} must be greater than 0")
    return value


def torque(lever_arm, force, sin_theta=1) -> dict:
    """Return torque = lever_arm * force * sin(theta)."""
    lever_arm = _non_negative(_as_fraction(lever_arm, "lever_arm"), "lever_arm")
    force = _non_negative(_as_fraction(force, "force"), "force")
    sin_theta = _as_fraction(sin_theta, "sin_theta")
    if sin_theta < 0 or sin_theta > 1:
        raise LeverError("sin_theta must be between 0 and 1 inclusive")
    value = lever_arm * force * sin_theta
    return {
        "torque": value,
        "lever_arm": lever_arm,
        "force": force,
        "sin_theta": sin_theta,
        "formula": "torque = lever_arm * force * sin(theta)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def mechanical_advantage(effort_arm, load_arm) -> dict:
    """Return mechanical advantage = effort_arm / load_arm."""
    effort_arm = _positive(_as_fraction(effort_arm, "effort_arm"), "effort_arm")
    load_arm = _positive(_as_fraction(load_arm, "load_arm"), "load_arm")
    advantage = effort_arm / load_arm
    return {
        "mechanical_advantage": advantage,
        "effort_arm": effort_arm,
        "load_arm": load_arm,
        "formula": "mechanical_advantage = effort_arm / load_arm",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def effort_from_load(load_force, effort_arm, load_arm) -> dict:
    """Return the effort that balances one load: F_e = F_l * r_l / r_e."""
    load_force = _non_negative(_as_fraction(load_force, "load_force"), "load_force")
    advantage = mechanical_advantage(effort_arm, load_arm)
    effort_force = load_force * advantage["load_arm"] / advantage["effort_arm"]
    return {
        "effort_force": effort_force,
        "load_force": load_force,
        "effort_arm": advantage["effort_arm"],
        "load_arm": advantage["load_arm"],
        "mechanical_advantage": advantage["mechanical_advantage"],
        "formula": "F_effort = F_load * load_arm / effort_arm",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def two_load_effort(effort_arm, arm_1, force_1, arm_2, force_2) -> dict:
    """Return the effort that balances two loads about one pivot.

    F_effort = (arm_1 * force_1 + arm_2 * force_2) / effort_arm
    """
    effort_arm = _positive(_as_fraction(effort_arm, "effort_arm"), "effort_arm")
    arm_1 = _non_negative(_as_fraction(arm_1, "arm_1"), "arm_1")
    force_1 = _non_negative(_as_fraction(force_1, "force_1"), "force_1")
    arm_2 = _non_negative(_as_fraction(arm_2, "arm_2"), "arm_2")
    force_2 = _non_negative(_as_fraction(force_2, "force_2"), "force_2")
    load_torque = arm_1 * force_1 + arm_2 * force_2
    effort_force = load_torque / effort_arm
    return {
        "effort_force": effort_force,
        "effort_arm": effort_arm,
        "arm_1": arm_1,
        "force_1": force_1,
        "arm_2": arm_2,
        "force_2": force_2,
        "load_torque": load_torque,
        "formula": "F_effort = (arm_1 * force_1 + arm_2 * force_2) / effort_arm",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def joint_force(effort_force, total_weight) -> dict:
    """Return the elbow joint force F_E = F_B - total_weight.

    This identity holds for the OpenStax Example 9.4 geometry, where
    the biceps pull up and the joint and weights pull down.
    """
    effort_force = _non_negative(
        _as_fraction(effort_force, "effort_force"), "effort_force"
    )
    total_weight = _non_negative(
        _as_fraction(total_weight, "total_weight"), "total_weight"
    )
    if effort_force < total_weight:
        raise LeverError("effort_force must be at least total_weight")
    value = effort_force - total_weight
    return {
        "joint_force": value,
        "effort_force": effort_force,
        "total_weight": total_weight,
        "formula": "F_joint = F_effort - total_weight",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def weight_from_mass(mass, g=OPENSTAX_G) -> dict:
    """Return weight = mass * g."""
    mass = _non_negative(_as_fraction(mass, "mass"), "mass")
    g = _positive(_as_fraction(g, "g"), "g")
    weight = mass * g
    return {
        "weight": weight,
        "mass": mass,
        "g": g,
        "formula": "weight = mass * g",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
