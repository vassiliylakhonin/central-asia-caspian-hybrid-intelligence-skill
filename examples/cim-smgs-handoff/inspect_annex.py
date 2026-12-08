#!/usr/bin/env python3
"""Read the historical UN Annex 9 example, without filling in missing fields."""
import hashlib
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SOURCE = "https://unttc.org/sites/unttc/files/2022-10/Annex%209.%20CIM-SMGS.XML_.txt"
SHA = "250dc9dccae24432f505fdf858a67d9ecec6ac46fd060e07bd0f2c3e6723d4b5"
XSI = "{http://www.w3.org/2001/XMLSchema-instance}"
ROOT = "CIM-SMGSConsignmentNote"
LIMIT = 1_000_000

def leaf(parent, path):
    nodes=parent.findall(path)
    if not nodes:
        return {"state":"absent"}
    if len(nodes)!=1:
        return {"state":"ambiguous","matches":len(nodes)}
    x=nodes[0]
    if len(x):
        return {"state":"non_scalar"}
    raw=(x.text or "").strip()
    if not raw:
        return {"state":"blank"}
    return {"state":"present","value":raw}

def inspect(data):
    if len(data)>LIMIT:
        raise ValueError("XML is too large for this reference-example parser.")
    raw=data.decode("utf-8-sig")
    if "\x00" in raw or "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
        raise ValueError("DTD/entities and null characters are not accepted.")
    root=ET.fromstring(raw)
    if root.tag!=ROOT:
        raise ValueError("Unsupported root; this reader is specific to historical Annex 9, not D25A.")
    headers={"document_id":leaf(root,"ConsignmentNumber"),
             "consignee":leaf(root,"Consignee/ConsigneeName")}
    items=[]
    for n,good in enumerate(root.findall("Goods"),1):
        # Display position for inspection only. It is not a key for before/after alignment.
        items.append({"display_position":n,
                      "documented_stable_line_key":"not_available",
                      "gross_mass":leaf(good,"GrossMass"),
                      "other_weight_not_used_as_gross_mass":leaf(good,"Weight"),
                      "nhm_code_not_used_as_line_key":leaf(good,"NHMCode")})
    return {"source_sha256":hashlib.sha256(data).hexdigest(),
            "is_exact_public_annex9":hashlib.sha256(data).hexdigest()==SHA,
            "xml_root":root.tag,"schema_hint":"present_not_resolved" if root.get(XSI+"noNamespaceSchemaLocation") else "absent",
            "headers":headers,"goods":items,"status":"REVIEW",
            "reason":"No confirmed stable goods-line key or weight unit rules for this reference format.",
            "emits_comparator_input":False}

if __name__=="__main__":
    try:
        with Path(sys.argv[1]).open("rb") as handle:
            report=inspect(handle.read(LIMIT+1))
    except (ValueError,ET.ParseError,OSError) as ex:
        raise SystemExit(str(ex)) from None
    print(json.dumps(report,ensure_ascii=False,indent=2))
