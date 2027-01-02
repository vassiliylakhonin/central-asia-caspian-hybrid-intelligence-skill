"""Synthetic controls and deliberate comparability mismatches."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "corridor-observation-comparison"
compare = runpy.run_path(str(EXAMPLE / "compare.py"))["compare"]
BASE = json.loads((EXAMPLE / "synthetic.json").read_text())


class CorridorObservationTests(unittest.TestCase):
    def test_clean_metadata_not_independent_confirmation(self):
        result = compare(BASE)
        self.assertEqual(result["status"], "comparable_metadata_in_scope")
        self.assertEqual(result["source_independence"], "same_declared_publisher")
        self.assertEqual(result["findings"], [])
        self.assertIn("numeric reconciliation", result["limits"][0])

    def test_same_number_is_not_same_measure(self):
        packet = deepcopy(BASE)
        packet["rows"][1].update(measure="ais_port_calls", unit="count",
                                 text="Fictional AIS extract: 120 calls.")
        result = compare(packet)
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["findings"], ["comparison.measure", "comparison.unit"])

    def test_estimated_tonnes_not_measured_tonnes(self):
        packet = deepcopy(BASE)
        packet["rows"][1]["measure"] = "estimated_cargo_tonnage"
        self.assertEqual(compare(packet)["findings"], ["comparison.measure"])

    def test_both_matching_rows_must_match_predeclared_target(self):
        packet = deepcopy(BASE)
        for row in packet["rows"]:
            row.update(measure="ais_port_calls", unit="count")
        self.assertEqual(compare(packet)["findings"], ["comparison.measure", "comparison.unit"])

    def test_period_scope_unit_mismatches(self):
        for field, different in (("period", "2030-02"), ("scope", "fictional port A"), ("unit", "kg")):
            with self.subTest(field=field):
                packet = deepcopy(BASE)
                packet["rows"][1][field] = different
                self.assertIn("comparison." + field, compare(packet)["findings"])

    def test_coverage_changes_without_geographic_label_change(self):
        packet = deepcopy(BASE)
        packet["rows"][1]["coverage"] = "fictional ports A and B; all cargo"
        result = compare(packet)
        self.assertEqual(result["compact_document_check"]["status"], "SUPPORTED")
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["findings"], ["coverage.mismatch:src-api"])

    def test_revision_not_the_selected_edition(self):
        packet = deepcopy(BASE)
        packet["rows"][1]["edition"] = "fictional bulletin v2"
        self.assertEqual(compare(packet)["findings"], ["edition.mismatch:src-api"])
        # If the reviewer explicitly selects the other release, the IDs need
        # not be identical strings. Each source retains its own edition.
        packet["expected_editions"]["src-api"] = "fictional bulletin v2"
        self.assertEqual(compare(packet)["status"], "comparable_metadata_in_scope")

    def test_missing_fields_and_unbound_expected_edition(self):
        for field in ("coverage", "edition", "publisher_id"):
            with self.subTest(field=field):
                packet = deepcopy(BASE)
                del packet["rows"][1][field]
                self.assertEqual(compare(packet)["status"], "review")
        packet = deepcopy(BASE)
        del packet["expected_editions"]["src-api"]
        self.assertEqual(compare(packet)["findings"], ["expected_editions.incomplete"])

    def test_distinct_publisher_not_automatically_independent(self):
        packet = deepcopy(BASE)
        packet["rows"][1]["publisher_id"] = "fictional third party"
        self.assertEqual(compare(packet)["source_independence"],
                         "different_declared_publishers_independence_unverified")

    def test_actual_cli_match_and_malformed_input(self):
        result = subprocess.run([sys.executable, str(EXAMPLE / "compare.py"),
                                 str(EXAMPLE / "synthetic.json")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "comparable_metadata_in_scope")
        with tempfile.TemporaryDirectory() as temp:
            malformed = Path(temp) / "malformed.json"
            malformed.write_text('{"target": {}, "target": {}}')
            result = subprocess.run([sys.executable, str(EXAMPLE / "compare.py"), str(malformed)],
                                    capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "review")
