"""Tissue heat-balance calculator.

Conductive heat flow through a tissue slab (Fourier; OpenStax
College Physics 2e, equation 14.26):

    P = k * A * (T_hot - T_cold) / d

Heat stored in tissue (OpenStax equation 14.2):

    Q = m * c * delta_T

Lumped tissue heat balance while metabolic heat continues:

    storage_rate = metabolic_power - heat_loss_power

    dT/dt = storage_rate / (m * c)

Required heat-loss rate to change temperature from T_start to
T_end in time t while producing metabolic_power:

    heat_loss = metabolic_power + m * c * (T_start - T_end) / t

Inputs must use SI units: conductivity in W/(m C), area in m^2,
thickness in m, mass in kg, specific heat in J/(kg C), power in W,
time in s. Results are labelled "computed". On the science evidence
ladder that is at most simulated. This is classroom biophysics
arithmetic, not a lab measurement, not medical advice, and it does
not design proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

# OpenStax College Physics 2e, Table 14.3: fatty tissue (without
# blood) thermal conductivity 0.2 J/s m C.
OPENSTAX_FATTY_TISSUE_K_W_M_C = 0.2

# OpenStax College Physics 2e, Table 14.1: human body (average at
# 37 C) specific heat 3500 J/(kg C).
OPENSTAX_HUMAN_BODY_C_J_KG_C = 3500.0

# OpenStax College Physics 2e, Table 14.1: water specific heat
# 4186 J/(kg C), so 1.000 kcal = 4186 J.
OPENSTAX_KCAL_TO_J = 4186.0

# Chapter 14 answer key, problem 32: core 37.0 C, skin 34.0 C,
# tissue thickness 1.00 cm, surface area 1.40 m^2. Published
# conduction rate 84.0 W.
OPENSTAX_CORE_TEMP_C = 37.0
OPENSTAX_SKIN_TEMP_C = 34.0
OPENSTAX_TISSUE_THICKNESS_M = 0.0100
OPENSTAX_BODY_AREA_M2 = 1.40
OPENSTAX_BODY_CONDUCTION_W = 84.0

# Chapter 14 answer key, problem 44: tissue thickness 3.00 cm,
# temperature change 2.00 C, skin area 1.50 m^2. Published
# conduction rate 20.0 W, which is 17.2% of 2400 kcal per day.
OPENSTAX_PROBLEM44_THICKNESS_M = 0.0300
OPENSTAX_PROBLEM44_DELTA_T_C = 2.00
OPENSTAX_PROBLEM44_AREA_M2 = 1.50
OPENSTAX_PROBLEM44_CONDUCTION_W = 20.0
OPENSTAX_PROBLEM44_INTAKE_KCAL_DAY = 2400.0
OPENSTAX_PROBLEM44_PERCENT = 17.2

# Chapter 14 answer key, problem 9: 80.0 kg person at 40.0 C must
# transfer heat at 617 W to reach 37.0 C in 30.0 min while the
# body continues to produce 150 W.
OPENSTAX_EXERCISE_MASS_KG = 80.0
OPENSTAX_EXERCISE_T_START_C = 40.0
OPENSTAX_EXERCISE_T_END_C = 37.0
OPENSTAX_EXERCISE_TIME_S = 30.0 * 60.0
OPENSTAX_EXERCISE_METABOLIC_W = 150.0
OPENSTAX_EXERCISE_HEAT_LOSS_W = 617.0


class TissueHeatError(ValueError):
    """Input cannot be used for a tissue heat-balance calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TissueHeatError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise TissueHeatError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise TissueHeatError(f"{name} must be a positive number")
    return number


