# Handoff evidence checklist: a matching export is not delivery

**Evidence modes:** illustrative source packet (existing fictional D25A and
groupage records); live-source-backed context (official sources checked
30 December 2026). This is a portfolio QA exercise, not an eFTI pilot,
certification, transport acceptance decision, or proof of real shipments.

**Question:** Which claim can a reviewer substantiate before accepting an
electronic handoff? Record the exact stage, comparison result and remaining
evidence gaps. Do not infer acceptance by any actor from a successful earlier
stage.

## Record the scope before comparing

For a consented trial, obtain the source document from its owner and the
receiving/export snapshot from the receiving system independently. Preserve
their original identifiers, exact bytes and hashes, extraction time,
schema/profile versions and the operator-confirmed field mapping. A receiver
file regenerated from the sender or a shared mapper is not independent
receiving evidence. Record the claimed route/leg, sender, recipient,
carrier and the actor whose acceptance is being assessed. Confirm the
stable goods-line identifier and mass/quantity units with the operator;
a matching display sequence alone is not proof of identity.

For this offline exercise, the scope is the fictional KZ–UZ document
exchange in the committed fixtures. The sender and receiver XML files are
constructed, not independently observed. No next-hop receipt, competent
authority access evidence, physical movement or delivery record is supplied.
For example, the unchanged pair has document `DEMO-001`, consignment
`DEMO-CONS-001`, both parties and the carrier intact, and two lines
(1001 KGM / 11 packages and 501 KGM / 21 packages).
These line numbers are stable **only in the agreed synthetic profile**.

| Check / stage | Evidence to retain | What a successful check means |
| --- | --- | --- |
| XML shape | Exact XSD archive hash and result for each file | Both files conformed to that XSD, not that every business field survived. Historical results here; rerun requires the pinned third-party archive. |
| Document and consignment identity | Compare document IDs or documented crosswalk and consignment IDs | The D25A comparator checks consignment ID; check document ID/crosswalk separately. A different consignment reference requires review. |
| Parties and location | Consignor, consignee, carrier IDs, pickup and delivery country | Compared values agree; does not authenticate parties or establish their authority. |
| Goods lines | Confirmed stable keys; compare exact set, line gross mass and unit, package count | No discrepancy within this profile. Do not use shipment totals in place of line values. KGM is the accepted D25A replay unit. An unsupported unit cannot be waved through. |
| Onward transfer | Independently captured export or receiver import, bound to the same movement/record | A separate stage needs its own data comparison; the earlier XML pair does not establish it. |
| Requested authority access or acceptance | Authorized, phase-specific response or inspection evidence from the relevant system/actor, bound to the same transaction, scope and requested action | Evidence that the particular requested step occurred, not customs clearance, legal compliance, identity authentication or physical cargo delivery. Absence means not verified. |

### Worked review (existing fixture results)

| D25A fixture | Archived XSD result (both files) | Offline field comparison | Reviewer conclusion |
| --- | --- | --- | --- |
| `unchanged` | Valid | No findings | Segment data match in tested fields; **end-to-end not verified** (no authority or onward receipt). |
| `missing_carrier` | Valid | `carrier.missing` | Review the missing carrier in the receiving file. Do not accept this segment as field-preserved. |
| `line_lost` | Valid | `goods.set` | Review the missing goods line rather than approving on schema validity. |
| `equal_mass_unchanged_no_key` | Valid | `goods.line_identity_unconfirmed` | Request an agreed stable key even if weights and package counts visually match. |

Separate fields include the reference, trade-party roles, gross line mass,
and package counts; the replay also rejects a TNE value against the pinned
XSD. See [archived results](results.json) and
[the replay scope](README.md). These rows reuse existing cases, not a new
benchmark or evidence of a live system.

