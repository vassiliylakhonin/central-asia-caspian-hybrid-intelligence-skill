"""Validate local XML pairs against a locally supplied, unmodified XSD bundle."""
import argparse
import hashlib
import json
from pathlib import Path
from lxml import etree

MAX_XML = 128 * 1024


def parser():
    return etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True,
                           recover=False, huge_tree=False)


def fingerprint(folder):
    files = sorted(folder.rglob("*.xsd"))
    if not files:
        raise ValueError("no XSD files")
    rows = []
    for p in files:
        if p.is_symlink():
            raise ValueError("symlinks not permitted in local XSD bundle")
        rows.append([p.relative_to(folder).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()])
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(), len(rows)


def validate(path, schema):
    with path.open("rb") as f:
        b = f.read(MAX_XML + 1)
    if len(b) > MAX_XML:
        return "too_large"
    try:
        root = etree.fromstring(b, parser())
    except etree.XMLSyntaxError:
        return "malformed"
    if root.getroottree().docinfo.doctype:
        return "doctype_disallowed"
    return "valid_for_supplied_xsd" if schema.validate(root) else "invalid_for_supplied_xsd"


def bundle_guard(folder):
    # Compile only declared local includes/imports within the provided directory.
    for fp in folder.rglob("*.xsd"):
        doc = etree.parse(str(fp), parser=parser())
        if doc.docinfo.doctype:
            raise ValueError("doctype not allowed in schema")
        for tag in doc.xpath("//*[local-name()='import' or local-name()='include' or local-name()='redefine' or local-name()='override']"):
            loc = tag.get("schemaLocation")
            if loc is None:
                continue
            if ":" in loc or "%" in loc or "\\" in loc or loc.startswith("/"):
                raise ValueError("schema imports must be local relative paths")
            dependency = (fp.parent / loc).resolve(strict=True)
            if not dependency.is_relative_to(folder) or not dependency.is_file() or dependency.suffix != ".xsd":
                raise ValueError("schema import outside bundle or not an XSD")


def run(folder, rel, fixtures, labelled_release):
    folder = folder.resolve(strict=True)
    root = (folder / rel).resolve(strict=True)
    if not root.is_relative_to(folder) or root.suffix != ".xsd":
        raise ValueError("root XSD must be inside bundle")
    digest, count = fingerprint(folder)
    bundle_guard(folder)
    xsd = etree.parse(str(root), parser=parser())
    schema = etree.XMLSchema(xsd)
    data = []
    for case in sorted(fixtures.iterdir()):
        if not case.is_dir():
            continue
        s, r = case / "sender.xml", case / "receiver.xml"
        if s.is_symlink() or r.is_symlink():
            raise ValueError("symlink is not a fixture")
        data.append({"case": case.name, "sender": validate(s, schema), "receiver": validate(r, schema)})
    if not data:
        raise ValueError("no fixture pairs")
    return {"release_label_supplied_by_operator": labelled_release,
            "release_authenticity_verified": False,
            "target_namespace": xsd.getroot().get("targetNamespace"),
            "schema_bundle_fingerprint": digest, "xsd_count": count, "pairs": data}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--schema-dir", type=Path, required=True)
    p.add_argument("--root-xsd", required=True, help="Relative path inside XSD directory")
    p.add_argument("--fixtures", type=Path, required=True)
    p.add_argument("--release-label", required=True)
    inputs = p.parse_args()
    print(json.dumps(run(inputs.schema_dir, inputs.root_xsd, inputs.fixtures, inputs.release_label), indent=2))
