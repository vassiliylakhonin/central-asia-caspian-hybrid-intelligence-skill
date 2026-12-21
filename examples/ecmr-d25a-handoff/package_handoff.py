"""Check package links and gross weights by confirmed goods-line ID offline."""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re

from lxml import etree
from replay_d25a import R, cons, path, rows
from validate_pairs import MAX_XML, parser

MAX_EXPORT = 256 * 1024
MAX_PACKAGES = 1000
PROFILE = "d25a-global-id-package-links.v1"
SCHEMA = "package-handoff-discrepancy.v1"
SCOPE = "package_to_goods_line_association_and_gross_weight_by_global_id"


def token(value):
    return (isinstance(value, str) and 0 < len(value) <= 128
            and value == value.strip() and value.isprintable())


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def bounded_read(file, limit):
    with file.open("rb") as handle:
        data = handle.read(limit + 1)
    if len(data) > limit:
        raise ValueError("input exceeds limit")
    return data


def gross_kg(line):
    measures = line.findall(path("GrossWeightMeasure"))
    if len(measures) != 1 or len(measures[0]) or measures[0].get("unitCode") != "KGM":
        return None
    text = (measures[0].text or "").strip()
    # Use the XSD decimal spelling only. Decimal also accepts exponents and NaN.
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", text):
        return None
    return Decimal(text)


def extract(xml):
    root = etree.fromstring(xml, parser())
    entries = root.findall(f"{{{R}}}SpecifiedSupplyChainConsignment")
    if root.getroottree().docinfo.doctype or root.tag != f"{{{R}}}eCMR" or len(entries) != 1:
        raise ValueError("not one local eCMR consignment")
    c = cons(root)
    references = c.findall(path("ID"))
    if len(references) != 1 or not token(references[0].text):
        raise ValueError("ambiguous consignment")
    counts, weights = {}, {}
    for line in rows(c):
        id_nodes = line.findall(path("GlobalID"))
        packages = line.findall(path("TransportLogisticsPackage"))
        qty_nodes = line.findall(path("TransportLogisticsPackage/ItemQuantity"))
        if len(id_nodes) != 1 or not token(id_nodes[0].text) or id_nodes[0].text in counts:
            raise ValueError("ambiguous GlobalID")
        if len(packages) != 1 or len(qty_nodes) != 1 or not qty_nodes[0].text or not re.fullmatch(
                r"[0-9]{1,4}(?:\.0{1,6})?", qty_nodes[0].text):
            raise ValueError("ambiguous package count")
        count = int(Decimal(qty_nodes[0].text))
        if count < 1 or count > MAX_PACKAGES:
            raise ValueError("package count outside local profile")
        counts[id_nodes[0].text] = count
        weights[id_nodes[0].text] = gross_kg(line)
    if not counts or sum(counts.values()) > MAX_PACKAGES:
        raise ValueError("package count outside local profile")
    return references[0].text, counts, weights