def conduction_power(conductivity, area, t_hot, t_cold, thickness) -> dict:
    """Return conductive heat-flow rate P = k A (T_hot - T_cold) / d.

    Equal temperatures give P = 0. A negative result means heat
    flows from the named cold side toward the named hot side.
    """
    conductivity = _as_positive_float(conductivity, "conductivity")
    area = _as_positive_float(area, "area")
    thickness = _as_positive_float(thickness, "thickness")
    t_hot = _as_finite_float(t_hot, "t_hot")
    t_cold = _as_finite_float(t_cold, "t_cold")
    delta_t = t_hot - t_cold
    power = conductivity * area * delta_t / thickness
    return {
        "power": power,
        "conductivity": conductivity,
        "area": area,
        "t_hot": t_hot,
        "t_cold": t_cold,
        "delta_t": delta_t,
        "thickness": thickness,
        "formula": "P = k * A * (T_hot - T_cold) / d",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def stored_heat(mass, specific_heat, delta_t) -> dict:
    """Return heat Q = m c delta_T stored by a temperature change."""
    mass = _as_positive_float(mass, "mass")
    specific_heat = _as_positive_float(specific_heat, "specific_heat")
    delta_t = _as_finite_float(delta_t, "delta_t")
    heat = mass * specific_heat * delta_t
    return {
        "heat": heat,
        "mass": mass,
        "specific_heat": specific_heat,
        "delta_t": delta_t,
        "formula": "Q = m * c * delta_T",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def heat_balance(metabolic_power, heat_loss_power, mass, specific_heat) -> dict:
    """Return lumped storage rate and temperature-change rate.

    storage_rate = metabolic_power - heat_loss_power
    dT/dt = storage_rate / (m * c)
    """
    metabolic_power = _as_finite_float(metabolic_power, "metabolic_power")
    heat_loss_power = _as_finite_float(heat_loss_power, "heat_loss_power")
    mass = _as_positive_float(mass, "mass")
    specific_heat = _as_positive_float(specific_heat, "specific_heat")
    storage_rate = metabolic_power - heat_loss_power
    temperature_rate = storage_rate / (mass * specific_heat)
    return {
        "storage_rate": storage_rate,
        "temperature_rate": temperature_rate,
        "metabolic_power": metabolic_power,
        "heat_loss_power": heat_loss_power,
        "mass": mass,
        "specific_heat": specific_heat,
        "formula": "storage_rate = metabolic_power - heat_loss_power",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def required_heat_loss_power(
    mass,
    specific_heat,
    t_start,
    t_end,
    time_s,
    metabolic_power,
) -> dict:
    """Return the heat-loss rate that reaches T_end in time_s.

    heat_loss = metabolic_power + m * c * (T_start - T_end) / t
    """
    mass = _as_positive_float(mass, "mass")
    specific_heat = _as_positive_float(specific_heat, "specific_heat")
    time_s = _as_positive_float(time_s, "time_s")
    t_start = _as_finite_float(t_start, "t_start")
    t_end = _as_finite_float(t_end, "t_end")
    metabolic_power = _as_finite_float(metabolic_power, "metabolic_power")
    stored = stored_heat(mass, specific_heat, t_start - t_end)
    heat_loss = metabolic_power + stored["heat"] / time_s
    return {
        "heat_loss_power": heat_loss,
        "stored_heat": stored["heat"],
        "mass": mass,
        "specific_heat": specific_heat,
        "t_start": t_start,
        "t_end": t_end,
        "time_s": time_s,
        "metabolic_power": metabolic_power,
        "formula": (
            "heat_loss = metabolic_power + m * c * (T_start - T_end) / t"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def conduction_share_of_daily_intake(
    conduction_power_w,
    intake_kcal_per_day,
    kcal_to_j=OPENSTAX_KCAL_TO_J,
) -> dict:
    """Return daily conduction energy as a percent of food intake."""
    conduction_power_w = _as_finite_float(
        conduction_power_w, "conduction_power_w"
    )
    intake_kcal_per_day = _as_positive_float(
        intake_kcal_per_day, "intake_kcal_per_day"
    )
    kcal_to_j = _as_positive_float(kcal_to_j, "kcal_to_j")
    daily_conduction_j = conduction_power_w * 86400.0
    intake_j = intake_kcal_per_day * kcal_to_j
    percent = 100.0 * daily_conduction_j / intake_j
    return {
        "percent": percent,
        "daily_conduction_j": daily_conduction_j,
        "intake_j": intake_j,
        "conduction_power_w": conduction_power_w,
        "intake_kcal_per_day": intake_kcal_per_day,
        "kcal_to_j": kcal_to_j,
        "formula": "percent = 100 * (P * 86400) / (intake_kcal * 4186)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
