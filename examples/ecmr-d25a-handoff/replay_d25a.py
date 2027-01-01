"""Offline replay using the unmodified, pinned D25A XSDs from the supplied archive."""
import argparse
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile
from lxml import etree as E
from validate_pairs import MAX_XML, bundle_guard, parser, validate

ENTRY = "eCMR_100pD25A.xsd"
VERSION = "100.D25A"
# This test profile explicitly treats SequenceNumeric as a shared, stable key.
SYNTHETIC_STABLE_KEY = "SequenceNumeric"
UNCONFIRMED_LINE_KEY_CASES = {"equal_mass_reordered_renumbered", "equal_mass_unchanged_no_key"}
ARCHIVE_SHA256 = "1b9a32fdec961d53db3ea285642e6fd1004a1fd7ad888f3f49ae867a1ea9f325"
R = "urn:un:unece:uncefact:data:standard:eCMR:100"
A = "urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
FIELDS = {
    "consignor": "ConsignorTradeParty/ID", "consignee": "ConsigneeTradeParty/ID",
    "carrier": "CarrierTradeParty/ID",
    "pickup_country": "CarrierAcceptanceLogisticsLocation/CountryID",
    "delivery_country": "ConsigneeReceiptLogisticsLocation/CountryID",
}
# Frozen expected outcomes, distinct synthetic consignments on an illustrative KZ–UZ handoff.
CASES = [
 ("unchanged", "pass", []), ("format", "pass", []), ("reorder", "pass", []),
 ("equivalent_decimal", "pass", []), ("display_only", "pass", []),
 ("carrier_changed", "review", ["carrier"]),
 ("role_swap", "review", ["consignee", "consignor"]),
 ("location_changed", "review", ["delivery_country"]),
 ("weight_changed", "review", ["goods.weight"]),
 ("quantity_changed", "review", ["goods.quantity"]),
 ("line_lost", "review", ["goods.set"]),
 ("duplicate_line", "review", ["goods.keys"]),
 ("missing_carrier", "review", ["carrier.missing"]),
 ("wrong_reference", "review", ["reference"]),
 ("invalid_country_code", "reject", []), ("unsupported_tonne_unit", "reject", []),
 ("missing_required_consignment", "reject", []),
 ("malformed", "reject", []),
 ("equal_mass_reordered_renumbered", "review", ["goods.line_identity_unconfirmed"]),
 ("equal_mass_unchanged_no_key", "review", ["goods.line_identity_unconfirmed"]),
]


def path(s):
    return '/'.join(f'{{{A}}}{part}' for part in s.split('/'))


def add(node, label, value=None, ns=A, **attrs):
    e = E.SubElement(node, f'{{{ns}}}{label}', **attrs)
    if value is not None:
        e.text = str(value)
    return e


def doc(n, case=None):
    root = E.Element(f'{{{R}}}eCMR', nsmap={'rsm': R, 'ram': A})
    header = add(root, "ExchangedDocument", ns=R)
    add(header, "ID", f"DEMO-{n:03}")
    c = add(root, "SpecifiedSupplyChainConsignment", ns=R)
    add(c, "ID", f"DEMO-CONS-{n:03}")
    for label, v in (("ConsignorTradeParty", "DEMO-SENDER"), ("ConsigneeTradeParty", "DEMO-RECEIVER"), ("CarrierTradeParty", "DEMO-CARRIER")):
        add(add(c, label), "ID", f"{v}-{n:03}")
    for label, v in (("CarrierAcceptanceLogisticsLocation", "KZ"), ("ConsigneeReceiptLogisticsLocation", "UZ")):
        add(add(c, label), "CountryID", v)
    for i, kg in enumerate((1000 + n, 500 + n), 1):
        row = add(c, "IncludedSupplyChainConsignmentItem")
        add(row, "SequenceNumeric", i)
        add(row, "GrossWeightMeasure", kg, unitCode="KGM")
        # Package count is modeled by the package element, not TariffQuantity.
        if case in UNCONFIRMED_LINE_KEY_CASES:
            # Distinct cargo identities, but the same mass and package count.
            row.find(path("GrossWeightMeasure")).text = "1250.00000"
            add(row, "GlobalID", f"DEMO-ROW-{i}")
        add(add(row, "TransportLogisticsPackage"), "ItemQuantity",
            12 if case in UNCONFIRMED_LINE_KEY_CASES else 10*i+n)
    return root


