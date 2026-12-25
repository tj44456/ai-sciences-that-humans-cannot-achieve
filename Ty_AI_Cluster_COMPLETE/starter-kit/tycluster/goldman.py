"""Goldman-Hodgkin-Katz membrane-potential calculator.

V_m = (R T / F) * ln(
    (P_K [K]_o + P_Na [Na]_o + P_Cl [Cl]_i)
    / (P_K [K]_i + P_Na [Na]_i + P_Cl [Cl]_o)
)

Stated constants (CODATA), matching the Nernst calculator:
- R = 8.314462618 J mol^-1 K^-1
- F = 96485.3321 C mol^-1

Results are labelled "computed". On the science evidence ladder that is
at most simulated. This is classroom biophysics arithmetic, not a lab
measurement, not medical advice, and it does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

from tycluster.nernst import DEFAULT_TEMPERATURE_K, F_C_PER_MOL, R_J_PER_MOL_K


class GoldmanError(ValueError):
    """Input cannot be used for a Goldman calculation."""


def _as_positive_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise GoldmanError(f"{name} must be a positive number")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise GoldmanError(f"{name} must be a positive number")
    return number


def _as_non_negative_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise GoldmanError(f"{name} must be a non-negative number")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise GoldmanError(f"{name} must be a non-negative number")
    return number


def goldman_potential(
    k_out,
    k_in,
    na_out,
    na_in,
    cl_out,
    cl_in,
    p_k=1.0,
    p_na=0.0,
    p_cl=0.0,
    temperature_k=DEFAULT_TEMPERATURE_K,
) -> dict:
    """Return the Goldman membrane potential in volts and millivolts.

    Concentrations must use the same units. Permeabilities are relative
    weights; only their ratios enter the logarithm. Chloride is an anion,
    so its inside and outside concentrations are swapped relative to the
    cations, as in the Goldman equation.
    """
    k_out = _as_positive_float(k_out, "k_out")
    k_in = _as_positive_float(k_in, "k_in")
    na_out = _as_positive_float(na_out, "na_out")
    na_in = _as_positive_float(na_in, "na_in")
    cl_out = _as_positive_float(cl_out, "cl_out")
    cl_in = _as_positive_float(cl_in, "cl_in")
    p_k = _as_non_negative_float(p_k, "p_k")
    p_na = _as_non_negative_float(p_na, "p_na")
    p_cl = _as_non_negative_float(p_cl, "p_cl")
    temperature_k = _as_positive_float(temperature_k, "temperature_k")

    numerator = p_k * k_out + p_na * na_out + p_cl * cl_in
    denominator = p_k * k_in + p_na * na_in + p_cl * cl_out
    if numerator <= 0 or denominator <= 0:
        raise GoldmanError("at least one permeability must be greater than 0")

    rt_over_f = (R_J_PER_MOL_K * temperature_k) / F_C_PER_MOL
    v_volts = rt_over_f * math.log(numerator / denominator)
    return {
        "V_volts": v_volts,
        "V_mV": v_volts * 1000.0,
        "k_out": k_out,
        "k_in": k_in,
        "na_out": na_out,
        "na_in": na_in,
        "cl_out": cl_out,
        "cl_in": cl_in,
        "p_k": p_k,
        "p_na": p_na,
        "p_cl": p_cl,
        "temperature_k": temperature_k,
        "R": R_J_PER_MOL_K,
        "F": F_C_PER_MOL,
        "numerator": numerator,
        "denominator": denominator,
        "formula": (
            "V_m = (R T / F) * ln("
            "(P_K [K]_o + P_Na [Na]_o + P_Cl [Cl]_i) / "
            "(P_K [K]_i + P_Na [Na]_i + P_Cl [Cl]_o))"
        ),
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
