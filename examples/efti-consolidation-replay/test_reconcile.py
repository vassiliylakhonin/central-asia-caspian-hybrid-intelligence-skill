import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from reconcile import reconcile, unique_object

HERE = Path(__file__).resolve().parent


def fixture(name):
    return json.loads((HERE / "fixtures" / name).read_text(encoding="utf-8"))


class ConsolidationTest(unittest.TestCase):
    def test_reordered_control_stays_in_scope(self):
        result = reconcile(fixture("clean.json"))
        self.assertEqual(result["status"], "match_in_scope")
        self.assertFalse(result["efti_schema_validation_performed"])
        self.assertEqual(result["findings"], [])

    def test_equal_totals_hide_one_wrong_link(self):
        result = reconcile(fixture("wrong-link.json"))
        self.assertEqual(result["status"], "review")
        self.assertTrue(all(t == {"gross_mass_kg": 100, "package_count": 2}
                            for t in result["totals"].values()))
        self.assertEqual(result["findings"], [{
            "code": "source_consignment.changed",
            "transition": "consolidated_ecmr->efti_candidate",
            "package_id": "DEMO-P02", "before": "DEMO-B", "after": "DEMO-A",
        }])

    def test_distinguishes_earlier_loss_from_onward_transfer(self):
        packet = fixture("wrong-link.json")
        packet["consolidated_ecmr"] = copy.deepcopy(packet["efti_candidate"])
        result = reconcile(packet)
        self.assertEqual([x["transition"] for x in result["findings"]],
                         ["source->consolidated_ecmr"])

    def test_missing_duplicate_and_bad_mass_do_not_pass(self):
        for mutate, code in [
            (lambda rows: rows.pop(), "package.missing"),
            (lambda rows: rows.append(dict(rows[0])), "package.duplicate"),
            (lambda rows: rows[0].update(gross_mass_kg=True), "package.invalid"),
        ]:
            with self.subTest(code=code):
                packet = fixture("clean.json")
                mutate(packet["efti_candidate"])
                self.assertIn(code, {x["code"] for x in reconcile(packet)["findings"]})
        with self.assertRaises(ValueError):
            json.loads('{"x": 1, "x": 2}', object_pairs_hook=unique_object)

    def test_cli_returns_machine_readable_result_and_exit_code(self):
        for name, expected in [("clean.json", 0), ("wrong-link.json", 1)]:
            result = subprocess.run([sys.executable, str(HERE / "reconcile.py"),
                                     str(HERE / "fixtures" / name)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertIn("findings", json.loads(result.stdout))


if __name__ == "__main__":
    unittest.main()
