"""Offline, caller-annotated observation metadata review for the corridor example."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from check_compact_packet import (  # noqa: E402
    COMPARISON_FIELDS, decide_document, nonempty, normalized,
)

MAX_BYTES = 64 * 1024
TARGET_FIELDS = {*COMPARISON_FIELDS, "coverage"}
ROW_FIELDS = {*TARGET_FIELDS, "source_id", "text", "edition", "publisher_id"}
LIMITS = [
    "Compares supplied labels only; no extraction, conversion, numeric reconciliation or forecast.",
    "Does not authenticate the records, establish actual coverage or prove source independence.",
    "Different editions need explicit review; matching labels never establish shipment or delivery.",
]


def compare(packet):
    def report(findings, *, base=None, independence="not_assessed"):
        return {
            "schema": "corridor-observation-comparison.v1",
            "status": "review" if findings else "comparable_metadata_in_scope",
            "findings": findings,
            "compact_document_check": base,
            "source_independence": independence,
            "limits": LIMITS,
        }

    if not isinstance(packet, dict) or set(packet) != {"evidence_mode", "target", "expected_editions", "rows"}:
        return report(["packet.invalid"])
    if packet["evidence_mode"] not in ("illustrative source packet", "user-provided sources"):
        return report(["packet.evidence_mode_invalid"])
    target, editions, rows = (packet[k] for k in ("target", "expected_editions", "rows"))
    if not isinstance(target, dict) or set(target) != TARGET_FIELDS or not all(
        nonempty(v) for v in target.values()
    ):
        return report(["target.incomplete"])
    if not isinstance(rows, list) or len(rows) != 2 or not all(isinstance(r, dict) for r in rows):
        return report(["rows.invalid"])
    if any(set(row) - ROW_FIELDS for row in rows):
        return report(["rows.invalid"])
    if any(not nonempty(row.get(k)) for row in rows for k in ("source_id", "text", *COMPARISON_FIELDS)):
        return report(["rows.comparison_fields_missing"])
    ids = [row["source_id"] for row in rows]
    if len(set(ids)) != 2:
        return report(["rows.source_ids_not_distinct"])
    if not isinstance(editions, dict) or set(editions) != set(ids) or not all(
        nonempty(v) for v in editions.values()
    ):
        return report(["expected_editions.incomplete"])

    # Retain the existing four-dimension comparison; no second algorithm for it.
    base = decide_document({
        "evidence_mode": packet["evidence_mode"],
        "sources": [{"source_id": r["source_id"], "text": r["text"]} for r in rows],
        "document_check": {
            "kind": "comparison",
            "target": {k: target[k] for k in COMPARISON_FIELDS},
            "rows": [{k: r[k] for k in ("source_id", *COMPARISON_FIELDS)} for r in rows],
        },
    })
    findings = []
    if base["status"] != "SUPPORTED":
        findings.extend("comparison." + field for field in base["different_fields"])
        if not findings:
            findings.append("comparison.invalid_or_incomplete")
    for row in rows:
        source = row["source_id"]
        if not nonempty(row.get("coverage")):
            findings.append("coverage.missing:" + source)
        elif normalized(row["coverage"]) != normalized(target["coverage"]):
            findings.append("coverage.mismatch:" + source)
        if not nonempty(row.get("edition")):
            findings.append("edition.missing:" + source)
        elif row["edition"] != editions[source]:
            findings.append("edition.mismatch:" + source)
        if not nonempty(row.get("publisher_id")):
            findings.append("publisher.missing:" + source)

    independence = "not_assessed"
    if all(nonempty(row.get("publisher_id")) for row in rows):
        if normalized(rows[0]["publisher_id"]) == normalized(rows[1]["publisher_id"]):
            independence = "same_declared_publisher"
        else:
            independence = "different_declared_publishers_independence_unverified"
    return report(findings, base=base, independence=independence)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        with args.packet.open("rb") as file:
            raw = file.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("oversize JSON")
        packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError, RecursionError):
        packet = None
    result = compare(packet)
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["status"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
