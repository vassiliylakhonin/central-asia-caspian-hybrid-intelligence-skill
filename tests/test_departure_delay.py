"""Replay a synthetic departure comparison and fail-closed cases."""

import copy
import json
import unittest
from pathlib import Path

from central_asia_caspian_compliance_server.departure_delay import audit_departure_delay

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "examples/kuryk-alat-departure-delay/cases.json").read_text())["cases"]


class DepartureDelayTests(unittest.TestCase):
    def test_three_synthetic_cases(self):
        for fixture in CASES:
            with self.subTest(fixture=fixture["id"]):
                result = audit_departure_delay(fixture["packet"])
                self.assertEqual({key: result[key] for key in fixture["expected"]}, fixture["expected"])

    def test_keep_original_timestamp_utc_and_source(self):
        result = audit_departure_delay(CASES[0]["packet"])
        baseline = result["evidence"]["baseline"]
        self.assertEqual(baseline["timestamp"], "2026-11-18T14:00:00+05:00")
        self.assertEqual(baseline["timestamp_utc"], "2026-11-18T09:00:00Z")
        self.assertEqual(result["evidence"]["actual"]["timestamp_utc"], "2026-11-19T03:00:00Z")
        self.assertEqual(baseline["source_ref"], "B01 / Confirmed departure")
        self.assertIsNone(result["operator_cause"])

    def test_withhold_when_records_cannot_be_compared(self):
        mutations = [
            ("baseline", "status", "estimated"),
            ("baseline", "event", "arrival"),
            ("actual", "shipment_id", "S02"),
            ("actual", "leg_id", "V02"),
            ("actual", "source_ref", ""),
            ("actual", "timestamp", "2026-11-19T08:00:00"),
            ("actual", "timestamp", "2026-11-19T08:00:00-00:00"),
            ("actual", "timestamp", "2026-11-19T08:00:00+14:01"),
            ("actual", "timestamp", "2026-02-29T08:00:00+05:00"),
            ("actual", "timestamp", "2026-11-19T08:00:00Asia/Almaty"),
        ]
        for record, key, value in mutations:
            with self.subTest(record=record, key=key, value=value):
                packet = copy.deepcopy(CASES[1]["packet"])
                packet[record][key] = value
                result = audit_departure_delay(packet)
                self.assertEqual(result["status"], "needs_human_review")
                self.assertIsNone(result["offset_seconds"])
                self.assertEqual(result["cause_status"], "not_assessed")

    def test_early_and_equal_departures_are_not_delays(self):
        for stamp, seconds in (("2026-11-18T08:59:59Z", -1), ("2026-11-18T13:00:00+04:00", 0)):
            with self.subTest(stamp=stamp):
                packet = copy.deepcopy(CASES[1]["packet"])
                packet["actual"]["timestamp"] = stamp
                result = audit_departure_delay(packet)
                self.assertEqual(result["status"], "not_delayed")
                self.assertEqual(result["offset_seconds"], seconds)
                self.assertIsNone(result["operator_cause"])

    def test_out_of_scope_notice_does_not_attribute_cause(self):
        packet = copy.deepcopy(CASES[1]["packet"])
        packet["operator_notice"]["leg_id"] = "V02"
        result = audit_departure_delay(packet)
        self.assertEqual(result["offset_seconds"], 64800)
        self.assertEqual(result["cause_status"], "unconfirmed")
        self.assertIn("operator_notice_invalid_or_out_of_scope", result["reasons"])


if __name__ == "__main__":
    unittest.main()
