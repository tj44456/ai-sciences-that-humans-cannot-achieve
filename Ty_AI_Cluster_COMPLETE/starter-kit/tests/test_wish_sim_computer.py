"""F022 records a design study of a simulated computer with fixture sensors."""
import unittest

from tycluster.wish_sim_computer import (
    BT709_SOURCE,
    EDVAC_SOURCE,
    GLTF_SOURCE,
    WAVE_SOURCE,
    WISH_ID,
    SimComputerError,
    design_study,
    refuse_real_sensors,
    simulate,
    wish_done_from_output,
)


class TestWishSimComputer(unittest.TestCase):
    def test_f022_design_study_cites_sources_and_stays_unfinished(self):
        study = design_study()
        self.assertEqual(study["wish_id"], WISH_ID)
        self.assertFalse(study["done"])
        self.assertFalse(study["held"])
        self.assertFalse(study["proven"])
        self.assertEqual(study["evidence_status"], "literature")
        self.assertIn(EDVAC_SOURCE, study["sources"])
        self.assertIn(WAVE_SOURCE, study["sources"])
        self.assertIn(BT709_SOURCE, study["sources"])
        self.assertIn(GLTF_SOURCE, study["sources"])
        self.assertIn("central arithmetic", study["established"])
        self.assertIn("open question", study["open_question"])
        self.assertIn("speculative", study["speculation"])

    def test_f022_reads_fixture_sensors_and_refuses_real_devices(self):
        result = simulate([0, 1000, -1000, 500], (0, 255, 0))
        names = [node["name"] for node in result["layout"]]
        self.assertEqual(
            names, ["case", "cpu", "gpu", "microphone", "screen"]
        )
        self.assertEqual(result["mic_level"], 625.0)
        self.assertAlmostEqual(result["screen_light"]["luminance"], 0.7152)
        self.assertFalse(result["opens_microphone"])
        self.assertFalse(result["changes_display"])
        self.assertFalse(result["real_gaming_computer"])
        with self.assertRaises(SimComputerError):
            refuse_real_sensors()
        with self.assertRaises(SimComputerError):
            simulate([], (0, 255, 0))
        self.assertFalse(result["done"])

    def test_f022_mock_output_does_not_mark_done(self):
        study = design_study()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F022-1"))
        self.assertFalse(wish_done_from_output(study["note"]))
        self.assertFalse(study["done"])
        self.assertIn("mock output does not make it done", study["note"])


if __name__ == "__main__":
    unittest.main()
