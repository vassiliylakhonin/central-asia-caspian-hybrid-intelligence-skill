# Quote, event and invoice review (synthetic, offline)

**Illustrative source packet.** `evidenceClass: INTERNAL_TECHNICAL_ONLY`, `marketEvidence: NONE`.

One buyer might ask why a fictional storage/waiting charge exceeded the accepted quote. This separate example checks the declared rate and dates against caller-supplied event observations. It does not change the existing tool, make a legal or compliance decision, or establish an amount actually due.

## Worked fixture

One fictional quote and one invoice line refer to the same shipment and container. A caller-specified synthetic calendar rule treats availability as day zero, counts days 1–5 as free, and counts days 6–7 through the return date. Accepted synthetic tariff v1 is USD 100.00 per day. The exact arithmetic gives 2 × USD 100.00 = USD 200.00. A fictional invoice for four days and USD 400.00 is held for review for wrong charged dates, quantity and amount. USD 200.00 with a different container or event, or an exact amount on a duplicate line, is also held. Missing or contested observations are not proof of wrongdoing.

The example has 20 independently specified synthetic cases (3 nominal controls still requiring human review, 17 held): wrong charge date/quantity/rate/amount; identity and version mismatch; duplicate ID or semantic event charge; incomplete/disputed observations; unsupported day-count rule; malformed decimal or different currency (no currency conversion); plus zero days and three-decimal arithmetic (2 × 100.125 = 200.250).

## Reproduce

Python 3.10+, standard library only, no install, network requests, model, wallet or credentials:

```sh
python3 examples/quote-invoice-event-review/review.py
python3 -m unittest discover -s tests -p 'test_quote_invoice_event_review.py' -v
```

The script prints the complete fixture inputs and observed results as JSON, exits nonzero if an expected fixture result differs, and does not write any files. The tests independently check expected finding labels, exact amounts, no mutation of inputs, no authorization, malformed inputs and deterministic replay.

## Boundaries

This is not a tariff parser, a general freight-audit implementation or a finding of fraud/overbilling. It requires an explicitly accepted fictional quote, rate version, effective interval and version-selection basis, a single full invoice with a single storage/waiting line, an identified shipment/container, availability and return events, specific charged dates, rate and amount, currency and a reviewer-supplied date counting rule. Evidence references and completion status are assertions, not authenticated data. The example neither fetches nor validates them. Actual rate applicability, start/end triggers, local day boundaries, timezone, exceptions, disputes and legal rules are for the human reviewer. Other currencies, partial/multi-line invoicing and missing data require review; no exchange rate is inferred. A match is not payment approval, legal clearance or settlement. No live data and no demand validation.

The existing [corridor quote review](../corridor-quote-check-01/README.md) compares caller-supplied quote totals and charge-coverage declarations; its documented limits exclude individual charge allocation and authentication. In the previously checked synthetic fixture an unpriced storage item prevents ranking; the revised offer totals USD 2170 and USD 2050 with coverage declared. This independent example expands only the demonstration to individual charge dates and event identity, not the hosted or package API.

Motivation: Zhu, Keyvanshokooh and Heim, *Hidden Costs, Biased Decisions: Predicting and Optimizing E-Retailer Shipping Charges Under Information Asymmetry* (May 2026, working paper), [DOI](https://doi.org/10.2139/ssrn.6849918). This original synthetic example does not copy the paper's data or reproduce its results. For applicable US marine demurrage/detention invoices only, [46 CFR part 541](https://www.govinfo.gov/content/pkg/CFR-2025-title46-vol9/xhtml/CFR-2025-title46-vol9-part541.html) enumerates invoice timing and rate fields; this example does not implement that regulation or establish its applicability.
