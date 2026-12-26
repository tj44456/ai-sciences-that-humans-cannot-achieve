"""F031 records a cited research summary that arranges catalog wishes."""
import unittest

from tycluster.wishes import ExcludedWishError
from tycluster.wish_organise import (
    FORD_FIELDS,
    FRASCATI_SOURCE,
    HELD_WISHES,
    METARESEARCH_AREAS,
    METARESEARCH_SOURCE,
    METHOD_SOURCE,
    WISH_ID,
    OrganiseError,
    arrange_wish,
    arrange_wishes,
    research_note,
    wish_done_from_output,
)


class TestWishOrganise(unittest.TestCase):
    def test_f031_research_note_cites_sources_and_stays_unfinished(self):
        note = research_note()
        self.assertEqual(note["wish_id"], WISH_ID)
        self.assertFalse(note["done"])
        self.assertFalse(note["held"])
        self.assertFalse(note["proven"])
        self.assertEqual(note["evidence_status"], "literature")
        self.assertIn(METARESEARCH_SOURCE, note["sources"])
        self.assertIn(FRASCATI_SOURCE, note["sources"])
        self.assertIn(METHOD_SOURCE, note["sources"])
        self.assertIn("meta-research", note["established"])
        self.assertIn("Natural sciences", note["established"])
        self.assertIn("Humanities and the arts", note["established"])
        self.assertIn("scientific method", note["established"])
        self.assertEqual(METARESEARCH_AREAS[0], "Methods")
        self.assertEqual(FORD_FIELDS[0], "Natural sciences")
        self.assertIn("open question", note["open_question"])
        self.assertIn("speculative", note["speculation"])

    def test_f031_arranges_fixture_wishes_and_keeps_safety_gates(self):
        arrangement = arrange_wishes()
        self.assertFalse(arrangement["done"])
        self.assertFalse(arrangement["unparks_c"])
        self.assertFalse(arrangement["runs_held"])
        self.assertEqual(
            arrangement["by_category"]["B"],
            ["F030", "F031", "F004"],
        )
        self.assertEqual(arrangement["by_category"]["C"], ["F032"])
        self.assertEqual(arrangement["by_category"]["A"], ["F003"])
        self.assertIn("F030", arrangement["by_ford"]["Engineering and technology"])
        self.assertIn("F031", arrangement["by_metaresearch"]["Methods"])
        parked = [item for item in arrangement["arranged"] if item["wish_id"] == "F032"][0]
        held = [item for item in arrangement["arranged"] if item["wish_id"] == "F004"][0]
        self.assertTrue(parked["parked"])
        self.assertFalse(parked["done"])
        self.assertTrue(held["held"])
        self.assertFalse(held["done"])
        self.assertEqual(HELD_WISHES, ("F004", "F023", "F151", "F229", "F165"))
        with self.assertRaises(ExcludedWishError):
            arrange_wish(
                {
                    "wish_id": "F001",
                    "category": "E",
                    "ford_field": "Natural sciences",
                    "metaresearch_area": "Methods",
                }
            )
        with self.assertRaises(OrganiseError):
            arrange_wish(
                {
                    "wish_id": "F030",
                    "category": "B",
                    "ford_field": "not a published field",
                    "metaresearch_area": "Methods",
                }
            )
        note = research_note()
        self.assertFalse(note["unparks_c"])
        self.assertFalse(note["runs_held"])
        self.assertIn("Category E stays excluded", note["limits"])
        self.assertIn("Category C stays parked", note["limits"])
        self.assertIn("Held wishes stay held", note["limits"])

    def test_f031_mock_output_does_not_mark_done(self):
        note = research_note()
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F031-1"))
        self.assertFalse(wish_done_from_output(note["note"]))
        self.assertFalse(note["done"])
        self.assertIn("mock output does not make it done", note["note"])


if __name__ == "__main__":
    unittest.main()
