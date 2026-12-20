"""Offline groupage reconciliation of three normalized synthetic snapshots."""
import argparse
import json
from pathlib import Path

FIELDS = {"package_id", "source_consignment", "gross_mass_kg"}
STAGES = ("source", "consolidated_ecmr", "efti_candidate")
MAX_PACKAGES = 1000
MAX_INPUT = 256 * 1024


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def valid_id(value):
    return (isinstance(value, str) and 0 < len(value) <= 80
            and value.isprintable() and value == value.strip())


def reconcile(packet):
    findings = []
    stages = {}
    totals = {}

    def flag(code, **details):
        findings.append(dict(code=code, **details))

    def report():
        return dict(
            scope="synthetic_normalized_groupage_only",
            status="review" if findings else "match_in_scope",
            efti_schema_validation_performed=False,
            totals=totals,
            findings=findings,
        )

    if not isinstance(packet, dict) or set(packet) != set(STAGES):
        flag("packet.invalid")
        return report()
    for stage in STAGES:
        rows = packet[stage]
        if not isinstance(rows, list) or not 0 < len(rows) <= MAX_PACKAGES:
            flag("stage.invalid", stage=stage)
            continue
        by_id = {}
        for index, row in enumerate(rows):
            if (not isinstance(row, dict) or set(row) != FIELDS
                    or not valid_id(row["package_id"])
                    or not valid_id(row["source_consignment"])
                    or type(row["gross_mass_kg"]) is not int
                    or not 0 < row["gross_mass_kg"] <= 100_000):
                flag("package.invalid", stage=stage, row=index + 1)
                continue
            key = row["package_id"]
            if key in by_id:
                flag("package.duplicate", stage=stage, package_id=key)
                continue
            by_id[key] = row
        if len(by_id) == len(rows):
            stages[stage] = by_id
            totals[stage] = dict(
                package_count=len(rows),
                gross_mass_kg=sum(row["gross_mass_kg"] for row in rows),
            )
    if "source" in stages and len({row["source_consignment"]
                                  for row in stages["source"].values()}) != 2:
        flag("source.expected_two_consignments")
    for left, right in zip(STAGES, STAGES[1:]):
        if left not in stages or right not in stages:
            continue
        before, after = stages[left], stages[right]
        change = f"{left}->{right}"
        for key in sorted(before.keys() - after.keys()):
            flag("package.missing", transition=change, package_id=key)
        for key in sorted(after.keys() - before.keys()):
            flag("package.unexpected", transition=change, package_id=key)
        for key in sorted(before.keys() & after.keys()):
            for field in ("source_consignment", "gross_mass_kg"):
                if before[key][field] != after[key][field]:
                    flag(f"{field}.changed", transition=change, package_id=key,
                         before=before[key][field], after=after[key][field])
    return report()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        with args.packet.open("rb") as handle:
            data = handle.read(MAX_INPUT + 1)
        if len(data) > MAX_INPUT:
            raise ValueError("input exceeds limit")
        result = reconcile(json.loads(data, object_pairs_hook=unique_object))
    except (ValueError, OSError, RecursionError):
        result = reconcile(None)
    print(json.dumps(result, indent=2))
    return int(result["status"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
