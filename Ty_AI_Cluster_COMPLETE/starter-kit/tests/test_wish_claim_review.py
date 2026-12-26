"""F006 reviews science claims against Ty's stated catalog wishes."""
import unittest

from tycluster.wish_claim_review import (
    CLAIM_STATUSES,
    ClaimReviewError,
    WISH_ID,
    review_claim,
    wish_done_from_output,
)
from tycluster.wishes import ExcludedWishError


CITED = {
    "target_wish": "F006",
    "claim": "A review checklist can mark a claim known, uncertain, or speculative.",
    "sources": [
        "Ty wishes catalog, F006 note: review checklist and claim-status field"
    ],
}


class TestWishClaimReview(unittest.TestCase):
    def test_f006_marks_a_cited_claim_known_and_stays_unfinished(self):
        report = review_claim(CITED)
        self.assertEqual(report["wish_id"], WISH_ID)
        self.assertEqual(report["target_wish"], "F006")
        self.assertIn("stated wishes", report["target_text"])
        self.assertEqual(report["claim_status"], "known")
        self.assertIn(report["claim_status"], CLAIM_STATUSES)
        self.assertFalse(report["incomplete"])
        self.assertFalse(report["outdated"])
        self.assertFalse(report["speculative"])
        self.assertFalse(report["done"])
        self.assertFalse(report["proven"])
        self.assertFalse(report["mock_output_accepted"])

    def test_f006_marks_incomplete_outdated_and_speculative_claims(self):
        incomplete = review_claim(
            {
                "target_wish": "F004",
                "claim": "Wavelength and frequency are related.",
                "sources": [],
            }
        )
        self.assertTrue(incomplete["incomplete"])
        self.assertTrue(incomplete["speculative"])
        self.assertEqual(incomplete["claim_status"], "speculative")
        outdated = review_claim(
            {
                "target_wish": "F005",
                "claim": "An older safety note is the current source.",
                "sources": ["older note"],
                "newer_source": "NIST AI 100-1",
            }
        )
        self.assertTrue(outdated["outdated"])
        self.assertEqual(outdated["claim_status"], "uncertain")
        speculative = review_claim(
            {
                "target_wish": "F006",
                "claim": "This kit can finish every wish.",
                "sources": ["desk note"],
                "speculative": True,
            }
        )
        self.assertEqual(speculative["claim_status"], "speculative")
        self.assertFalse(speculative["proven"])

    def test_f006_refuses_excluded_wishes_and_mock_output(self):
        with self.assertRaises(ExcludedWishError):
            review_claim(
                {
                    "target_wish": "F001",
                    "claim": "A category E wish is not a review target.",
                    "sources": ["catalog"],
                }
            )
        with self.assertRaises(ClaimReviewError):
            review_claim({"target_wish": "F006", "claim": ""})
        report = review_claim(CITED)
        self.assertFalse(wish_done_from_output("MOCK OUTPUT for U-F006-1"))
        self.assertFalse(wish_done_from_output(report["note"]))
        self.assertFalse(report["done"])
        self.assertIn("mock output does not make it done", report["note"])


if __name__ == "__main__":
    unittest.main()
