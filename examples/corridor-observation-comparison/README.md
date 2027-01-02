# Corridor observations: matching numbers are not matching evidence

**Evidence mode: illustrative source packet.** The test data are entirely
fictional (ports A–C, January 2030). The question is whether two supplied
observations have metadata appropriate to a predeclared cargo-tonnage claim,
not whether the claim is numerically correct or a shipment completed.

[Mustafazada and Eyvazov, Middle Corridor Monitor (November 2026)](https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=7706118&mirid=1)
report that a port-call index in their small comparison did not track the
official corridor cargo total reliably and that Kuryk was absent from their
PortWatch coverage. Their work motivates the example; none of their data or
code are copied, and this check does not replicate their study.

The existing [compact packet checker](../../docs/compact-packet-check.md)
compares measure, unit, scope and period. The example invokes that checker
unchanged, requiring a reviewer-defined target, explicit coverage and edition
for each source. Keep measured cargo tonnes, estimated cargo tonnes and AIS
port-call counts as distinct measure labels, even if values happen to agree.
Use normalized labels, not automatic conversions. Coverage describes the
observed population (including ports and included cargo); a common route
name alone is not enough. Record each separately selected edition as an exact
source-specific identifier. Different editions require review **against that
selection**, not that independently published releases use the same ID.
A shared publisher cannot independently corroborate its own bulletin.

From the repository root (Python standard library only):

```sh
python3 examples/corridor-observation-comparison/compare.py examples/corridor-observation-comparison/synthetic.json
python3 -m unittest discover -s tests -p 'test_corridor_observation_comparison.py' -v
```

The supplied clean control gives `comparable_metadata_in_scope`. An equal
number of port calls rather than tonnes produces `comparison.measure` and
`comparison.unit`; an omitted port produces `coverage.mismatch:src-api`;
a changed edition produces `edition.mismatch:src-api`. Exit 0 is a match of
declared metadata only; exit 1 requests review. Other synthetic controls
include estimated versus measured tonnes, mismatched period/unit/scope,
both observations matching the wrong target, missing metadata, and malformed
JSON. Different declared publishers are not proof that the underlying data are
independent.

For reuse, replace the evidence mode with `user-provided sources` for a real
caller packet, and independently review the target, source text, field
mapping, coverage definition and expected editions before invoking the script.
Do not infer these annotations from a model's answer or take a match as a
truth verdict. The check performs no numeric reconciliation, data extraction,
source authentication, current-source verification, forecast, legal advice,
transport acceptance or screening. It cannot establish that a stated
coverage definition is actually complete. A separate record or methodology
is required to bridge a proxy to measured tonnes.

This is an offline reasoning example, not a new MCP tool or product. No
external calls or user account are needed. For a different evidence dimension,
the [D25A handoff checklist](../ecmr-d25a-handoff/ACCEPTANCE.md) shows why
a matching cargo field comparison cannot replace the intended document
identity and later handoff receipts.
