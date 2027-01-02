"""Opt-in synthetic quote -> event -> invoice line replay. No network or payment.
Reviewer-supplied tariff interpretation, not a real tariff or legal advice."""
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal, localcontext
import json
import re
import sys

MODE = "calendar_day_0_free_days_1_to_N_charge_through_return_inclusive"
MONEY = re.compile(r"^[0-9]{1,18}(?:\.[0-9]{1,6})?$")
CURRENCY = re.compile(r"^[A-Z]{3}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_DAYS = 366

def text(x):
    return isinstance(x, str) and bool(x.strip())

def day(x):
    if not isinstance(x, str) or not DAY.fullmatch(x):
        raise ValueError("invalid calendar date")
    return date.fromisoformat(x)

def money(x):
    if not isinstance(x, str) or not MONEY.fullmatch(x):
        raise ValueError("invalid unsigned decimal string")
    return Decimal(x)

def integer(x, lo, hi):
    if not isinstance(x, int) or isinstance(x, bool) or not lo <= x <= hi:
        raise ValueError("integer out of range")
    return x

def format_decimal(x):
    return format(x, "f")

def review(case):
    """Full, one-line invoice in one currency, one shipment/container, one interval.
    Disputed/missing evidence is not a proven mismatch; retain both kinds of findings.
    All input evidence references are caller-supplied, not authenticated."""
    review_findings, mismatch_findings = [], []
    def unknown(code): review_findings.append(code)
    def mismatch(code): mismatch_findings.append(code)
    def require_text(obj, key, prefix):
        value = obj.get(key)
        if not text(value):
            unknown(prefix + "." + key + "_missing")
            return None
        return value
    def parsed(fn, value, code):
        try: return fn(value)
        except (TypeError, ValueError): unknown(code); return None
    def compare(a, b, code):
        if a is not None and b is not None and a != b:
            mismatch(code)
    if not isinstance(case, dict) or case.get("format") != "synthetic-quote-invoice-event-review/v1":
        return {"status":"hold_for_review","findings":["packet_format_unsupported"],"confirmed_mismatches":[],
                "human_review_required":True,"authorization_granted":False}
    q, rule, events, invoice = (case.get(k) for k in ("quote", "rule", "events", "invoice"))
    if not (isinstance(q,dict) and isinstance(rule,dict) and isinstance(events,list) and isinstance(invoice,dict)):
        return {"status":"hold_for_review","findings":["packet_shape_unsupported"],"confirmed_mismatches":[],
                "human_review_required":True,"authorization_granted":False}
    qv = require_text(q,"rate_version","quote")
    rid = require_text(rule,"rate_version","rule")
    compare(qv,rid,"quote.rule_version_mismatch")
    qid = require_text(q,"quote_id","quote")
    cid = require_text(q,"container_id","quote")
    sid = require_text(q,"shipment_id","quote")
    require_text(q,"source_ref","quote")
    require_text(rule,"source_ref","rule")
    if q.get("acceptance_status") != "accepted_fixture": unknown("quote.acceptance_unconfirmed")
    if rule.get("mode") != MODE: unknown("rule.unsupported_day_count")
    free = parsed(lambda v: integer(v,0,MAX_DAYS),rule.get("free_days"),"rule.free_days_invalid")
    rate = parsed(money,rule.get("daily_rate"),"rule.rate_invalid")
    qrate = parsed(money,q.get("daily_rate"),"quote.rate_invalid")
    compare(qrate,rate,"quote.rule_rate_mismatch")
    qcur = require_text(q,"currency","quote")
    rcur = require_text(rule,"currency","rule")
    compare(qcur,rcur,"quote.rule_currency_mismatch")
    if any(v is not None and not CURRENCY.fullmatch(v) for v in (qcur,rcur)):
        unknown("currency.invalid")
    vf = parsed(day,rule.get("valid_from"),"rule.valid_from_invalid")
    vu = parsed(day,rule.get("valid_until"),"rule.valid_until_invalid")
    if vf is not None and vu is not None and vu < vf: mismatch("rule.validity_interval_invalid")
    accepted = parsed(day,q.get("accepted_on"),"quote.accepted_on_invalid")
    if accepted is not None and vf is not None and vu is not None and not vf <= accepted <= vu:
        mismatch("quote.accepted_outside_rule_validity")
    if rule.get("version_basis") != "availability_date": unknown("rule.version_basis_unknown")
    if invoice.get("status") != "complete_fixture": unknown("invoice.incomplete_or_disputed")
    require_text(invoice,"invoice_id","invoice")
    require_text(invoice,"source_ref","invoice")
    e_by_type = {}
    seen_event_ids = set()
    for ev in events:
        if not isinstance(ev,dict): unknown("event.invalid"); continue
        kind = ev.get("kind")
        if kind not in ("availability","return"): unknown("event.kind_unsupported"); continue
        eid = require_text(ev,"event_id","event")
        if eid is not None and eid in seen_event_ids: mismatch("event.duplicate_id")
        if eid is not None: seen_event_ids.add(eid)
        if kind in e_by_type:
            unknown("event.ambiguous_" + kind)
        else: e_by_type[kind] = ev
        compare(require_text(ev,"container_id","event"),cid,"event.container_mismatch")
        compare(require_text(ev,"shipment_id","event"),sid,"event.shipment_mismatch")
        require_text(ev,"source_ref","event")
        if ev.get("status") != "complete_fixture": unknown("event.incomplete_or_disputed")
    a, ret = (e_by_type.get(k) for k in ("availability","return"))
    missing = [k for k in ("availability","return") if k not in e_by_type]
    for k in missing: unknown("event." + k + "_missing")
    start = parsed(day,a.get("date"),"event.availability_date_invalid") if a else None
    end = parsed(day,ret.get("date"),"event.return_date_invalid") if ret else None
    if start is not None and vf is not None and vu is not None and not vf <= start <= vu:
        mismatch("rule.not_effective_at_availability")
    if start is not None and accepted is not None and accepted > start: unknown("quote.acceptance_after_availability")
    bound = None
    computed = None
    charge_dates = None
    # Do not derive a payable amount when critical provenance or rule inputs are incomplete/disputed.
    if not review_findings and not mismatch_findings and start is not None and end is not None:
        duration = (end-start).days
        if duration < 0: mismatch("event.return_before_availability")
        elif duration > MAX_DAYS: unknown("event.interval_out_of_scope")
        else:
            bound = max(0,duration-free)
            charge_dates = [(start+timedelta(days=n)).isoformat() for n in range(free+1,duration+1)]
            with localcontext() as ctx:
                ctx.prec = 36
                computed = rate*Decimal(bound)
    lines=invoice.get("lines")
    if not isinstance(lines,list): unknown("invoice.lines_missing"); lines=[]
    if len(lines)!=1: unknown("invoice.one_line_required_in_this_fixture")
    seen_ids=set()
    seen_claims=set()
    supplied_amounts=[]
    for line in lines:
        if not isinstance(line,dict): unknown("line.invalid"); continue
        if line.get("charge") != "storage_waiting": unknown("line.charge_out_of_scope")
        lid=require_text(line,"line_id","line")
        if lid is not None and lid in seen_ids: mismatch("line.duplicate_id")
        if lid is not None: seen_ids.add(lid)
        require_text(line,"source_ref","line")
        lq=require_text(line,"quote_id","line")
        lv=require_text(line,"rate_version","line")
        lc=require_text(line,"container_id","line")
        ls=require_text(line,"shipment_id","line")
        la=require_text(line,"start_event_id","line")
        le=require_text(line,"end_event_id","line")
        lcur=require_text(line,"currency","line")
        compare(lq,qid,"line.quote_mismatch")
        compare(lv,rid,"line.rate_version_mismatch")
        compare(lc,cid,"line.container_mismatch")
        compare(ls,sid,"line.shipment_mismatch")
        compare(la,a.get("event_id") if a else None,"line.start_event_mismatch")
        compare(le,ret.get("event_id") if ret else None,"line.end_event_mismatch")
        if lcur and rcur and lcur != rcur: unknown("line.currency_mismatch_no_conversion")
        qty=parsed(lambda v: integer(v,0,MAX_DAYS),line.get("days"),"line.days_invalid")
        lr=parsed(money,line.get("daily_rate"),"line.rate_invalid")
        amount=parsed(money,line.get("amount"),"line.amount_invalid")
        if amount is not None: supplied_amounts.append({"currency":lcur,"amount":format_decimal(amount)})
        days=line.get("charged_dates")
        normalized_dates=None
        if isinstance(days,list) and len(days)<=MAX_DAYS:
            try: normalized_dates=tuple(sorted(day(x).isoformat() for x in days))
            except (ValueError,TypeError): unknown("line.charged_dates_invalid")
        else: unknown("line.charged_dates_missing_or_unsupported")
        if normalized_dates is not None and len(set(normalized_dates))!=len(normalized_dates):
            mismatch("line.duplicate_charged_date")
        if qty is not None and normalized_dates is not None and qty!=len(normalized_dates):
            mismatch("line.days_vs_dates_mismatch")
        signature=(str(line.get("charge")),lq,lv,lc,ls,la,le,normalized_dates)
        if all(v is not None for v in signature):
            if signature in seen_claims: mismatch("line.duplicate_event_charge")
            seen_claims.add(signature)
        if qty is not None and lr is not None and amount is not None:
            with localcontext() as ctx:
                ctx.prec=36
                if Decimal(qty)*lr != amount: mismatch("line.arithmetic_mismatch")
        # Compare expected quantities/amounts only within established fixture scope.
        if computed is not None and lcur == rcur and lv == rid and lc == cid and ls==sid and lq==qid and a is not None and ret is not None and la==a.get("event_id") and le==ret.get("event_id"):
            compare(lr,rate,"line.rate_mismatch")
            compare(qty,bound,"line.billable_days_mismatch")
            if normalized_dates is not None and list(normalized_dates)!=charge_dates:
                mismatch("line.charged_dates_mismatch")
            compare(amount,computed,"line.amount_mismatch")
    status="hold_for_review" if review_findings or mismatch_findings else "matched_for_human_review"
    return {"status": status, "findings": sorted(set(review_findings)),
            "confirmed_mismatches": sorted(set(mismatch_findings)),
            "expected": None if computed is None else {"billable_days":bound,"charged_dates":charge_dates,"amount":format_decimal(computed),"currency":rcur,"basis":"synthetic reviewer-supplied day-count rule; not amount due"},
            "invoice_line_amounts":supplied_amounts,
            "human_review_required":True,"authorization_granted":False}

def fixture():
    return {
        "format":"synthetic-quote-invoice-event-review/v1",
        "quote":{"quote_id":"SYN-Q1","container_id":"SYN-CT1","shipment_id":"SYN-S1","accepted_on":"2030-01-01",
                 "acceptance_status":"accepted_fixture","source_ref":"fictional accepted quote line 1",
                 "rate_version":"SYN-R1","daily_rate":"100.00","currency":"USD"},
        "rule":{"rate_version":"SYN-R1","source_ref":"fictional tariff v1 line 1",
                "mode":MODE,"free_days":5,"daily_rate":"100.00","currency":"USD",
                "valid_from":"2030-01-01","valid_until":"2030-01-31","version_basis":"availability_date"},
        "events":[{"kind":"availability","event_id":"SYN-E1","shipment_id":"SYN-S1","container_id":"SYN-CT1",
                   "date":"2030-01-02","status":"complete_fixture","source_ref":"fictional availability log"},
                  {"kind":"return","event_id":"SYN-E2","shipment_id":"SYN-S1","container_id":"SYN-CT1",
                   "date":"2030-01-09","status":"complete_fixture","source_ref":"fictional return log"}],
        "invoice":{"invoice_id":"SYN-I1","status":"complete_fixture","source_ref":"fictional invoice",
                   "lines":[{"line_id":"SYN-L1","source_ref":"fictional invoice line 1","charge":"storage_waiting",
                             "quote_id":"SYN-Q1","rate_version":"SYN-R1","shipment_id":"SYN-S1","container_id":"SYN-CT1",
                             "start_event_id":"SYN-E1","end_event_id":"SYN-E2",
                             "charged_dates":["2030-01-08","2030-01-09"],"days":2,"daily_rate":"100.00",
                             "amount":"200.00","currency":"USD"}]}
    }

def cases():
    b=fixture()
    yield "control_2_times_100", b, "matched_for_human_review",[],[]
    def mutate(name, fn, issues, mismatches, status="hold_for_review"):
        x=deepcopy(b); l=x["invoice"]["lines"][0]; fn(x,l)
        return name,x,status,issues,mismatches
    yield mutate("four_day_overcharge",lambda x,l:l.update(days=4,amount="400.00",charged_dates=["2030-01-06","2030-01-07","2030-01-08","2030-01-09"]),[],["line.amount_mismatch","line.billable_days_mismatch","line.charged_dates_mismatch"])
    yield mutate("correct_amount_wrong_container",lambda x,l:l.update(container_id="SYN-CT2"),[],["line.container_mismatch"])
    yield mutate("correct_amount_wrong_event",lambda x,l:l.update(end_event_id="SYN-OTHER"),[],["line.end_event_mismatch"])
    def duplicate(x,l):
        other=deepcopy(l);other["line_id"]="SYN-L2";x["invoice"]["lines"].append(other)
    yield mutate("duplicate_event_charge_distinct_line_id",duplicate,["invoice.one_line_required_in_this_fixture"],["line.duplicate_event_charge"])
    yield mutate("missing_rate_version",lambda x,l:l.pop("rate_version"),["line.rate_version_missing"],[])
    yield mutate("wrong_rate_version",lambda x,l:l.update(rate_version="SYN-R2"),[],["line.rate_version_mismatch"])
    yield mutate("disputed_return",lambda x,l:x["events"][1].update(status="disputed"),["event.incomplete_or_disputed"],[])
    yield mutate("missing_return",lambda x,l:x["events"].pop(),["event.return_missing"],[])
    yield mutate("currency_mismatch",lambda x,l:l.update(currency="EUR"),["line.currency_mismatch_no_conversion"],[])
    yield mutate("line_arithmetic_mismatch",lambda x,l:l.update(amount="199.99"),[],["line.amount_mismatch","line.arithmetic_mismatch"])
    yield mutate("correct_amount_wrong_dates",lambda x,l:l.update(charged_dates=["2030-01-06","2030-01-07"]),[],["line.charged_dates_mismatch"])
    yield mutate("expired_tariff_at_event",lambda x,l:x["rule"].update(valid_until="2030-01-01"),[],["rule.not_effective_at_availability"])
    yield mutate("wrong_event_container",lambda x,l:x["events"][1].update(container_id="SYN-CT2"),[],["event.container_mismatch"])
    yield mutate("return_before_availability",lambda x,l:x["events"][1].update(date="2030-01-01"),[],["event.return_before_availability"])
    yield mutate("unsupported_day_count",lambda x,l:x["rule"].update(mode="unknown"),["rule.unsupported_day_count"],[])
    yield mutate("duplicate_line_id",lambda x,l:x["invoice"]["lines"].append(deepcopy(l)),["invoice.one_line_required_in_this_fixture"],["line.duplicate_event_charge","line.duplicate_id"])
    yield mutate("malformed_decimal",lambda x,l:l.update(amount="200,00"),["line.amount_invalid"],[])
    def decimal(x,l):
        x["rule"]["daily_rate"]="100.125";x["quote"]["daily_rate"]="100.125";l.update(daily_rate="100.125",amount="200.250")
    yield mutate("decimal_exact_control",decimal,[],[],status="matched_for_human_review")
    def zero(x,l):
        x["events"][1]["date"]="2030-01-07";l.update(days=0,amount="0.00",charged_dates=[])
    yield mutate("zero_days_control",zero,[],[],status="matched_for_human_review")

def main():
    """Reproduce only the built-in synthetic cases; no files are written."""
    results = []
    for name, case, status, unknown, mis in cases():
        result = review(case)
        if (result["status"] != status or result["findings"] != sorted(unknown)
                or result["confirmed_mismatches"] != sorted(mis)
                or result["human_review_required"] is not True
                or result["authorization_granted"] is not False):
            print(f"unexpected fixture result: {name}", file=sys.stderr)
            return 1
        results.append({"case_id": name, "input": case, "expected_status": status, "output": result})
    data = {"format":"synthetic-local-review-results/v1", "cases":results,
            "passed":len(results),
            "matched_for_human_review":sum(x["output"]["status"]=="matched_for_human_review" for x in results),
            "held_for_review":sum(x["output"]["status"]=="hold_for_review" for x in results),
            "live_transactions":0,"scope":"synthetic; no performance/generalization claim"}
    print(json.dumps(data,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
