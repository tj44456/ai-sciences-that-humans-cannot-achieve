"""Michaelis-Menten enzyme-kinetics calculator tests.

Standard library only.
"""
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.michaelis_menten import (  # noqa: E402
    BERG_CHYMOTRYPSIN_KM_UM,
    BERG_LYSOZYME_KM_UM,
    LEHNINGER_HEXOKINASE_GLUCOSE_KM_MM,
    MichaelisMentenError,
    lineweaver_burk,
    lineweaver_burk_from_points,
    michaelis_menten_velocity,
)

# Berg JM, Tymoczko JL, Stryer L. Biochemistry, 5th edition.
# Chapter 8, section 8.4: when [S] = KM, V0 = Vmax / 2. Thus KM is
# the substrate concentration at which the reaction rate is half its
# maximal value. Table 8.5: chymotrypsin, acetyl-L-tryptophanamide,
# KM = 5000 µM; lysozyme, hexa-N-acetylglucosamine, KM = 6 µM.
# Checkable copies:
# https://www.ncbi.nlm.nih.gov/books/NBK22430/
# https://archive.org/stream/berg-j.-m.-tymoczko-j.-l.-stryer-l.-biochemistry-2002/Berg%20J.M.%2C%20Tymoczko%20J.L.%2C%20Stryer%20L.%20-%20Biochemistry%20%282002%29_djvu.txt
BERG_HALF_VMAX_FRACTION = 0.5
BERG_VELOCITY_TOLERANCE = 1.0e-12
BERG_KM_TOLERANCE = 1.0e-12

# Classroom Vmax used only as a stated scale. Vmax depends on enzyme
# concentration, so the published check is the half-maximal identity
# at the published KM, not a universal Vmax number.
CLASSROOM_VMAX = 10.0

# Lehninger AL. Biochemistry, 2nd edition, 1979 reprint of Chapter 8.
# Table 8-5: hexokinase, glucose, KM = 0.15 mM. KM equals the
# substrate concentration at which the initial reaction velocity is
# half maximal.
# Checkable copy:
# https://dryas.mbl.edu/MicrobialMethods/AssignedReadings/LehningerCh8_1979.pdf
LEHNINGER_HALF_VMAX_FRACTION = 0.5


class TestMichaelisMentenCalculator(unittest.TestCase):
    def test_berg_chymotrypsin_km_half_vmax_reference(self):
        got = michaelis_menten_velocity(
            BERG_CHYMOTRYPSIN_KM_UM,
            CLASSROOM_VMAX,
            BERG_CHYMOTRYPSIN_KM_UM,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["fraction_of_vmax"],
            BERG_HALF_VMAX_FRACTION,
            delta=BERG_VELOCITY_TOLERANCE,
        )
        self.assertAlmostEqual(
            got["velocity"],
            CLASSROOM_VMAX / 2.0,
            delta=BERG_VELOCITY_TOLERANCE,
        )
        self.assertEqual(got["km"], 5000.0)

    def test_berg_lysozyme_km_half_vmax_reference(self):
        got = michaelis_menten_velocity(
            BERG_LYSOZYME_KM_UM,
            CLASSROOM_VMAX,
            BERG_LYSOZYME_KM_UM,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["fraction_of_vmax"],
            BERG_HALF_VMAX_FRACTION,
            delta=BERG_VELOCITY_TOLERANCE,
        )
        self.assertEqual(got["km"], 6.0)

    def test_lehninger_hexokinase_glucose_km_half_vmax_reference(self):
        got = michaelis_menten_velocity(
            LEHNINGER_HEXOKINASE_GLUCOSE_KM_MM,
            CLASSROOM_VMAX,
            LEHNINGER_HEXOKINASE_GLUCOSE_KM_MM,
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(
            got["fraction_of_vmax"],
            LEHNINGER_HALF_VMAX_FRACTION,
            delta=BERG_VELOCITY_TOLERANCE,
        )
        self.assertEqual(got["km"], 0.15)

    def test_berg_lineweaver_burk_recovers_km_and_vmax(self):
        km = BERG_CHYMOTRYPSIN_KM_UM
        left = michaelis_menten_velocity(2500.0, CLASSROOM_VMAX, km)
        right = michaelis_menten_velocity(10000.0, CLASSROOM_VMAX, km)
        got = lineweaver_burk_from_points(
            2500.0,
            left["velocity"],
            10000.0,
            right["velocity"],
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertAlmostEqual(got["km"], km, delta=BERG_KM_TOLERANCE)
        self.assertAlmostEqual(
            got["vmax"], CLASSROOM_VMAX, delta=BERG_VELOCITY_TOLERANCE
        )
        self.assertAlmostEqual(
            got["y_intercept"], 1.0 / CLASSROOM_VMAX, delta=BERG_VELOCITY_TOLERANCE
        )
        self.assertAlmostEqual(
            got["x_intercept"], -1.0 / km, delta=BERG_KM_TOLERANCE
        )
        half = michaelis_menten_velocity(km, CLASSROOM_VMAX, km)
        coords = lineweaver_burk(km, half["velocity"])
        self.assertAlmostEqual(coords["inverse_substrate"], 1.0 / km, places=12)
        self.assertAlmostEqual(
            coords["inverse_velocity"], 1.0 / half["velocity"], places=12
        )

    def test_zero_substrate_gives_zero_velocity(self):
        got = michaelis_menten_velocity(
            0.0, CLASSROOM_VMAX, BERG_CHYMOTRYPSIN_KM_UM
        )
        self.assertEqual(got["velocity"], 0.0)
        self.assertEqual(got["fraction_of_vmax"], 0.0)
        self.assertEqual(got["label"], "computed")

    def test_high_substrate_approaches_vmax(self):
        km = BERG_LYSOZYME_KM_UM
        got = michaelis_menten_velocity(99.0 * km, CLASSROOM_VMAX, km)
        # From v = Vmax [S] / (Km + [S]), [S] = 99 Km gives v = 0.99 Vmax.
        self.assertAlmostEqual(got["fraction_of_vmax"], 0.99, places=12)
        self.assertEqual(got["label"], "computed")

    def test_bad_input_refused(self):
        with self.assertRaises(MichaelisMentenError):
            michaelis_menten_velocity(-1.0, 10.0, 5.0)
        with self.assertRaises(MichaelisMentenError):
            michaelis_menten_velocity(5.0, 0.0, 5.0)
        with self.assertRaises(MichaelisMentenError):
            michaelis_menten_velocity(5.0, 10.0, 0.0)
        with self.assertRaises(MichaelisMentenError):
            michaelis_menten_velocity(True, 10.0, 5.0)
        with self.assertRaises(MichaelisMentenError):
            michaelis_menten_velocity("5", 10.0, 5.0)
        with self.assertRaises(MichaelisMentenError):
            lineweaver_burk(0.0, 1.0)
        with self.assertRaises(MichaelisMentenError):
            lineweaver_burk(1.0, 0.0)
        with self.assertRaises(MichaelisMentenError):
            lineweaver_burk_from_points(5.0, 2.0, 5.0, 3.0)


if __name__ == "__main__":
    unittest.main()