def cons(root):
    return root.find(f'{{{R}}}SpecifiedSupplyChainConsignment')


def rows(c):
    return c.findall(path("IncludedSupplyChainConsignmentItem"))


def mutate(root, case):
    c = cons(root)
    w = rows(c)[0].find(path("GrossWeightMeasure"))
    if case == "carrier_changed":
        c.find(path(FIELDS["carrier"])).text = c.findtext(path(FIELDS["consignor"]))
    elif case == "role_swap":
        left, right = (c.find(path(FIELDS[role])) for role in ("consignor", "consignee"))
        left.text, right.text = right.text, left.text
    elif case == "location_changed":
        c.find(path(FIELDS["delivery_country"])).text = "KZ"
    elif case == "invalid_country_code":
        c.find(path(FIELDS["delivery_country"])).text = "ZZZ"
    elif case == "weight_changed":
        w.text = str(Decimal(w.text) + 10)
    elif case == "quantity_changed":
        rows(c)[0].find(path("TransportLogisticsPackage/ItemQuantity")).text = "99"
    elif case == "line_lost":
        c.remove(rows(c)[1])
    elif case == "duplicate_line":
        rows(c)[1].find(path("SequenceNumeric")).text = "1"
    elif case == "missing_carrier":
        c.remove(c.find(path("CarrierTradeParty")))
    elif case == "wrong_reference":
        c.find(path("ID")).text = "OTHER-CONSIGNMENT"
    elif case == "equivalent_decimal":
        w.text += ".000"
    elif case == "unsupported_tonne_unit":
        w.text = str(Decimal(w.text) / 1000)
        w.set("unitCode", "TNE")
    elif case == "reorder":
        c.append(rows(c)[0])
    elif case == "equal_mass_reordered_renumbered":
        c.append(rows(c)[0])
        for i, row in enumerate(rows(c), 1):
            row.find(path("SequenceNumeric")).text = str(i)
    elif case == "display_only":
        add(root.find(f'{{{R}}}ExchangedDocument'), "Remarks", "Fictional receiver display note")
    elif case == "missing_required_consignment":
        root.remove(c)
    data = E.tostring(root, pretty_print=case == "format", encoding="UTF-8")
    return data[:-8] if case == "malformed" else data


def cargo(c):
    # SequenceNumeric is an agreed stable key only for this demonstration.
    result = {}
    for row in rows(c):
        key = Decimal(row.findtext(path("SequenceNumeric")))
        if key in result:
            return None
        w = row.find(path("GrossWeightMeasure"))
        amounts = row.findall(path("TransportLogisticsPackage/ItemQuantity"))
        if w is None or w.get("unitCode") != "KGM" or len(amounts) != 1:
            return None
        result[key] = (Decimal(w.text),
                       Decimal(amounts[0].text))
    return result or None


def compare_document_ids(left, right, *, agreed_document_id=None):
    """Optional exact-ID profile. No schema, crosswalk or authenticity claims."""
    def token(value):
        return (isinstance(value, str) and 0 < len(value) <= 128
                and value == value.strip() and value.isprintable())

    # A matching pair is not evidence that these IDs were the intended ones.
    if not token(agreed_document_id):
        return ["document.identity_unconfirmed"]
    findings = []
    for side, file in (("sender", left), ("receiver", right)):
        try:
            with Path(file).open("rb") as handle:
                raw = handle.read(MAX_XML + 1)
            if len(raw) > MAX_XML:
                raise ValueError("oversized XML")
            root = E.fromstring(raw, parser())
            if root.tag != f"{{{R}}}eCMR" or root.getroottree().docinfo.doctype:
                raise ValueError("unexpected document")
            headers = root.findall(f"{{{R}}}ExchangedDocument")
            ids = headers[0].findall(path("ID")) if len(headers) == 1 else []
            if len(ids) != 1 or len(ids[0]) or not token(ids[0].text):
                raise ValueError("missing or ambiguous ID")
        except (OSError, ValueError, E.XMLSyntaxError):
            findings.append(f"document.{side}.identity_invalid")
            continue
        if ids[0].text != agreed_document_id:
            findings.append(f"document.{side}.identity_mismatch")
    return findings


