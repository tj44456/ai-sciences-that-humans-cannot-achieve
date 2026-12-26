"""Leaky integrate-and-fire calculator tests.

Standard library only.
"""
import math
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.leaky_integrate_fire import (  # noqa: E402
    GERSTNER_I0,
    GERSTNER_R,
    GERSTNER_REFRACTORY_MS,
    GERSTNER_RESET,
    GERSTNER_TAU_M_MS,
    GERSTNER_THRESHOLD,
    GERSTNER_U_REST,
    VISSANI_I0_NA,
    VISSANI_I1_NA,
    VISSANI_INTERVAL_I1_MS,
    VISSANI_INTERVAL_MS,
    VISSANI_R_MOHM,
    VISSANI_RATE_HZ,
    VISSANI_RATE_I1_HZ,
    VISSANI_REFRACTORY_MS,
    VISSANI_RESET_MV,
    VISSANI_RHEOBASE_NA,
    VISSANI_TAU_M_MS,
    VISSANI_THRESHOLD_MV,
    VISSANI_U_REST_MV,
    LeakyIntegrateFireError,
    firing_rate,
    free_decay,
    interspike_interval,
    membrane_time_constant,
    rheobase_current,
    steady_state_potential,
    time_to_threshold,
    voltage_constant_current,
)

# Vissani, The Integrate-and-Fire Neuron, section 10.
# tau_m = 20 ms, R = 100 MOhm, E_L = -70 mV, threshold = -50 mV,
# reset = -70 mV, refractory = 2 ms.
# Published rheobase 0.2 nA. At 0.4 nA: T ≈ 13.9 ms, rate ≈ 63 Hz.
# At 0.8 nA: T ≈ 5.75 ms, rate ≈ 129 Hz.
# Checkable copy:
# https://matteovissani.github.io/lectures/Vissani-Lecture-Integrate-and-Fire-Neuron.pdf
# The lecture follows Gerstner, Kistler, Naud, and Paninski,
# Neuronal Dynamics, Cambridge, 2014:
# https://neuronaldynamics.epfl.ch/online/Ch1.S3.html
# 13.9 ms is rounded to 0.1 ms, so the stated tolerance is 0.05 ms.
# 5.75 ms is rounded to 0.01 ms, so the stated tolerance is 0.005 ms.
# 63 Hz and 129 Hz are rounded to 1 Hz, so the stated tolerance is 0.5 Hz.
VISSANI_INTERVAL_TOLERANCE_MS = 0.05
VISSANI_INTERVAL_I1_TOLERANCE_MS = 0.005
VISSANI_RATE_TOLERANCE_HZ = 0.5

# Gerstner and Kistler, Spiking Neuron Models, Chapter 4.1, Fig. 4.2.
# I0 = 1.5, R = 1, tau_m = 10 ms, threshold = 1, reset = 0.
# Absolute refractory example: 4 ms.
# Checkable copies:
# https://lcnwww.epfl.ch/gerstner/SPNM/node26.html
# https://neuronaldynamics.epfl.ch/online/Ch1.S3.html
# The published formula with those parameters gives T = 10 ln(3) ms.
# The kit test uses a 1e-12 ms identity tolerance on that evaluation.


