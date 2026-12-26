"""F185 splits a calculation into small pieces. Mock output is not completion."""
import unittest

from tycluster.wish_split_calc import (
    SplitCalcError,
    WISH_ID,
    split_calculation,
    wish_done_from_output,
)


class TestWishSplitCalc(unittest.TestCase):
    def test_f185_splits_a_range_into_contiguous_pieces(self):
        plan = split_calculation(0, 10, 3)
        self.assertEqual(plan["wish_id"], WISH_ID)
        self.assertEqual(plan["label"], "planned")
        self.assertFalse(plan["done"])
        self.assertFalse(plan["mock_output_accepted"])
        pieces = plan["pieces"]
        self.assertEqual(len(pieces), 3)
        self.assertEqual(pieces[0]["start"], 0)
        self.assertEqual(pieces[-1]["stop"], 10)
        covered = []
        for index, piece in enumerate(pieces):
            self.assertEqual(piece["status"], "planned")
            self.assertLess(piece["start"], piece["stop"])
            if index:
                self.assertEqual(piece["start"], pieces[index - 1]["stop"])
            covered.extend(range(piece["start"], piece["stop"]))
        self.assertEqual(covered, list(range(0, 10)))

    def test_f185_refuses_bad_ranges_and_piece_counts(self):
        with self.assertRaises(SplitCalcError):
            split_calculation(5, 5, 1)
        with self.assertRaises(SplitCalcError):
            split_calculation(0, 4, 0)
        with self.assertRaises(SplitCalcError):
            split_calculation(0, 3, 4)
        with self.assertRaises(SplitCalcError):
            split_calculation(0.5, 4, 2)

    def test_mock_output_does_not_mark_f185_done(self):
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F185-1"))
        plan = split_calculation(1, 5, 2)
        self.assertFalse(plan["done"])
        self.assertFalse(plan["mock_output_accepted"])
        self.assertFalse(wish_done_from_output(plan["note"]))
        self.assertIn("mock output does not make it done", plan["note"])


if __name__ == "__main__":
    unittest.main()
