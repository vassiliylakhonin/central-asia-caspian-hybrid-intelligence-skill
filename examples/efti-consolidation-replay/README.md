# eCMR groupage: find the wrong package link before an eFTI handoff

**Synthetic, offline interoperability QA.** A forwarder combines two
consignments into one road–sea movement. A normalized extract from the
consolidated eCMR and a separately supplied candidate export both report
two packages and 100 kg. The candidate export incorrectly associates
`DEMO-P02` with consignment A instead of B.

| Snapshot | Packages / gross mass | Parent of DEMO-P02 |
| --- | --- | --- |
| Source consignments | 2 / 100 kg | DEMO-B |
| Consolidated eCMR extract | 2 / 100 kg | DEMO-B |
| Candidate pre-eFTI export | 2 / 100 kg | DEMO-A |

**Result:** `review`, `source_consignment.changed`,
`consolidated_ecmr->efti_candidate`. Check the candidate export's join
or source-reference mapping, then re-export and compare. A clean control
reorders rows without changing links and returns `match_in_scope`.

## Replay

Python 3.9+, standard library only. From this directory:

```sh
python3 -m unittest -v test_reconcile.py
python3 reconcile.py fixtures/clean.json
python3 reconcile.py fixtures/wrong-link.json
```

Exit 0 means match within the demo scope; exit 1 means review. The report
shows the transition, old/new values and reconciliation totals. Input rows
require stable package IDs agreed across all stages, source references and
integer gross kilograms. In a pilot, obtain each export independently;
generating all three views from the same mapping cannot verify the handoff.

## Connection to official work and limits

- The [eFTI4ALL Estonia–Sweden road–sea pilot](https://efti4all.eu/pilots/05-ecmr-roaming-and-consolidated-consignment-notes-for-multimodal-road-sea-transport/)
  tested consolidated eCMRs, ferry booking and manifests. This is a separate
  synthetic scenario, not pilot data, involvement or a claim that the pilot had this defect.
- [Delegated Regulation (EU) 2024/2024](https://eur-lex.europa.eu/eli/reg_del/2024/2024/oj/eng)
  establishes the common eFTI data set and regulatory subsets. The JSON keys
  here are local QA aliases, **not** official eFTI data element IDs, an official
  schema, or a claim that package-to-source links are legally required in every subset.
- No D25A XML, eFTI payload validation, authority access, certification,
  production connectivity or physical inspection is performed. A real trial
  needs an agreed regulatory subset and schema version, source-to-export field
  paths, stable identifiers confirmed by the operator, and separate anonymized
  input, consolidation and export snapshots. If the chosen subset does not
  carry the link, record that limitation and check it in operator-side evidence
  rather than inventing a mandatory eFTI field.
- See the [D25A XML handoff replay](../ecmr-d25a-handoff/) for the separate
  two-file schema and data-preservation demonstration.

## EU02 combined transport: narrow crosswalk for the road–ferry example

This is a comparison profile inspired by the Estonia–Sweden pilot, not a claim
that its participants used this export or that EU02 applies to every ferry leg.
The pinned reference is the 2024/2024 as-adopted baseline
([official act](https://eur-lex.europa.eu/eli/reg_del/2024/2024/oj/eng),
[annex, tables 1–2](https://data.consilium.europa.eu/doc/document/ST-12641-2024-ADD-1-REV-1/en/pdf)).
Confirm route eligibility, current subset version, platform field paths and
business rules with the operator before using it on a real exchange.

| Source evidence | EU02 target or operator evidence | Acceptance check |
| --- | --- | --- |
| Gross mass plus unit for the same master consignment. In the adjacent D25A fixture the row values are in `IncludedSupplyChainConsignmentItem/GrossWeightMeasure[@unitCode]`. Only sum non-overlapping lines in the agreed scope, including packaging and excluding equipment. | EU02 consignment `ASBIE1027`: `eFTI41` gross mass (conditional in Table 2) and nested unit `eFTI42`. The demo verifies those IDs as normalized aliases, not XML names. | Compare like-for-like mass after unit normalization: 100 KGM = 0.100 TNE = 100000 GRM. A missing or unsupported unit does not pass this demo profile. |
| Goods-row ID and package count. The adjacent D25A fixture has row `GlobalID` and `TransportLogisticsPackage/ItemQuantity`; a row ID is not an individual package ID. | No package-level mapping asserted for the chosen mass projection. Get package IDs and counts from the operator's receiving/export crosswalk. | Check duplicate/missing packages and confirm identity across snapshots; do not substitute pallet, equipment or row IDs. |
| Package ID → original consignment/waybill, held in the source consolidation crosswalk. The D25A consignment ID is one input reference, not a per-package link in the sample XML. | Not observable in this projection. Use a separate operator export with the same locally agreed movement reference. The local reference is not an eFTI ID. | If the crosswalk is absent or for a different movement, lineage is `not_verified`. If the operator feed assigns DEMO-P02 to A instead of B, report `review` even at the same gross mass. Neither finding is by itself a regulatory determination. |

`eu02.py` consumes only a normalized mass projection and separately supplied
operator evidence. It neither extracts regulated payloads nor proves the local
movement reference or operator evidence is authentic. Run `python3 -m unittest
-v test_eu02.py` from this directory, or the full example suite with
`python3 -m unittest discover -v`.
