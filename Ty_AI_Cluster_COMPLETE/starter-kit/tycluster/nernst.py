"""Nernst equilibrium-potential calculator.

E = (R T / z F) * ln([out] / [in])

Stated constants (CODATA):
- R = 8.314462618 J mol^-1 K^-1
- F = 96485.3321 C mol^-1

Results are labelled "computed". On the science evidence ladder that is
at most simulated. This is classroom biophysics arithmetic, not a lab
measurement, not medical advice, and it does not design proteins,
molecules, pathogens, or organisms.
"""
from __future__ import annotations

import math

# CODATA 2018 / 2019 SI values.
R_J_PER_MOL_K = 8.314462618
F_C_PER_MOL = 96485.3321

# Default classroom temperature used with the Kandel squid-axon example.
DEFAULT_TEMPERATURE_K = 293.15  # 20 °C


class NernstError(ValueError):
    """Input cannot be used for a Nernst calculation."""


def _as_positive_float(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise NernstError(f"{name} must be a positive number")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise NernstError(f"{name} must be a positive number")
    return number


def _as_nonzero_charge(value) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise NernstError("z must be a non-zero number")
    charge = float(value)
    if not math.isfinite(charge) or charge == 0:
        raise NernstError("z must be a non-zero number")
    return charge


def nernst_potential(
    conc_out,
    conc_in,
    z=1,
    temperature_k=DEFAULT_TEMPERATURE_K,
) -> dict:
    """Return the Nernst potential in volts and millivolts.

    conc_out and conc_in must use the same units. The ratio is what
    enters the logarithm.
    """
    conc_out = _as_positive_float(conc_out, "conc_out")
    conc_in = _as_positive_float(conc_in, "conc_in")
    z = _as_nonzero_charge(z)
    temperature_k = _as_positive_float(temperature_k, "temperature_k")

    rt_over_zf = (R_J_PER_MOL_K * temperature_k) / (z * F_C_PER_MOL)
    e_volts = rt_over_zf * math.log(conc_out / conc_in)
    return {
        "E_volts": e_volts,
        "E_mV": e_volts * 1000.0,
        "conc_out": conc_out,
        "conc_in": conc_in,
        "z": z,
        "temperature_k": temperature_k,
        "R": R_J_PER_MOL_K,
        "F": F_C_PER_MOL,
        "formula": "E = (R T / z F) * ln([out] / [in])",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
