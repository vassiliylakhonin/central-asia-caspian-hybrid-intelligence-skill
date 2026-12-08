"""Synthetic fixtures with explicit expected findings, fixed before comparison."""
from copy import deepcopy
import json

def line(key, value, unit="KGM", scope="goods_item"):
    return {"line_id":key, "mass":{"value":value, "unit":unit, "scope":scope}}

BASE={"document_id":"000701","consignee":"Demo Recipient A",
      "lines":[line("001","4000"),line("002","5000"),line("003","3500")]}
def build():
    cases=[]
    def add(name, expected=(), before=None, after=None):
        cases.append(dict(case=name, before=deepcopy(BASE if before is None else before),
                          after=deepcopy(BASE if after is None else after), expected=list(expected)))
    def lines(*xs): return dict(BASE,lines=list(xs))
    a,b,c=BASE["lines"]
    add("unchanged")
    add("reordered",after=lines(c,a,b))
    add("equal-kg",after=lines(a,line("002","5000.00"),c))
    add("equal-tonnes",after=lines(a,b,line("003","3.5","TNE")))
    add("name-whitespace",after=dict(BASE,consignee=" Demo   Recipient A "))
    add("unicode-composition",before=dict(BASE,consignee="Café"),after=dict(BASE,consignee="Cafe\u0301"))
    add("lost-last",["output.line_missing:003"],after=lines(a,b))
    add("inserted",["output.line_added:004"],after=lines(a,b,c,line("004","25")))
    add("swapped-masses-same-total",["mass_changed:002","mass_changed:003"],
        after=lines(a,line("002","3500"),line("003","5000")))
    add("shipment-mass-copied-to-last",["output.mass_wrong_scope:003"],
        after=lines(a,b,line("003","12500",scope="shipment")))
    add("same-number-wrong-scope",["output.mass_wrong_scope:003"],
        after=lines(a,b,line("003","3500",scope="shipment")))
    add("unknown-unit",["output.mass_invalid:003"],after=lines(a,b,line("003","3500","KG")))
    add("removed-unit",["output.mass_invalid:003"],after=lines(a,b,line("003","3500",None)))
    add("duplicate-output-key",["output.line_duplicate:002"],after=lines(a,b,c,b))
    add("duplicate-source-key",["source.line_duplicate:002"],before=lines(a,b,b,c))
    add("blank-key",["output.line_id_invalid:2"],after=lines(a,b,line("","3500")))
    add("missing-scope",["output.mass_wrong_scope:001"],after=lines(line("001","4000",scope=None),b,c))
    add("zeroes-lost",["document_id_changed"],after=dict(BASE,document_id="701"))
    add("recipient-replaced",["consignee_changed"],after=dict(BASE,consignee="Demo Sender A"))
    add("recipient-blank",["output.consignee_missing"],after=dict(BASE,consignee=" "))
    add("source-document-missing",["source.document_id_missing"],before=dict(BASE,document_id=None))
    add("all-lines-lost",["output.lines_empty"],after=lines())
    add("negative",["output.mass_invalid:003"],after=lines(a,b,line("003","-1")))
    add("no-identifier-coercion",["output.document_id_invalid"],after=dict(BASE,document_id=701))
    add("equipment-mass",["output.mass_wrong_scope:003"],after=lines(a,b,line("003","3500",scope="wagon_tare")))
    add("missing-source-mass",["source.mass_invalid:003"],before=lines(a,b,line("003",None)))
    add("scope-and-header",["consignee_changed","output.mass_wrong_scope:003"],
        after=dict(lines(a,b,line("003","3500",scope="shipment")),consignee="Wrong Recipient"))
    return cases

if __name__=="__main__":
    print(json.dumps(build(),ensure_ascii=False,indent=2))
