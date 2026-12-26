"""Poiseuille laminar-flow calculator.

Steady laminar flow of a Newtonian fluid in a rigid cylindrical tube
(Poiseuille 1846; OpenStax College Physics, section 12.4):

    R = 8 * eta * l / (pi * r^4)

    Q = (P2 - P1) * pi * r^4 / (8 * eta * l)

    P2 - P1 = R * Q

Doubling the radius decreases resistance by 2^4 = 16. Flow scales
with the fourth power of the radius.

Inputs must use consistent SI units: viscosity in Pa s, length and
radius in m, pressure in Pa, flow in m^3/s. Results are labelled
"computed". On the science evidence ladder that is at most simulated.
This is classroom biophysics arithmetic, not a lab measurement, not
medical advice, and it does not design proteins, molecules, pathogens,
or organisms.
"""
from __future__ import annotations

import math

# OpenStax College Physics 2e, section 12.4, Example 12.8:
# IV saline, Q = 0.120 cm^3/s, needle radius 0.150 mm, length 2.50 cm,
# viscosity of water 1.00e-3 N s/m^2, vein gauge pressure 8.00 mm Hg
# = 1.066e3 N/m^2. Published entrance pressure P2 = 1.62e4 N/m^2.
OPENSTAX_IV_FLOW_M3_S = 1.20e-7
OPENSTAX_IV_RADIUS_M = 0.150e-3
OPENSTAX_IV_LENGTH_M = 2.50e-2
OPENSTAX_WATER_VISCOSITY_PA_S = 1.00e-3
OPENSTAX_VEIN_PRESSURE_PA = 1.066e3
OPENSTAX_IV_ENTRANCE_PRESSURE_PA = 1.62e4

# Same section: doubling the radius decreases resistance by 16.
OPENSTAX_DOUBLE_RADIUS_RESISTANCE_FACTOR = 16.0

# Example 12.7: half flow at constant pressure, length, and viscosity
# gives r2 = (0.5)^0.25 r1 = 0.841 r1.
OPENSTAX_HALF_FLOW_RADIUS_RATIO = 0.841

# Same section: a 5% radius decrease reduces flow to about
# (0.95)^4 = 0.81 of its original value.
OPENSTAX_RADIUS_95_FLOW_FACTOR = 0.81


class PoiseuilleError(ValueError):
    """Input cannot be used for a Poiseuille calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PoiseuilleError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise PoiseuilleError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise PoiseuilleError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number < 0:
        raise PoiseuilleError(f"{name} must be a non-negative number")
    return number


def poiseuille_resistance(viscosity, length, radius) -> dict:
    """Return hydraulic resistance R = 8 eta l / (pi r^4)."""
    viscosity = _as_positive_float(viscosity, "viscosity")
    length = _as_positive_float(length, "length")
    radius = _as_positive_float(radius, "radius")
    resistance = 8.0 * viscosity * length / (math.pi * radius ** 4)
    return {
        "resistance": resistance,
        "viscosity": viscosity,
        "length": length,
        "radius": radius,
        "formula": "R = 8 * eta * l / (pi * r^4)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def poiseuille_flow_rate(pressure_drop, viscosity, length, radius) -> dict:
    """Return volume flow Q from a pressure drop.

    pressure_drop may be 0, which gives Q = 0. Negative pressure drop
    is refused; reverse the tube ends instead.
    """
    pressure_drop = _as_non_negative_float(pressure_drop, "pressure_drop")
    resistance = poiseuille_resistance(viscosity, length, radius)
    flow = pressure_drop / resistance["resistance"]
    mean_velocity = flow / (math.pi * resistance["radius"] ** 2)
    return {
        "flow": flow,
        "mean_velocity": mean_velocity,
        "pressure_drop": pressure_drop,
        "resistance": resistance["resistance"],
        "viscosity": resistance["viscosity"],
        "length": resistance["length"],
        "radius": resistance["radius"],
        "formula": "Q = (P2 - P1) * pi * r^4 / (8 * eta * l)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def poiseuille_pressure_drop(flow, viscosity, length, radius) -> dict:
    """Return the pressure drop P2 - P1 = R Q for a given flow.

    flow may be 0, which gives a zero pressure drop.
    """
    flow = _as_non_negative_float(flow, "flow")
    resistance = poiseuille_resistance(viscosity, length, radius)
    pressure_drop = resistance["resistance"] * flow
    mean_velocity = flow / (math.pi * resistance["radius"] ** 2)
    return {
        "pressure_drop": pressure_drop,
        "flow": flow,
        "mean_velocity": mean_velocity,
        "resistance": resistance["resistance"],
        "viscosity": resistance["viscosity"],
        "length": resistance["length"],
        "radius": resistance["radius"],
        "formula": "P2 - P1 = R * Q",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def radius_ratio_for_flow_ratio(flow_ratio) -> dict:
    """Return r2/r1 = (Q2/Q1)^(1/4) at constant pressure, length, viscosity."""
    flow_ratio = _as_positive_float(flow_ratio, "flow_ratio")
    radius_ratio = flow_ratio ** 0.25
    return {
        "radius_ratio": radius_ratio,
        "flow_ratio": flow_ratio,
        "formula": "r2/r1 = (Q2/Q1)^(1/4)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
