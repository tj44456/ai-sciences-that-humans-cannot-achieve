"""F178 does exact integer, rational, and interval arithmetic."""
import unittest
from fractions import Fraction

from tycluster.wish_exact import (
    ExactError,
    WISH_ID,
    add_exact,
    add_intervals,
    multiply_exact,
    multiply_intervals,
    wish_done_from_output,
)


class TestWishExact(unittest.TestCase):
    def test_f178_adds_and_multiplies_rationals_exactly(self):
        total = add_exact("1/3", "1/6")
        self.assertEqual(total["wish_id"], WISH_ID)
        self.assertEqual(total["result"], "1/2")
        self.assertEqual(Fraction(total["result"]), Fraction(1, 2))
        product = multiply_exact(2, "3/4")
        self.assertEqual(product["result"], "3/2")
        self.assertFalse(total["done"])
        self.assertFalse(total["mock_output_accepted"])
        with self.assertRaises(ExactError):
            add_exact(0.1, 0.2)

    def test_f178_keeps_exact_interval_bounds(self):
        summed = add_intervals(["1/2", 1], [2, "5/2"])
        self.assertEqual(summed["result"], ["5/2", "7/2"])
        product = multiply_intervals([-2, 3], [1, 4])
        self.assertEqual(product["result"], ["-8", "12"])
        with self.assertRaises(ExactError):
            add_intervals([2, 1], [0, 1])

    def test_mock_output_does_not_mark_f178_done(self):
        report = add_exact(1, 1)
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F178-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
