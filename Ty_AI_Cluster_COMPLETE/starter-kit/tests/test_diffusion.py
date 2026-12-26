"""Fick diffusion and mean-squared-displacement calculator tests.

Standard library only.
"""
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.diffusion import (  # noqa: E402
    BERG_SMALL_MOLECULE_D_CM2_S,
    DiffusionError,
    fick_flux,
    mean_squared_displacement,
    time_for_rms,
)

# Berg HC. Random Walks in Biology. Princeton University Press.
# Chapter 1: for a small molecule in water at room temperature,
# D ≈ 10^-5 cm^2/s. A particle with that D diffuses 10^-4 cm
# (the width of a bacterium) in t ≈ x^2 / 2D ≈ 10^-4 s, or about
# half a millisecond. Equations 1.10, 1.13, and 1.14:
# <x^2> = 2Dt, <r^2> = 4Dt (2D), <r^2> = 6Dt (3D).
# Checkable course copy:
# https://www2.gwu.edu/~phy21bio/Reading/randomwalkBerg.pdf
BERG_BACTERIUM_WIDTH_CM = 1.0e-4
BERG_HALF_MILLISECOND_S = 5.0e-4
BERG_TIME_TOLERANCE_S = 5.0e-5

# Goldenberg DP. Physical Principles in Biology, BIOL 3550 notes,
# section 4.1 Flux: Fick's First Law. Membrane thickness about 3 nm,
# 50 mM on one side and 5 mM on the other, D = 10^-10 m^2/s.
# The notes write dC/dx = (50 mM - 5 mM) / 3 nm and publish
# J = -1.5 mol/(m^2 s). With J = -D (C_right - C_left) / dx that
# signed flux is C_left = 5 mM, C_right = 50 mM.
# https://goldenberg.biology.utah.edu/courses/biol3550/courseMaterial/notes/3550_notes_4diffusion.pdf
GOLDENBERG_D_M2_S = 1.0e-10
GOLDENBERG_CONC_LEFT_MOL_M3 = 5.0  # 5 mM = 5 mol/m^3
GOLDENBERG_CONC_RIGHT_MOL_M3 = 50.0  # 50 mM = 50 mol/m^3
GOLDENBERG_THICKNESS_M = 3.0e-9
GOLDENBERG_FLUX_MOL_M2_S = -1.5
GOLDENBERG_FLUX_TOLERANCE = 1.0e-12


class TestDiffusionCalculator(unittest.TestCase):
    def test_berg_small_molecule_msd_reference(self):
        timed = time_for_rms(
            BERG_SMALL_MOLECULE_D_CM2_S,
            BERG_BACTERIUM_WIDTH_CM,
            dimensions=1,
        )
        self.assertEqual(timed["label"], "computed")
        self.assertEqual(timed["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(timed["time"], BERG_HALF_MILLISECOND_S, places=12)
        self.assertAlmostEqual(
            timed["time"],
            BERG_HALF_MILLISECOND_S,
            delta=BERG_TIME_TOLERANCE_S,
        )

        got = mean_squared_displacement(
            BERG_SMALL_MOLECULE_D_CM2_S,
            BERG_HALF_MILLISECOND_S,
            dimensions=1,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(got["msd"], BERG_BACTERIUM_WIDTH_CM ** 2, places=18)
        self.assertAlmostEqual(got["rms"], BERG_BACTERIUM_WIDTH_CM, places=12)
        self.assertEqual(got["prefactor"], 2)

    def test_berg_two_and_three_dimensional_msd(self):
        two = mean_squared_displacement(
            BERG_SMALL_MOLECULE_D_CM2_S,
            BERG_HALF_MILLISECOND_S,
            dimensions=2,
        )
        three = mean_squared_displacement(
            BERG_SMALL_MOLECULE_D_CM2_S,
            BERG_HALF_MILLISECOND_S,
            dimensions=3,
        )
        self.assertEqual(two["prefactor"], 4)
        self.assertEqual(three["prefactor"], 6)
        self.assertAlmostEqual(two["msd"], 2.0e-8, places=18)
        self.assertAlmostEqual(three["msd"], 3.0e-8, places=18)
        self.assertEqual(two["label"], "computed")
        self.assertEqual(three["label"], "computed")

    def test_goldenberg_membrane_fick_reference(self):
        got = fick_flux(
            GOLDENBERG_D_M2_S,
            GOLDENBERG_CONC_LEFT_MOL_M3,
            GOLDENBERG_CONC_RIGHT_MOL_M3,
            GOLDENBERG_THICKNESS_M,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["flux"],
            GOLDENBERG_FLUX_MOL_M2_S,
            delta=GOLDENBERG_FLUX_TOLERANCE,
        )
        self.assertAlmostEqual(got["gradient"], 1.5e10, delta=1.0e-3)
        self.assertLess(got["flux"], 0.0)

    def test_zero_gradient_gives_zero_flux(self):
        got = fick_flux(1.0e-10, 10.0, 10.0, 3.0e-9)
        self.assertEqual(got["flux"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_zero_time_gives_zero_msd(self):
        got = mean_squared_displacement(BERG_SMALL_MOLECULE_D_CM2_S, 0.0)
        self.assertEqual(got["msd"], 0.0)
        self.assertEqual(got["rms"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(DiffusionError):
            fick_flux(0, 50.0, 5.0, 3.0e-9)
        with self.assertRaises(DiffusionError):
            fick_flux(1.0e-10, -1.0, 5.0, 3.0e-9)
        with self.assertRaises(DiffusionError):
            fick_flux(1.0e-10, 50.0, 5.0, 0)
        with self.assertRaises(DiffusionError):
            fick_flux(True, 50.0, 5.0, 3.0e-9)
        with self.assertRaises(DiffusionError):
            mean_squared_displacement(1.0e-5, -0.1)
        with self.assertRaises(DiffusionError):
            mean_squared_displacement(1.0e-5, 0.5, dimensions=4)
        with self.assertRaises(DiffusionError):
            mean_squared_displacement("1e-5", 0.5)
        with self.assertRaises(DiffusionError):
            time_for_rms(1.0e-5, -1.0e-4)


if __name__ == "__main__":
    unittest.main()
