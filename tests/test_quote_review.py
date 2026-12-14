"""Illustrative input only. Exercise the registered trade audit."""
import json
import unittest
from pathlib import Path

from central_asia_caspian_compliance_server.server import audit_trade_packet


def trial():
    return json.loads((Path(__file__).parents[1] / "examples/corridor-quote-check-01/trial.json").read_text())


def complete():
    packet = trial()
    pair = packet["quote_review"]
    pair["quotes"][1].update(destination=pair["destination"], extras="400.01")
    return packet


def audit(p):
    return json.loads(audit_trade_packet(p))


class DocumentTests(unittest.TestCase):
    def test_party_evidence(self):
        for key, value, expected in [
            ("buyer", None, "needs_human_review"),
            ("seller", None, "needs_human_review"),
            ("buyer", "Другой адресат", "fail"),
            ("seller", "其他厂商", "fail"),
            ("buyer", "Пример Алматы", "pass"),
        ]:
            with self.subTest(key=key, value=value):
                p = trial()
                p.pop("quote_review")
                p["documents"][1][key] = value
                r = audit(p)
                self.assertEqual(r["aggregate"], expected)
                self.assertEqual(bool(r["flags"]), expected == "fail")
                self.assertNotIn("quote_review", r)

    def test_known_mismatch_survives_unknown_role(self):
        p = complete()
        p["documents"][1].update(seller="Different", buyer=None)
        r = audit(p)
        self.assertEqual(r["aggregate"], "fail")
        self.assertNotIn("lowest_source_ids", r["quote_review"])


class QuoteTests(unittest.TestCase):
    def test_wrong_address_and_unknown_fee(self):
        r = audit(trial())
        self.assertEqual(r["aggregate"], "needs_human_review")
        self.assertFalse(r["flags"])
        review = r["quote_review"]
        self.assertEqual(review["eligible_source_ids"], ["A"])
        self.assertEqual(set(review["issues"]["B"]), {"destination_mismatch", "extras_missing"})
        self.assertNotIn("totals", review)
        self.assertNotIn("lowest_source_ids", review)

    def test_no_ranking_on_incomplete_inputs(self):
        for key, value in [
            ("extras", None), ("base", None), ("endpoint", "terminal"),
            ("endpoint", "forwarder_warehouse"), ("destination", "Other warehouse"),
            ("destination", None), ("currency", "CNY"), ("origin", "Different pickup"),
            ("shipment", "Other load"), ("valid_until", "2027-01-09"),
            ("valid_from", "2027-01-11"), ("valid_until", None),
        ]:
            with self.subTest(key=key):
                p = complete()
                p["quote_review"]["quotes"][1][key] = value
                r = audit(p)
                self.assertEqual(r["aggregate"], "needs_human_review")
                self.assertNotIn("lowest_source_ids", r["quote_review"])
                self.assertFalse(r["flags"])

    def test_money_and_ties(self):
        for extras, lowest in [("400.01", ["A"]), ("400", ["A", "B"]), ("0", ["B"])]:
            with self.subTest(extras=extras):
                p = complete()
                p["quote_review"]["quotes"][1]["extras"] = extras
                p["quote_review"]["quotes"].reverse()
                r = audit(p)
                self.assertEqual(r["aggregate"], "pass")
                self.assertEqual(r["quote_review"]["lowest_source_ids"], lowest)
                self.assertTrue(r["human_review_required"])

    def test_no_ranking_on_document_gap(self):
        p = complete()
        p["documents"][1].pop("currency")
        r = audit(p)
        self.assertEqual(r["aggregate"], "needs_human_review")
        self.assertNotIn("lowest_source_ids", r["quote_review"])

    def test_invalid_input(self):
        for key, value in [("source_id", "A"), ("base", True), ("base", "NaN"), ("extras", "-1")]:
            with self.subTest(key=key):
                p = complete()
                p["quote_review"]["quotes"][1][key] = value
                self.assertEqual(audit(p)["status"], "invalid_input")