class TestLeakyIntegrateFireCalculator(unittest.TestCase):
    def test_vissani_rheobase_0_2_na_reference(self):
        got = rheobase_current(
            VISSANI_THRESHOLD_MV, VISSANI_U_REST_MV, VISSANI_R_MOHM
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(got["rheobase"], VISSANI_RHEOBASE_NA, places=12)

    def test_vissani_rate_63hz_reference(self):
        interval = interspike_interval(
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            VISSANI_I0_NA,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
            VISSANI_RESET_MV,
            VISSANI_REFRACTORY_MS,
        )
        rate = firing_rate(
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            VISSANI_I0_NA,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
            VISSANI_RESET_MV,
            VISSANI_REFRACTORY_MS,
        )
        self.assertTrue(interval["fires"])
        self.assertEqual(interval["label"], "computed")
        self.assertEqual(rate["label"], "computed")
        self.assertEqual(rate["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            interval["time_to_threshold"],
            VISSANI_INTERVAL_MS,
            delta=VISSANI_INTERVAL_TOLERANCE_MS,
        )
        self.assertAlmostEqual(
            rate["rate_hz"],
            VISSANI_RATE_HZ,
            delta=VISSANI_RATE_TOLERANCE_HZ,
        )
        asymptote = steady_state_potential(
            VISSANI_U_REST_MV, VISSANI_R_MOHM, VISSANI_I0_NA
        )
        self.assertAlmostEqual(asymptote["u_inf"], -30.0, places=12)

    def test_vissani_doubled_current_129hz_reference(self):
        interval = interspike_interval(
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            VISSANI_I1_NA,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
            VISSANI_RESET_MV,
            VISSANI_REFRACTORY_MS,
        )
        rate = firing_rate(
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            VISSANI_I1_NA,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
            VISSANI_RESET_MV,
            VISSANI_REFRACTORY_MS,
        )
        self.assertTrue(interval["fires"])
        self.assertAlmostEqual(
            interval["time_to_threshold"],
            VISSANI_INTERVAL_I1_MS,
            delta=VISSANI_INTERVAL_I1_TOLERANCE_MS,
        )
        self.assertAlmostEqual(
            rate["rate_hz"],
            VISSANI_RATE_I1_HZ,
            delta=VISSANI_RATE_TOLERANCE_HZ,
        )

    def test_gerstner_fig42_interval_reference(self):
        interval = interspike_interval(
            GERSTNER_U_REST,
            GERSTNER_R,
            GERSTNER_I0,
            GERSTNER_TAU_M_MS,
            GERSTNER_THRESHOLD,
            GERSTNER_RESET,
        )
        expected = GERSTNER_TAU_M_MS * math.log(3.0)
        self.assertTrue(interval["fires"])
        self.assertEqual(interval["label"], "computed")
        self.assertAlmostEqual(interval["interval"], expected, places=12)
        voltage = voltage_constant_current(
            interval["interval"],
            GERSTNER_RESET,
            GERSTNER_U_REST,
            GERSTNER_R,
            GERSTNER_I0,
            GERSTNER_TAU_M_MS,
        )
        self.assertAlmostEqual(voltage["voltage"], GERSTNER_THRESHOLD, places=12)
        with_ref = interspike_interval(
            GERSTNER_U_REST,
            GERSTNER_R,
            GERSTNER_I0,
            GERSTNER_TAU_M_MS,
            GERSTNER_THRESHOLD,
            GERSTNER_RESET,
            GERSTNER_REFRACTORY_MS,
        )
        self.assertAlmostEqual(
            with_ref["interval"],
            expected + GERSTNER_REFRACTORY_MS,
            places=12,
        )

    def test_passive_decay_one_time_constant(self):
        tau = membrane_time_constant(2.0, 5.0)
        self.assertEqual(tau["tau_m"], 10.0)
        got = free_decay(10.0, 1.0, 0.0, 10.0)
        self.assertEqual(got["label"], "computed")
        self.assertAlmostEqual(got["voltage"], math.exp(-1.0), places=12)

    def test_subthreshold_current_does_not_fire(self):
        crossing = time_to_threshold(
            VISSANI_RESET_MV,
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            0.1,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
        )
        rate = firing_rate(
            VISSANI_U_REST_MV,
            VISSANI_R_MOHM,
            0.1,
            VISSANI_TAU_M_MS,
            VISSANI_THRESHOLD_MV,
            VISSANI_RESET_MV,
            VISSANI_REFRACTORY_MS,
        )
        self.assertFalse(crossing["fires"])
        self.assertIsNone(crossing["time_to_threshold"])
        self.assertEqual(rate["rate_hz"], 0.0)
        self.assertEqual(crossing["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(LeakyIntegrateFireError):
            membrane_time_constant(0.0, 1.0)
        with self.assertRaises(LeakyIntegrateFireError):
            membrane_time_constant(1.0, 0.0)
        with self.assertRaises(LeakyIntegrateFireError):
            rheobase_current(-50.0, -70.0, 0.0)
        with self.assertRaises(LeakyIntegrateFireError):
            rheobase_current(-70.0, -70.0, 100.0)
        with self.assertRaises(LeakyIntegrateFireError):
            voltage_constant_current(-1.0, -70.0, -70.0, 100.0, 0.4, 20.0)
        with self.assertRaises(LeakyIntegrateFireError):
            voltage_constant_current(1.0, -70.0, -70.0, 100.0, 0.4, 0.0)
        with self.assertRaises(LeakyIntegrateFireError):
            time_to_threshold(-50.0, -70.0, 100.0, 0.4, 20.0, -50.0)
        with self.assertRaises(LeakyIntegrateFireError):
            interspike_interval(-70.0, 100.0, 0.4, 20.0, -50.0, -50.0)
        with self.assertRaises(LeakyIntegrateFireError):
            interspike_interval(-70.0, 100.0, 0.4, 20.0, -50.0, -70.0, -1.0)
        with self.assertRaises(LeakyIntegrateFireError):
            firing_rate(-70.0, True, 0.4, 20.0, -50.0, -70.0)
        with self.assertRaises(LeakyIntegrateFireError):
            steady_state_potential(-70.0, "100", 0.4)


if __name__ == "__main__":
    unittest.main()
