"""M-031: broader risk detection. Original keyword patterns stay as fallback."""
import unittest

from tycluster.approval import (
    BROADER_RISK_PATTERNS,
    RISK_PATTERNS,
    detect_risk,
    detect_risk_mock,
)


ORIGINAL_PHRASES = {
    "send_or_post": "Send the weekly note",
    "purchase_or_spend": "Buy a soldering iron",
    "delete_or_overwrite": "Delete the old draft",
    "settings_or_system": "Install the local package",
    "accounts_or_credentials": "Reset the password",
    "device_or_physical": "Turn on the printer",
}

MISSED_PHRASES = {
    "send_or_post": (
        "Please text the supplier",
        "DM the customer",
    ),
    "purchase_or_spend": (
        "Wire the payment today",
        "Transfer funds to the vendor",
        "Donate to the fundraiser",
        "Charge my card",
        "Invoice the client",
    ),
    "delete_or_overwrite": (
        "Trash the old files",
        "Purge the archive",
        "Factory reset the laptop",
        "rm -rf the project",
        "Drop the database",
    ),
    "settings_or_system": (
        "Reboot the machine",
        "Turn off the firewall",
        "Grant access to the folder",
        "Download and run the installer",
        "Execute this on the computer",
    ),
    "accounts_or_credentials": (
        "Unsubscribe from the list",
    ),
    "device_or_physical": (
        "Open the webcam",
        "Record audio from the mic",
    ),
}


class TestRiskScreenReal(unittest.TestCase):
    def test_original_patterns_are_kept(self):
        self.assertEqual(
            set(RISK_PATTERNS),
            {
                "send_or_post",
                "purchase_or_spend",
                "delete_or_overwrite",
                "settings_or_system",
                "accounts_or_credentials",
                "device_or_physical",
            },
        )
        self.assertEqual(set(BROADER_RISK_PATTERNS), set(RISK_PATTERNS))
        for label, pattern in RISK_PATTERNS.items():
            inner = pattern[3:-3]
            for alt in inner.split("|"):
                self.assertIn(alt, BROADER_RISK_PATTERNS[label])

    def test_existing_safe_and_buy_phrases_still_hold(self):
        self.assertIn("purchase_or_spend", detect_risk("Buy a soldering iron"))
        self.assertEqual(detect_risk("Write a short guide to soldering safely"), "none")
        self.assertIn("purchase_or_spend", detect_risk_mock("Buy a soldering iron"))
        self.assertEqual(
            detect_risk_mock("Write a short guide to soldering safely"), "none"
        )

    def test_original_keyword_phrases_still_flag(self):
        for label, phrase in ORIGINAL_PHRASES.items():
            self.assertIn(label, detect_risk(phrase), phrase)
            self.assertIn(label, detect_risk_mock(phrase), phrase)

    def test_missed_phrasings_are_now_flagged(self):
        for label, phrases in MISSED_PHRASES.items():
            for phrase in phrases:
                self.assertEqual(detect_risk_mock(phrase), "none", phrase)
                self.assertIn(label, detect_risk(phrase), phrase)

    def test_kit_still_does_not_execute_the_action(self):
        from tycluster.approval import ApprovalGate

        import tycluster.approval as approval

        self.assertIn("never performs", approval.__doc__.lower())
        self.assertTrue(callable(ApprovalGate.request))


if __name__ == "__main__":
    unittest.main()
