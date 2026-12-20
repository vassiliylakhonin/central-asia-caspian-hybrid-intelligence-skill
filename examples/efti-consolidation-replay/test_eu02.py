import json
import unittest
from pathlib import Path

from eu02 import verify_eu02

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def read(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class Eu02Test(unittest.TestCase):
    def setUp(self):
        self.clean = read("clean.json")
        self.export = {"movement_ref": "DEMO-FERRY-01", "eFTI41": "0.100", "eFTI42": "TNE"}

    def verify(self, export=None, links=None):
        return verify_eu02(self.clean["source"], self.clean["consolidated_ecmr"],
                           self.export if export is None else export, links)

    def links(self, fixture, movement="DEMO-FERRY-01"):
        return {"movement_ref": movement, "packages": read(fixture)["efti_candidate"]}

    def test_equivalent_mass_across_supported_units(self):
        for value, unit in [("100", "KGM"), ("0.100", "TNE"), ("100000", "GRM")]:
            with self.subTest(unit=unit):
                result = self.verify(dict(self.export, eFTI41=value, eFTI42=unit),
                                     self.links("clean.json"))
                self.assertEqual(result["mass"], "match_in_scope")
                self.assertEqual(result["package_lineage"], "match_in_scope")
                self.assertFalse(result["efti_schema_validation_performed"])

    def test_fintraffic_zero_padding_is_exact(self):
        # Public efti-data-tools example: xsd/v0/examples/consignment-common.xml
        # at c1523c5a24ca132375f99a5479c9878c55e50290. The baseline is synthetic.
        one_kg = [dict(package_id="DEMO-P01", source_consignment="DEMO-A",
                       gross_mass_kg=1)]
        for literal, unit in [("1000.000000000000", "GRM"), ("1", "KGM")]:
            with self.subTest(literal=literal):
                result = verify_eu02(one_kg, one_kg, dict(
                    self.export, eFTI41=literal, eFTI42=unit))
                self.assertEqual(result["mass"], "match_in_scope")
                self.assertEqual(result["package_lineage"], "not_verified")
        changed = verify_eu02(one_kg, one_kg, dict(
            self.export, eFTI41="1001.000000000000", eFTI42="GRM"))
        self.assertIn({"code": "eu02.gross_mass_changed"}, changed["findings"])

    def test_nonzero_precision_is_not_rounded(self):
        for literal in ("100.0000001", "100.000000000001", "100.",
                        "10000000000000000.000000000000"):
            with self.subTest(literal=literal):
                result = self.verify(dict(self.export, eFTI41=literal, eFTI42="KGM"))
                self.assertEqual(result["mass"], "review")
                self.assertIn({"code": "eu02.mass_or_unit_invalid"}, result["findings"])
        # A supported sixth decimal remains significant.
        result = self.verify(dict(self.export, eFTI41="100.000001000", eFTI42="KGM"))
        self.assertIn({"code": "eu02.gross_mass_changed"}, result["findings"])

    def test_equal_mass_does_not_verify_links_without_operator_evidence(self):
        result = self.verify()
        self.assertEqual(result["mass"], "match_in_scope")
        self.assertEqual(result["package_lineage"], "not_verified")

    def test_equal_mass_does_not_hide_wrong_link_with_operator_evidence(self):
        result = self.verify(links=self.links("wrong-link.json"))
        self.assertEqual(result["mass"], "match_in_scope")
        self.assertEqual(result["package_lineage"], "review")
        self.assertIn({"code": "source_consignment.changed",
                       "transition": "consolidated_ecmr->operator_export",
                       "package_id": "DEMO-P02", "before": "DEMO-B", "after": "DEMO-A"},
                      result["findings"])

    def test_mismatched_movement_is_not_evidence(self):
        result = self.verify(links=self.links("clean.json", movement="OTHER"))
        self.assertEqual(result["package_lineage"], "not_verified")
        self.assertIn({"code": "operator.movement_not_matched"}, result["findings"])

    def test_missing_unit_invalid_unit_or_wrong_mass_never_passes(self):
        no_unit = dict(self.export)
        del no_unit["eFTI42"]
        for export, code in [(no_unit, "eu02.projection_invalid"),
                             (dict(self.export, eFTI42="LB"), "eu02.mass_or_unit_invalid"),
                             (dict(self.export, eFTI41="0.101"), "eu02.gross_mass_changed")]:
            with self.subTest(code=code):
                result = self.verify(export)
                self.assertEqual(result["mass"], "review")
                self.assertIn({"code": code}, result["findings"])
