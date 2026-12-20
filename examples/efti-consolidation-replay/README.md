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
