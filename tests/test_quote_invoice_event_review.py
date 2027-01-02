"""Exercise the new offline synthetic example from its actual entry point."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "examples" / "quote-invoice-event-review" / "review.py"
)
EXAMPLE = runpy.run_path(str(SCRIPT))
review = EXAMPLE["review"]
fixture = EXAMPLE["fixture"]
cases = EXAMPLE["cases"]


class QuoteInvoiceEventReviewTests(unittest.TestCase):
    def test_twenty_named_cases(self):
        observed = list(cases())
        self.assertEqual(len(observed), 20)
        self.assertEqual(len({row[0] for row in observed}), 20)
        self.assertEqual(sum(row[2] == "matched_for_human_review" for row in observed), 3)
        for name, packet, status, findings, mismatches in observed:
            with self.subTest(case=name):
                saved = deepcopy(packet)
                result = review(packet)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["findings"], sorted(findings))
                self.assertEqual(result["confirmed_mismatches"], sorted(mismatches))
                self.assertIs(result["human_review_required"], True)
                self.assertIs(result["authorization_granted"], False)
                self.assertEqual(packet, saved)

    def test_exact_amounts_and_uncertain_observations(self):
        by_name = {row[0]: review(row[1]) for row in cases()}
        self.assertEqual(by_name["control_2_times_100"]["expected"]["amount"], "200.00")
        self.assertEqual(by_name["control_2_times_100"]["expected"]["billable_days"], 2)
        self.assertEqual(by_name["control_2_times_100"]["expected"]["charged_dates"],
                         ["2030-01-08", "2030-01-09"])
        self.assertEqual(by_name["four_day_overcharge"]["expected"]["amount"], "200.00")
        self.assertEqual(by_name["decimal_exact_control"]["expected"]["amount"], "200.250")
        self.assertEqual(by_name["zero_days_control"]["expected"]["amount"], "0.00")
        for name in ("disputed_return", "missing_return", "expired_tariff_at_event",
                     "wrong_event_container", "unsupported_day_count"):
            with self.subTest(case=name):
                self.assertIsNone(by_name[name]["expected"])
        self.assertEqual(by_name["currency_mismatch"]["expected"]["currency"], "USD")
        self.assertEqual(by_name["currency_mismatch"]["invoice_line_amounts"],
                         [{"currency": "EUR", "amount": "200.00"}])
        self.assertEqual(by_name["currency_mismatch"]["confirmed_mismatches"], [])

    def test_incomplete_or_wrong_packet_shape_is_held(self):
        for packet in (None, [], {}, {"format": "wrong"}, {"format": fixture()["format"]}):
            with self.subTest(packet=packet):
                result = review(packet)
                self.assertEqual(result["status"], "hold_for_review")
                self.assertIs(result["authorization_granted"], False)

    def test_actual_cli_is_deterministic(self):
        def run():
            return subprocess.run([sys.executable, str(SCRIPT)], capture_output=True,
                                  text=True, check=False)
        first = run()
        second = run()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        data = json.loads(first.stdout)
        self.assertEqual((data["passed"], data["matched_for_human_review"],
                          data["held_for_review"], data["live_transactions"]),
                         (20, 3, 17, 0))
        self.assertTrue(all(item["output"]["authorization_granted"] is False
                            for item in data["cases"]))