For an onward-export example, run the separate
[synthetic groupage CLI](../efti-consolidation-replay/README.md).
An unchanged candidate gives `match_in_scope`; a candidate with an incorrect
consignment association reports `source_consignment.changed` at
`consolidated_ecmr->efti_candidate` even with identical totals. Neither
report validates an eFTI payload or records an authority receipt. The groupage
fixtures have different identities from the D25A fixtures: **do not stitch
these examples into one alleged end-to-end shipment.** The
[CIM/SMGS rail comparison](../cim-smgs-handoff/README.md) is likewise a
separate normalized demonstration; its mass-unit rules are not D25A rules.

## Additional document-identity regression

The optional exact-ID profile checks both XML header IDs against an expected
ID supplied by the reviewer before comparison. In an unchanged control, the
expected `DEMO-001` is present on both sides. In three derived receiver
variants the header ID is changed, missing or duplicated, while consignment,
parties and cargo fields are unchanged. The existing comparison returns no
findings; the identity check requests review. If the reviewer has no agreed
ID, it also requests review even on matching XML bytes. This profile requires
a shared exact ID and does not infer that differing local IDs are invalid;
an operator-confirmed crosswalk needs a separately agreed profile.

From this example directory:

```sh
python3 -m unittest -v test_offline_fixtures.OfflineFixtureTests.test_document_id_needs_independent_agreed_profile
python3 -c 'from replay_d25a import compare_document_ids; print(compare_document_ids("fixtures/unchanged/sender.xml", "fixtures/unchanged/receiver.xml", agreed_document_id="DEMO-001"))'
```

No new XSD validation was performed for the derived variants, and the
archived 20-pair results are unchanged. The identity check is only one
step before onward transfer; it does not establish authority access or
physical delivery. The European Commission's
[eFTI timeline](https://transport.ec.europa.eu/transport-themes/logistics-and-multimodal-transport/efti-regulation_en)
states full application on 9 July 2027. This profile is a local QA example,
not a required regulatory identifier mapping or eFTI certification.

## Reproduce

From the repository root (Python 3.10+, installed lxml 5–6):

```sh
python3 -m unittest discover -s examples/ecmr-d25a-handoff -p test_offline_fixtures.py -v
python3 examples/efti-consolidation-replay/reconcile.py examples/efti-consolidation-replay/fixtures/clean.json
python3 examples/efti-consolidation-replay/reconcile.py examples/efti-consolidation-replay/fixtures/wrong-link.json
```

The last command intentionally returns exit 1 (review). The first command
rechecks committed fixture bytes, pinned historical XSD results, and actual
offline comparison findings, including the focused checklist regression.
It does not execute XSD validation without the pinned archive.

## Why the distinction matters

- [European Commission eFTI timeline](https://transport.ec.europa.eu/transport-themes/logistics-and-multimodal-transport/efti-regulation_en)
  [primary]: from 9 July 2027 EU Member State authorities must accept
  electronic regulatory information made available through certified eFTI
  platforms. This is EU-specific; it is not a blanket Kazakhstan obligation.
- [eFTI4ALL cross-border tributary-system pilot](https://efti4all.eu/pilots/09-cross-border-efti-and-tributary-systems-pilot/)
  [primary]: the summer 2026 update distinguishes confirmed CargoSign–Vedia
  API connectivity from incomplete authority-side end-to-end trials due to
  an XSD revision and unavailable Lithuania–Finland Gate connectivity.
- [eFTI-CONNECT, CORDIS grant 101318856](https://cordis.europa.eu/project/id/101318856)
  [primary]: the EU project started on 1 October 2026 with a planned end
  in September 2029 and aims to support interoperable digital freight exchanges.
  A project objective does not establish deployment, demand for this tool,
  or success of the proposed exchange.

[analyst-judgment] A reviewer should request stage-specific evidence before
making a broader claim. The checks here show field consistency over supplied
records and can identify disagreement; they neither authenticate evidence nor
establish eFTI compliance, customs clearance, transport-law advice or
successful physical transport. No external systems are contacted.
