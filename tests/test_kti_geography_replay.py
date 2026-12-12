import json
from pathlib import Path
import runpy
import unittest


REPLAY = Path(__file__).resolve().parents[1] / "evals/specialist-lift/kti-geography/replay.py"
REPLAY_MODULE = runpy.run_path(str(REPLAY))


class KtiGeographyReplayTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads(REPLAY_MODULE["FIXTURE"].read_text(encoding="utf-8"))
        self.classify = REPLAY_MODULE["classify"]

    def test_correct_border_node_does_not_clear_operations(self):
        result = self.classify(self.packet, 4025966922, "border_interface")
        self.assertEqual(result["geographic_match"], "supported")
        self.assertEqual(
            set(result["operational_evidence"]),
            {"current_movement", "slot", "shipment_confirmation"},
        )
        for check in result["operational_evidence"].values():
            self.assertEqual(check["status"], "not_established")
            self.assertTrue(check["needs"])

    def test_real_station_on_same_route_does_not_substitute_for_border_node(self):
        result = self.classify(self.packet, 11021092777, "border_interface")
        self.assertEqual(result["geographic_match"], "not_supported")
        self.assertEqual(result["official_role"], "rail_station")

    def test_map_tag_without_official_route_reference_is_insufficient(self):
        del self.packet["official"]["named_nodes"]["Incheh Borun"]
        result = self.classify(self.packet, 4025966922, "border_interface")
        self.assertEqual(result["geographic_match"], "not_supported")

    def test_fixture_keeps_osm_versions_and_attribution(self):
        self.assertIn("OpenStreetMap contributors", self.packet["osm"]["attribution"])
        self.assertEqual(self.packet["osm"]["license"], "ODbL 1.0")
        for obj in self.packet["osm"]["objects"]:
            self.assertGreater(obj["version"], 0)
            self.assertRegex(obj["original_sha256"], r"^[a-f0-9]{64}$")
