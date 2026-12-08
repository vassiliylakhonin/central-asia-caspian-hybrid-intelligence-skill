#!/usr/bin/env python3
"""Compare already extracted, synthetic before/after rail shipment fields."""
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys
import unicodedata

FIELDS = ("document_id", "consignee", "goods_gross_mass")
FACTORS = {"KGM": Decimal(1), "TNE": Decimal(1000)}

def normalized(record, field):
    value = record.get(field)
    if value is None or value == "":
        return None
    if field == "goods_gross_mass":
        if not isinstance(value, dict) or value.get("unit") not in FACTORS:
            raise ValueError("missing or unsupported unit")
        try:
            amount = Decimal(value.get("value"))
        except (InvalidOperation, TypeError):
            raise ValueError("non-numeric weight") from None
        if not amount.is_finite() or amount < 0:
            raise ValueError("non-finite or negative weight")
        return amount * FACTORS[value["unit"]]
    if not isinstance(value, str):
        raise ValueError("expected text; identifiers must preserve leading zeros")
    return " ".join(unicodedata.normalize("NFC", value).split()) or None

def compare(before, after):
    findings = {}
    for field in FIELDS:
        values = []
        for side, record in (("source", before), ("output", after)):
            try:
                value = normalized(record, field)
            except ValueError:
                findings[field] = f"invalid_{side}"
                break
            if value is None:
                findings[field] = f"missing_{side}"
                break
            values.append(value)
        else:
            if values[0] != values[1]:
                findings[field] = "changed"
    return findings

def main(path):
    rows = json.loads(path.read_text(encoding="utf-8"))
    ok = True
    for row in rows:
        actual = compare(row["before"], row["after"])
        verdict = actual == row["expected"]
        print(row["case"], "PASS" if verdict else "FAIL", json.dumps(actual, ensure_ascii=False))
        ok &= verdict
    print(f"{len(rows)} scenarios; {'all matched expected results' if ok else 'unexpected result(s)'}")
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else "fixtures.json")))
