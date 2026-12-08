#!/usr/bin/env python3
"""Audit normalized rail handoffs; this is not an XML or EDI parser."""
import json
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

FACTORS = {"KGM": 1, "TNE": 1000}
NUMBER = re.compile(r"[0-9]{1,24}(?:[.][0-9]{1,12})?\Z")

def finding(out, code, *, line=None, before=None, after=None):
    label = f"{code}:{line}" if line is not None else code
    out.append({"label":label,"before":before,"after":after})

def normalized_text(value, is_key):
    if not isinstance(value,str):
        return None
    if is_key:
        return value if value.strip() and value.strip() == value else None
    return " ".join(unicodedata.normalize("NFC",value).split()) or None

def compare(source, output):
    result=[]
    indexes=[]
    for name in ("document_id","consignee"):
        values=[]
        for side, doc in (("source",source),("output",output)):
            raw=doc.get(name)
            key=name=="document_id"
            value=normalized_text(raw,key)
            if value is None:
                kind="missing" if raw is None or isinstance(raw,str) and not raw.strip() else "invalid"
                finding(result,f"{side}.{name}_{kind}",**({"before":raw} if side=="source" else {"after":raw}))
            values.append(value)
        if all(x is not None for x in values) and values[0]!=values[1]:
            finding(result,f"{name}_changed",before=source[name],after=output[name])
    for side,doc in (("source",source),("output",output)):
        bad_index=False
        rows=doc.get("lines")
        index={}
        if not isinstance(rows,list) or not rows:
            finding(result,f"{side}.lines_{'empty' if isinstance(rows,list) else 'invalid'}")
            indexes.append(None)
            continue
        for i,row in enumerate(rows):
            key=normalized_text(row.get("line_id") if isinstance(row,dict) else None,True)
            if key is None:
                finding(result,f"{side}.line_id_invalid",line=i)
                bad_index=True
                continue
            if key in index:
                finding(result,f"{side}.line_duplicate",line=key)
                bad_index=True
                continue
            raw=row.get("mass")
            value=None
            data_ok=isinstance(raw,dict)
            if data_ok and raw.get("scope")!="goods_item":
                code="mass_wrong_scope"
            else:
                amount=raw.get("value") if data_ok else None
                unit=raw.get("unit") if data_ok else None
                if isinstance(amount,str) and NUMBER.fullmatch(amount) and isinstance(unit,str) and unit in FACTORS:
                    value=Fraction(amount)*FACTORS[unit]
                code="mass_invalid"
            if value is None:
                finding(result,f"{side}.{code}",line=key,**({"before":raw} if side=="source" else {"after":raw}))
            index[key]=raw,value
        indexes.append(None if bad_index else index)
    left,right=indexes
    if left is not None and right is not None:
        for k in sorted(left.keys()-right.keys()):
            finding(result,"output.line_missing",line=k,before=left[k][0])
        for k in sorted(right.keys()-left.keys()):
            finding(result,"output.line_added",line=k,after=right[k][0])
        for k in sorted(left.keys()&right.keys()):
            (a,av),(b,bv)=left[k],right[k]
            if av is not None and bv is not None and av!=bv:
                finding(result,"mass_changed",line=k,before=a,after=b)
    return sorted(result,key=lambda f:f["label"])

def read_json(path):
    def checked_dict(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError(f"duplicate JSON key: {k}")
            d[k]=v
        return d
    return json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=checked_dict)

if __name__=="__main__":
    inputs=read_json(Path(sys.argv[1]))
    if not isinstance(inputs,dict) or not all(isinstance(inputs.get(x),dict) for x in ("before","after")):
        raise SystemExit("Expected a JSON object with before and after records.")
    report=compare(inputs["before"],inputs["after"])
    print(json.dumps({"status":"REVIEW" if report else "CLEAR","findings":report},ensure_ascii=False,indent=2))
    sys.exit(1 if report else 0)
