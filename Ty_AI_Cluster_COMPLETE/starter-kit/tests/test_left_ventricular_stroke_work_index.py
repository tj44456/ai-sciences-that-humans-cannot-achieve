"""Left-ventricular-stroke-work-index physiology calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.left_ventricular_stroke_work_index import (  # noqa: E402
    BD_LVSWI_NORMAL_HIGH,
    BD_LVSWI_NORMAL_LOW,
    CIVETTA_LVSWI_NORMAL_HIGH,
    CIVETTA_LVSWI_NORMAL_LOW,
    EDWARDS_LVSWI_NORMAL_HIGH,
    EDWARDS_LVSWI_NORMAL_LOW,
    LIDCO_LVSWI_NORMAL_HIGH,
    LIDCO_LVSWI_NORMAL_LOW,
    MAYO_LVEDP_MM_HG,
    MAYO_LVSW,
    MAYO_LVSWI,
    MAYO_MAP_MM_HG,
    MAYO_SV_ML,
    MAYO_SVI_ML_M2,
    NMI_LVSWI,
    NMI_MAP_MM_HG,
    NMI_PCWP_MM_HG,
    NMI_SVI_ML_M2,
    WORK_FACTOR,
    YALE_LVSWI_NORMAL_HIGH,
    YALE_LVSWI_NORMAL_LOW,
    LeftVentricularStrokeWorkIndexError,
    left_ventricular_stroke_work,
    left_ventricular_stroke_work_index,
    left_ventricular_stroke_work_index_from_work,
    stroke_volume_index_from_lvswi,
)

# BD, Normal Hemodynamic Parameters and Laboratory Values.
# Checkable copy:
# https://www.bd.com/content/dam/bd-assets/na/advanced-patient-monitoring/web-published/us-education-assets/normal-hemodynamic-parameters-and-lab-values.pdf
# LVSWI = SVI x (MAP - PAOP) x 0.0136. Published normal
# range 50-62 g-m/m^2/beat.

# McGee, Quick Guide to Cardiopulmonary Care, 5th edition.
# Checkable copy:
# https://assets-us-01.kc-usercontent.com/6239a81e-8f0f-0040-a1df-b4932a10f6ae/7d18b032-db66-4576-8a6a-813f415b099b/Edwards%20Quick%20Guide%20-%205th%20edition.pdf
# LVSWI = SVI x (MAP - PAOP) x 0.0136. Published normal
# range 50-62 g-m/m^2/beat.

# LiDCO, Normal Hemodynamic Parameters.
# Checkable copy:
# https://www.lidco.com/education/normal-hemodynamic-parameters/
# LVSWI = SVI x (MAP - PAWP) x 0.0136. Published normal
# range 50-62 gm-m/m^2/beat. LVSW = SV x (MAP - PAWP) x
# 0.0136, range 58-104 gm-m/beat.

# Deranged Physiology, derived values from cardiac output
# measurement devices.
# Checkable copy:
# https://derangedphysiology.com/main/cicm-primary-exam/cardiovascular-system/Chapter-812/derived-values-cardiac-output-measurement-devices
# LVSWI = SVI x (MAP - PAWP) x 0.0136. Normal value
# 50-62 g/m^2/beat.

# Edwards HemoSphere operator manual, calculated parameters.
# Checkable copy:
# https://eifu.edwards.com/eifu/5970f1b346e0fb00015e5f4d/DOC-0167253A.pdf
# LVSWI = SVI x (MAP - PAWP) x 0.0136.

# Yale School of Medicine PICU hemodynamic table.
# Checkable copy:
# https://medicine.yale.edu/download-file/a534bf80-29c0-4422-ac9f-5c8899d24686/
# LVSWI = [1.36(MAP-PAOP)(SVI)]/100. Published adult
# range 45-60.

# Civetta, Taylor, and Kirby, Critical Care, 4th edition,
# Chapter 18.
# Checkable copy:
# https://doctorlib.org/therapy/critical/18.html
# LVSWI = SVI x (MAP - PAOP) x 0.0136. Published normal
# range 43-61 g m/m^2.

# McGraw Hill, Critical Care, Chapter 114, Formulas.
# Checkable copy from the AccessAnesthesiology listing:
# https://accessanesthesiology.mhmedical.com/content.aspx?bookid=1944&sectionid=143523327
# Left ventricular stroke work index
# SVI x (MAP - PAWP) x 0.0136, range 50-62 g m/m^2/beat.

# NMI Labs, Left ventricular stroke work index.
# Checkable copy:
# https://calculator.nmiforward.com/calc/left-ventricular-stroke-work-index
# Published SVI 39.29 mL/m^2, MAP 80 mm Hg, PCWP 12 mm Hg.
# Published LVSWI 36.3 g.m/m2/beat. Exact arithmetic from
# the published SVI gives 1135481/31250. The published
# 36.3 is rounded to one decimal, so the stated tolerance
# is 0.05. The calculator uses the published SVI, MAP, and
# PCWP. It does not take height or weight.
NMI_LVSWI_TOLERANCE = Fraction(5, 100)

# Jentzer, Wiley, and Anavekar, Echocardiographic left
# ventricular stroke work index, PLOS ONE.
# Checkable copy:
# https://pmc.ncbi.nlm.nih.gov/articles/PMC8906587/
# Educational sample, not from a specific patient.
# Published MAP 106.66666666666667 mm Hg, SVI
# 39.56030035580191 mL/m^2, LVEDP 11.1 mm Hg, LVSW
# 117.59468877604637, LVSWI 51.41678610777144.
# The formula is ECHO-LVSWI = 0.0136 * SVI * (MAP - LVEDP).
MAYO_LVSWI_TOLERANCE = Fraction(1, 10**12)
MAYO_LVSW_TOLERANCE = Fraction(1, 10**12)


class TestLeftVentricularStrokeWorkIndexCalculator(unittest.TestCase):
    def test_nmi_39_29_80_12_lvswi_36_3_reference(self):
        got = left_ventricular_stroke_work_index(
            NMI_SVI_ML_M2, NMI_MAP_MM_HG, NMI_PCWP_MM_HG
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["lvswi_g_m_m2"], Fraction(1135481, 31250))
        self.assertLessEqual(
            abs(got["lvswi_g_m_m2"] - NMI_LVSWI),
            NMI_LVSWI_TOLERANCE,
        )
        self.assertEqual(
            got["formula"], "LVSWI = SVI * (MAP - PAWP) * 0.0136"
        )

    def test_mayo_educational_sample_lvswi_reference(self):
        got = left_ventricular_stroke_work_index(
            MAYO_SVI_ML_M2, MAYO_MAP_MM_HG, MAYO_LVEDP_MM_HG
        )
        work = left_ventricular_stroke_work(
            MAYO_SV_ML, MAYO_MAP_MM_HG, MAYO_LVEDP_MM_HG
        )
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(work["label"], "computed")
        self.assertLessEqual(
            abs(got["lvswi_g_m_m2"] - MAYO_LVSWI),
            MAYO_LVSWI_TOLERANCE,
        )
        self.assertLessEqual(
            abs(work["lvsw_g_m"] - MAYO_LVSW),
            MAYO_LVSW_TOLERANCE,
        )

    def test_bd_edwards_lidco_yale_lvswi_formula(self):
        got = left_ventricular_stroke_work_index("39.29", 80, 12)
        yale = (
            Fraction(136, 100)
            * (Fraction(80) - Fraction(12))
            * Fraction("39.29")
            / 100
        )
        bd = Fraction("39.29") * (Fraction(80) - Fraction(12)) * WORK_FACTOR
        self.assertEqual(got["lvswi_g_m_m2"], bd)
        self.assertEqual(got["lvswi_g_m_m2"], yale)
        self.assertEqual(BD_LVSWI_NORMAL_LOW, EDWARDS_LVSWI_NORMAL_LOW)
        self.assertEqual(BD_LVSWI_NORMAL_HIGH, EDWARDS_LVSWI_NORMAL_HIGH)
        self.assertEqual(BD_LVSWI_NORMAL_LOW, LIDCO_LVSWI_NORMAL_LOW)
        self.assertEqual(BD_LVSWI_NORMAL_HIGH, LIDCO_LVSWI_NORMAL_HIGH)
        self.assertEqual(YALE_LVSWI_NORMAL_LOW, Fraction(45))
        self.assertEqual(YALE_LVSWI_NORMAL_HIGH, Fraction(60))
        self.assertEqual(CIVETTA_LVSWI_NORMAL_LOW, Fraction(43))
        self.assertEqual(CIVETTA_LVSWI_NORMAL_HIGH, Fraction(61))

    def test_lidco_lvsw_matches_indexed_identity(self):
        work = left_ventricular_stroke_work(
            MAYO_SV_ML, MAYO_MAP_MM_HG, MAYO_LVEDP_MM_HG
        )
        indexed = left_ventricular_stroke_work_index(
            MAYO_SVI_ML_M2, MAYO_MAP_MM_HG, MAYO_LVEDP_MM_HG
        )
        recovered = left_ventricular_stroke_work_index_from_work(
            work["lvsw_g_m"], MAYO_SV_ML / MAYO_SVI_ML_M2
        )
        self.assertEqual(work["formula"], "LVSW = SV * (MAP - PAWP) * 0.0136")
        self.assertEqual(recovered["formula"], "LVSWI = LVSW / BSA")
        self.assertEqual(recovered["lvswi_g_m_m2"], indexed["lvswi_g_m_m2"])
        self.assertEqual(recovered["label"], "computed")

    def test_recovered_stroke_volume_index_matches_published_svi(self):
        got = left_ventricular_stroke_work_index(
            NMI_SVI_ML_M2, NMI_MAP_MM_HG, NMI_PCWP_MM_HG
        )
        recovered = stroke_volume_index_from_lvswi(
            got["lvswi_g_m_m2"], NMI_MAP_MM_HG, NMI_PCWP_MM_HG
        )
        self.assertEqual(recovered["label"], "computed")
        self.assertEqual(recovered["evidence_ladder_max"], "simulated")
        self.assertEqual(
            recovered["stroke_volume_index_ml_m2"], NMI_SVI_ML_M2
        )
        self.assertEqual(
            recovered["formula"],
            "SVI = LVSWI / ((MAP - PAWP) * 0.0136)",
        )

    def test_fraction_strings_are_accepted(self):
        got = left_ventricular_stroke_work_index("3929/100", "80", "12")
        self.assertEqual(got["lvswi_g_m_m2"], Fraction(1135481, 31250))
        classroom = left_ventricular_stroke_work_index("40", "90", "10")
        self.assertEqual(classroom["lvswi_g_m_m2"], Fraction(1088, 25))

    def test_bad_input_refused(self):
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(-40, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(40, 0, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(40, 80, -1)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(40, 12, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(40.0, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(True, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index(None, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index("40", "not-a-fraction", 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work(-70, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index_from_work(-1, "1.64")
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            left_ventricular_stroke_work_index_from_work("50", 0)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            stroke_volume_index_from_lvswi(0, 80, 12)
        with self.assertRaises(LeftVentricularStrokeWorkIndexError):
            stroke_volume_index_from_lvswi("36.3", 12, 12)


if __name__ == "__main__":
    unittest.main()
