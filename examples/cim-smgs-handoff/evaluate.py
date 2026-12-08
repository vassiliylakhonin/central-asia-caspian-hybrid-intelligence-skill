"""Run both versions on a frozen corpus. V1's first row adapter is explicit."""
import json
from collections import Counter
from pathlib import Path
import check
import v1

def adapt(record):
    slots=record.get("lines",[])
    return {"document_id":record.get("document_id"),"consignee":record.get("consignee"),
            "goods_gross_mass": slots[0].get("mass") if slots else None}

def positional(source, output):
    # Stronger baseline: use V1 field checks on every positional pair and
    # flag different line counts; no knowledge of stable IDs or weight scope.
    a,b=source.get("lines",[]),output.get("lines",[])
    return bool(len(a)!=len(b) or any(v1.compare(
        adapt(dict(source,lines=[x])),adapt(dict(output,lines=[y]))
    ) for x,y in zip(a,b)))

def main():
    # No retrospective edits to v1. Run the original corpus with the real function.
    orig=check.read_json(Path("v1-fixtures.json"))
    assert all(v1.compare(x["before"],x["after"])==x["expected"] for x in orig)
    cases=check.read_json(Path("fixtures.json"))
    out=Counter()
    for c in cases:
        old=v1.compare(adapt(c["before"]),adapt(c["after"]))
        pos=positional(c["before"],c["after"])
        new=check.compare(c["before"],c["after"])
        exp=sorted(c["expected"])
        out["cases"]+=1
        out["review_expected"]+=bool(exp)
        out["clear_expected"]+=not exp
        for name,got in (("v1",old),("positional",pos),("v2",new)):
            out[f"{name}_decision_correct"]+=bool(got)==bool(exp)
            out[f"{name}_missed"]+=bool(exp) and not got
            out[f"{name}_false_alarm"]+=not exp and bool(got)
        exact=[x["label"] for x in new]==exp
        out["v2_exact"]+=exact
        print(f"{c['case']:<33} expected={'REVIEW' if exp else 'CLEAR':<6}"
              f" v1={'REVIEW' if old else 'CLEAR':<6} positional={'REVIEW' if pos else 'CLEAR':<6} v2={'REVIEW' if new else 'CLEAR':<6} exact={exact}")
    print(json.dumps(dict(out),indent=2))
    assert out["v2_exact"]==len(cases)
if __name__=="__main__": main()
