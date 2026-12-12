"""Offline check of the KTI geography fixture, not a live route-status engine."""

import json
from pathlib import Path


FIXTURE = Path(__file__).with_name("source-records.json")
REQUIREMENTS = {
    "current_movement": "Dated operator or terminal record for this service and direction.",
    "slot": "Carrier allocation for the requested date, service and equipment.",
    "shipment_confirmation": "Carrier booking confirmation tied to the specific shipment.",
}


def classify(packet, object_id, claimed_role):
    point = next((obj for obj in packet["osm"]["objects"] if obj["id"] == object_id), {})
    official = packet["official"]["named_nodes"].get(point.get("name_en"), {})
    supported = point.get("railway") == "station" and official.get("role") == claimed_role
    return {
        "geographic_match": "supported" if supported else "not_supported",
        "node": point.get("name_en"),
        "official_role": official.get("role"),
        "operational_evidence": {
            key: {"status": "not_established", "needs": requirement}
            for key, requirement in REQUIREMENTS.items()
        },
    }


if __name__ == "__main__":
    sources = json.loads(FIXTURE.read_text(encoding="utf-8"))
    print(json.dumps({
        "correct_border_node": classify(sources, 4025966922, "border_interface"),
        "wrong_border_node": classify(sources, 11021092777, "border_interface"),
    }, indent=2))