def compare(left, right, *, agreed_line_key=None):
    if agreed_line_key not in (None, SYNTHETIC_STABLE_KEY):
        raise ValueError("unsupported agreed line key")
    a, b = [cons(E.parse(str(f), parser()).getroot()) for f in (left, right)]
    ref = a.findtext(path("ID"))
    if not ref or ref != b.findtext(path("ID")):
        return ["reference"]
    out = []
    for field, locator in FIELDS.items():
        x, y = (c.findtext(path(locator)) for c in (a, b))
        if not x or not y:
            out.append(field + ".missing")
        elif x != y:
            out.append(field)
    if agreed_line_key is None:
        # An ordinal or populated ID alone does not prove common row identity.
        return sorted([*out, "goods.line_identity_unconfirmed"])
    x, y = cargo(a), cargo(b)
    if x is None or y is None:
        out.append("goods.keys")
    else:
        if x.keys() != y.keys():
            out.append("goods.set")
        for i, field in enumerate(("goods.weight", "goods.quantity")):
            if any(x[k][i] != y[k][i] for k in x.keys() & y.keys()):
                out.append(field)
    return sorted(out)


def run(archive, emit=None):
    archived = archive.read_bytes()
    if sha256(archived).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("archive differs from the exact supplied Schema.zip")
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        xsd = folder / "xsd"
        xsd.mkdir()
        with ZipFile(io.BytesIO(archived)) as z:
            names_seen = set()
            for entry in z.infolist():
                name = Path(entry.filename.replace(chr(92), "/")).name
                if not name.endswith(".xsd"):
                    continue
                if name in names_seen or entry.file_size > 2_000_000:
                    raise ValueError("invalid XSD entry")
                names_seen.add(name)
                (xsd / name).write_bytes(z.read(entry))
        bundle_guard(xsd)
        root = E.parse(str(xsd / ENTRY), parser())
        assert root.getroot().get("version") == VERSION
        assert root.getroot().get("targetNamespace") == R
        schema = E.XMLSchema(root)
        receipts = []
        for n, (case, expected, expected_codes) in enumerate(CASES, 1):
            fixture = (emit or folder) / case
            fixture.mkdir(parents=True, exist_ok=True)
            a, b = fixture / "sender.xml", fixture / "receiver.xml"
            a.write_bytes(E.tostring(doc(n, case), encoding="UTF-8"))
            b.write_bytes(mutate(doc(n, case), case))
            key = None if case in UNCONFIRMED_LINE_KEY_CASES else SYNTHETIC_STABLE_KEY
            va, vb = validate(a, schema), validate(b, schema)
            assert va == "valid_for_supplied_xsd", (case, va, schema.error_log)
            if vb != "valid_for_supplied_xsd":
                status, codes = "reject", []
            else:
                if case in UNCONFIRMED_LINE_KEY_CASES:
                    assert compare(a, b, agreed_line_key=SYNTHETIC_STABLE_KEY) == [], (
                        case, "negative control must look unchanged under ordinal-only matching")
                if case == "equal_mass_reordered_renumbered":
                    left_ids, right_ids = [
                        [row.findtext(path("GlobalID")) for row in rows(cons(E.parse(str(f), parser()).getroot()))]
                        for f in (a, b)
                    ]
                    assert len(set(left_ids)) == 2 and right_ids == left_ids[::-1]
                codes = compare(a, b, agreed_line_key=key)
                status = "review" if codes else "pass"
            assert (status, codes) == (expected, expected_codes), (case, status, codes, vb)
            receipts.append({"case": case, "sender_schema": va, "receiver_schema": vb,
                             "combined_result": status, "review_fields": codes,
                             "agreed_line_key": key})
    return {"schema_version": VERSION, "root_xsd": ENTRY, "archive_sha256": ARCHIVE_SHA256,
            "xsd_count": len(names_seen), "input":"synthetic", "results": receipts}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--emit-fixtures", type=Path)
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.emit_fixtures), indent=2))
