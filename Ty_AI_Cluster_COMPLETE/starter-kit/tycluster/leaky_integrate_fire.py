"""Leaky integrate-and-fire neuron calculator.

Passive membrane (Gerstner and Kistler, Spiking Neuron Models,
equation 4.3; Gerstner, Kistler, Naud, and Paninski, Neuronal
Dynamics, equation 1.5):

    tau_m * du/dt = -(u - u_rest) + R * I

Exact constant-current solution from initial voltage u0:

    u_inf = u_rest + R * I
    u(t) = u_inf + (u0 - u_inf) * exp(-t / tau_m)

When u reaches threshold theta, a spike is recorded and the
voltage is reset to u_reset. With an absolute refractory period
t_ref, the constant-current interspike interval is

    T = t_ref + tau_m * ln((u_inf - u_reset) / (u_inf - theta))

provided u_inf > theta. The mean firing rate is 1 / T.

Rheobase current, the smallest constant current that can reach
threshold:

    I_rh = (theta - u_rest) / R

Inputs must use consistent units. Results are labelled
"computed". On the science evidence ladder that is at most
simulated. This is classroom neuroscience arithmetic, not a lab
measurement, not medical advice, and it does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

# Gerstner and Kistler, Spiking Neuron Models, Fig. 4.2:
# R = 1, tau_m = 10 ms, threshold = 1, reset = 0, I0 = 1.5.
# Current units are normalized so I_theta = 1.
GERSTNER_R = 1.0
GERSTNER_TAU_M_MS = 10.0
GERSTNER_THRESHOLD = 1.0
GERSTNER_RESET = 0.0
GERSTNER_U_REST = 0.0
GERSTNER_I0 = 1.5
GERSTNER_REFRACTORY_MS = 4.0

# Vissani, The Integrate-and-Fire Neuron, section 10, following
# Gerstner et al. Published worked values: rheobase 0.2 nA,
# T ≈ 13.9 ms, rate ≈ 63 Hz at 0.4 nA; T ≈ 5.75 ms, rate ≈ 129 Hz
# at 0.8 nA.
VISSANI_TAU_M_MS = 20.0
VISSANI_R_MOHM = 100.0
VISSANI_U_REST_MV = -70.0
VISSANI_THRESHOLD_MV = -50.0
VISSANI_RESET_MV = -70.0
VISSANI_REFRACTORY_MS = 2.0
VISSANI_RHEOBASE_NA = 0.2
VISSANI_I0_NA = 0.4
VISSANI_INTERVAL_MS = 13.9
VISSANI_RATE_HZ = 63.0
VISSANI_I1_NA = 0.8
VISSANI_INTERVAL_I1_MS = 5.75
VISSANI_RATE_I1_HZ = 129.0


class LeakyIntegrateFireError(ValueError):
    """Input cannot be used for a leaky integrate-and-fire calculation."""


def _as_finite_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LeakyIntegrateFireError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise LeakyIntegrateFireError(f"{name} must be a finite number")
    return number


def _as_positive_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number <= 0:
        raise LeakyIntegrateFireError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    number = _as_finite_float(value, name)
    if number < 0:
        raise LeakyIntegrateFireError(f"{name} must be a non-negative number")
    return number


def _checked_threshold_reset(threshold, reset) -> tuple[float, float]:
    threshold = _as_finite_float(threshold, "threshold")
    reset = _as_finite_float(reset, "reset")
    if reset >= threshold:
        raise LeakyIntegrateFireError("reset must be below threshold")
    return threshold, reset


def membrane_time_constant(resistance, capacitance) -> dict:
    """Return tau_m = R * C."""
    resistance = _as_positive_float(resistance, "resistance")
    capacitance = _as_positive_float(capacitance, "capacitance")
    tau_m = resistance * capacitance
    return {
        "tau_m": tau_m,
        "resistance": resistance,
        "capacitance": capacitance,
        "formula": "tau_m = R * C",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def steady_state_potential(u_rest, resistance, current) -> dict:
    """Return the constant-current asymptote u_inf = u_rest + R * I."""
    u_rest = _as_finite_float(u_rest, "u_rest")
    resistance = _as_positive_float(resistance, "resistance")
    current = _as_finite_float(current, "current")
    u_inf = u_rest + resistance * current
    return {
        "u_inf": u_inf,
        "u_rest": u_rest,
        "resistance": resistance,
        "current": current,
        "formula": "u_inf = u_rest + R * I",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def rheobase_current(threshold, u_rest, resistance) -> dict:
    """Return I_rh = (theta - u_rest) / R."""
    threshold = _as_finite_float(threshold, "threshold")
    u_rest = _as_finite_float(u_rest, "u_rest")
    resistance = _as_positive_float(resistance, "resistance")
    if threshold <= u_rest:
        raise LeakyIntegrateFireError("threshold must be above u_rest")
    current = (threshold - u_rest) / resistance
    return {
        "rheobase": current,
        "threshold": threshold,
        "u_rest": u_rest,
        "resistance": resistance,
        "formula": "I_rh = (theta - u_rest) / R",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def voltage_constant_current(
    time_s,
    u0,
    u_rest,
    resistance,
    current,
    tau_m,
) -> dict:
    """Return u(t) for constant current, without a threshold reset."""
    time_s = _as_non_negative_float(time_s, "time_s")
    u0 = _as_finite_float(u0, "u0")
    tau_m = _as_positive_float(tau_m, "tau_m")
    asymptote = steady_state_potential(u_rest, resistance, current)
    u_inf = asymptote["u_inf"]
    voltage = u_inf + (u0 - u_inf) * math.exp(-time_s / tau_m)
    return {
        "voltage": voltage,
        "u_inf": u_inf,
        "time_s": time_s,
        "u0": u0,
        "u_rest": asymptote["u_rest"],
        "resistance": asymptote["resistance"],
        "current": asymptote["current"],
        "tau_m": tau_m,
        "formula": "u(t) = u_inf + (u0 - u_inf) * exp(-t / tau_m)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def free_decay(time_s, u0, u_rest, tau_m) -> dict:
    """Return the zero-current decay u(t) = u_rest + (u0 - u_rest) exp(-t/tau_m)."""
    return voltage_constant_current(time_s, u0, u_rest, 1.0, 0.0, tau_m)


def time_to_threshold(
    u0,
    u_rest,
    resistance,
    current,
    tau_m,
    threshold,
) -> dict:
    """Return the first threshold-crossing time from u0, or fires=False."""
    u0 = _as_finite_float(u0, "u0")
    tau_m = _as_positive_float(tau_m, "tau_m")
    threshold = _as_finite_float(threshold, "threshold")
    if u0 >= threshold:
        raise LeakyIntegrateFireError("u0 must be below threshold")
    asymptote = steady_state_potential(u_rest, resistance, current)
    u_inf = asymptote["u_inf"]
    if u_inf <= threshold:
        return {
            "fires": False,
            "time_to_threshold": None,
            "u_inf": u_inf,
            "u0": u0,
            "threshold": threshold,
            "tau_m": tau_m,
            "formula": "t = tau_m * ln((u_inf - u0) / (u_inf - theta))",
            "label": "computed",
            "evidence_ladder_max": "simulated",
        }
    time_to = tau_m * math.log((u_inf - u0) / (u_inf - threshold))
    return {
        "fires": True,
        "time_to_threshold": time_to,
        "u_inf": u_inf,
        "u0": u0,
        "threshold": threshold,
        "tau_m": tau_m,
        "formula": "t = tau_m * ln((u_inf - u0) / (u_inf - theta))",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def interspike_interval(
    u_rest,
    resistance,
    current,
    tau_m,
    threshold,
    reset,
    refractory=0.0,
) -> dict:
    """Return the constant-current interspike interval after reset."""
    threshold, reset = _checked_threshold_reset(threshold, reset)
    refractory = _as_non_negative_float(refractory, "refractory")
    crossing = time_to_threshold(
        reset, u_rest, resistance, current, tau_m, threshold
    )
    if not crossing["fires"]:
        return {
            "fires": False,
            "interval": None,
            "time_to_threshold": None,
            "refractory": refractory,
            "u_inf": crossing["u_inf"],
            "formula": (
                "T = t_ref + tau_m * ln((u_inf - u_reset) / (u_inf - theta))"
            ),
            "label": "computed",
            "evidence_ladder_max": "simulated",
        }
    interval = refractory + crossing["time_to_threshold"]
    return {
        "fires": True,
        "interval": interval,
        "time_to_threshold": crossing["time_to_threshold"],
        "refractory": refractory,
        "u_inf": crossing["u_inf"],
        "threshold": threshold,
        "reset": reset,
        "tau_m": crossing["tau_m"],
        "formula": (
            "T = t_ref + tau_m * ln((u_inf - u_reset) / (u_inf - theta))"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def firing_rate(
    u_rest,
    resistance,
    current,
    tau_m,
    threshold,
    reset,
    refractory=0.0,
    interval_unit_ms=True,
) -> dict:
    """Return the mean firing rate 1/T for constant current.

    When interval_unit_ms is true, the interval is treated as
    milliseconds and the rate is reported in hertz.
    """
    interval = interspike_interval(
        u_rest, resistance, current, tau_m, threshold, reset, refractory
    )
    if not interval["fires"]:
        rate = 0.0
        rate_hz = 0.0
    else:
        rate = 1.0 / interval["interval"]
        rate_hz = (1000.0 / interval["interval"]) if interval_unit_ms else rate
    return {
        "fires": interval["fires"],
        "rate": rate,
        "rate_hz": rate_hz,
        "interval": interval["interval"],
        "time_to_threshold": interval["time_to_threshold"],
        "refractory": interval["refractory"],
        "u_inf": interval["u_inf"],
        "formula": "rate = 1 / T",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