def check(sender, receiver, evidence, *, confirmed_profile=None):
    """Compare links and gross weights. No proof of physical custody or key authority."""
    findings = []

    def flag(code, **details):
        findings.append(dict(code=code, **details))

    def report():
        return dict(schema=SCHEMA, status="review" if findings else "match_in_scope",
                    validation_scope=SCOPE,
                    xml_schema_validation_performed=False, physical_custody_verified=False,
                    findings=findings)

    if confirmed_profile != PROFILE:
        flag("identity.profile_unconfirmed")
        return report()
    if not isinstance(evidence, dict) or set(evidence) - {"sender", "receiver"}:
        flag("evidence.invalid")
        return report()
    extracted, maps = {}, {}
    complete = set()
    for side, data in (("sender", sender), ("receiver", receiver)):
        try:
            if not isinstance(data, bytes) or len(data) > MAX_XML:
                raise ValueError("invalid XML bytes")
            reference, counts, weights = extract(data)
        except (ValueError, etree.XMLSyntaxError):
            flag("xml.profile_invalid", side=side)
            continue
        extracted[side] = (reference, weights)
        record = evidence.get(side)
        if record is None:
            flag("evidence.packages_missing", side=side)
            continue
        if not isinstance(record, dict) or set(record) not in ({"xml_sha256"}, {"xml_sha256", "packages"}):
            flag("evidence.invalid", side=side)
            continue
        if record["xml_sha256"] != sha256(data).hexdigest():
            flag("evidence.xml_binding_mismatch", side=side)
            continue
        packages = record.get("packages")
        if packages is None or packages == []:
            flag("evidence.packages_missing", side=side)
            continue
        if not isinstance(packages, list) or len(packages) > MAX_PACKAGES:
            flag("evidence.invalid", side=side)
            continue
        links = {}
        invalid_rows = 0
        duplicates = set()
        malformed_ids = set()
        unidentified_row = False
        for item in packages:
            if (not isinstance(item, dict) or set(item) != {"package_id", "line_id"}
                    or not all(token(item[k]) for k in ("package_id", "line_id"))):
                flag("evidence.package_invalid", side=side)
                invalid_rows += 1
                package = item.get("package_id") if isinstance(item, dict) else None
                if token(package):
                    malformed_ids.add(package)
                else:
                    unidentified_row = True
                continue
            package, line = item["package_id"], item["line_id"]
            if package in links or package in duplicates:
                flag("package.duplicate", side=side, package_id=package)
                links.pop(package, None)
                duplicates.add(package)
                continue
            links[package] = line
        # A malformed row with a recognizable ID makes that ID ambiguous,
        # including when another row supplies a syntactically valid link.
        for package in malformed_ids:
            links.pop(package, None)
        if not links:
            continue
        actual = Counter(links.values())
        # Each rejected row or ambiguous ID could account for at most one
        # missing link. An excess of distinct usable IDs is still provable.
        unresolved = invalid_rows + len(duplicates)
        for line in sorted(actual.keys() | counts.keys()):
            if line not in counts:
                flag("line.unknown", side=side, line_id=line)
            elif not actual[line] <= counts[line] <= actual[line] + unresolved:
                flag("line.package_count_mismatch", side=side, line_id=line,
                     declared=counts[line], linked=actual[line])
        if not unidentified_row:
            maps[side] = links
        if not unresolved:
            complete.add(side)

    if len(extracted) != 2:
        return report()
    sender_ref, sent_kg = extracted["sender"]
    receiver_ref, received_kg = extracted["receiver"]
    if sender_ref != receiver_ref:
        flag("consignment.reference_mismatch")
        return report()
    if sent_kg.keys() != received_kg.keys():
        flag("line.key_set_changed")
        return report()
    if len(complete) == 2:
        for line in sorted(sent_kg):
            lhs, rhs = sent_kg[line], received_kg[line]
            if lhs is None or rhs is None:
                flag("line.gross_weight_unconfirmed", line_id=line)
            elif lhs != rhs:
                flag("line.gross_weight_changed", line_id=line,
                     sender_kg=format(lhs, "f"), receiver_kg=format(rhs, "f"))
    if len(maps) == 2:
        before, after = maps["sender"], maps["receiver"]
        both_complete = len(complete) == 2
        # With incomplete exports compare only independently identified links.
        keys = before.keys() | after.keys() if both_complete else before.keys() & after.keys()
        for package in sorted(keys):
            lhs, rhs = before.get(package), after.get(package)
            if lhs is None:
                flag("package.extra", package_id=package, receiver_line_id=rhs)
            elif rhs is None:
                flag("package.missing", package_id=package, sender_line_id=lhs)
            elif lhs != rhs and (both_complete or (lhs in sent_kg and rhs in received_kg)):
                flag("package.line_reassigned", package_id=package, sender_line_id=lhs,
                     receiver_line_id=rhs)
    return report()


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("sender", type=Path)
    cmd.add_argument("receiver", type=Path)
    cmd.add_argument("package_links", type=Path)
    cmd.add_argument("--confirmed-profile", choices=[PROFILE])
    args = cmd.parse_args()
    try:
        result = check(bounded_read(args.sender, MAX_XML), bounded_read(args.receiver, MAX_XML),
                       json.loads(bounded_read(args.package_links, MAX_EXPORT),
                                  object_pairs_hook=unique_object),
                       confirmed_profile=args.confirmed_profile)
    except (OSError, ValueError, RecursionError):
        result = dict(schema=SCHEMA, status="review",
                      validation_scope=SCOPE,
                      xml_schema_validation_performed=False, physical_custody_verified=False,
                      findings=[dict(code="input.invalid")])
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["status"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
