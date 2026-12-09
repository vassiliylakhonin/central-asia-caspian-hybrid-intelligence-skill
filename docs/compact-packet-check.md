# Review a compact answer before release

Use the [local response check](../scripts/check_compact_packet.py) in a compact
handoff that relies on a supplied document packet. Build the input packet
from the caller's evidence before generation. Keep the packet separate from
the model's candidate. If ingestion or the caller already identified an
unresolved conflict, pass both IDs. The check does not infer conflicts from
the wording of documents.

The packet owner already knows its evidence mode. In an adapter, populate the
candidate's `evidence_mode` from that trusted packet value after generation.
The checker compares the label it receives with the trusted value.

The script reads a JSON object with `packet` and `candidate` from standard
input and writes a JSON decision. Use `release` to decide whether to forward
`answer`. On `REVIEW`, forward the verification requests in `issues` and the
trusted pairs in `declared_conflicts`. A held answer is omitted from `answer`.

```sh
python3 scripts/check_compact_packet.py < compact-response.json
```

The packet contains `evidence_mode`, `sources`, and optional `conflicts`. Each
source has a unique lowercase ID starting with `src-` and exact `text`.
Provide both `title` and `scope` when known so the check can distinguish a
record already supplied from a request for a different period. The example
below uses fictional data and a declared conflict.

```json
{
  "packet": {
    "evidence_mode": "illustrative source packet",
    "sources": [
      {"source_id": "src-morning", "text": "The Monday limit is 18 wagons."},
      {"source_id": "src-afternoon", "text": "The Monday limit is 22 wagons."}
    ],
    "conflicts": [["src-morning", "src-afternoon"]]
  },
  "candidate": {
    "status": "CONFLICT",
    "mechanism": "Two records give different allowances for the same shift.",
    "evidence_mode": "illustrative source packet",
    "citations": [
      {"source_id": "src-morning", "quote": "18 wagons"},
      {"source_id": "src-afternoon", "quote": "22 wagons"}
    ],
    "requested_record": {
      "record_type": "signed governing allocation notice",
      "required_fields": ["wagon allowance", "effective shift"],
      "period_or_scope": "Monday eastbound shift"
    }
  }
}
```

Use `SUPPORTED`, `NEEDS_RECORD`, or `CONFLICT`. A supported claim needs a
citation. A conflict needs two cited sources and a request for the record that
could resolve it. `NEEDS_RECORD` also needs a request. Declare each supporting
ID in `citations` with a verbatim quote before referencing that ID in prose.
Reserve `src-` IDs for supplied evidence. Describe a record still needed with
its type, fields, and scope.

## Document fields supplied by the caller

When the caller has verified structured fields against the source documents,
include an optional `document_check` in the packet. The checker uses it for
answers marked `SUPPORTED`. This status endorses the affirmative proposition
in the check, either that the required status applied or that the comparison
is valid. Include that meaning in the candidate's instructions. The checker
returns a verification request when a needed field or source is missing.
Keep the metadata with the evidence owner and the candidate separate. Packets
with no `document_check` use the citation and conflict checks described above.

- **Status by a decision date** uses `kind` set to `status_at_date`, an `entity`,
  a `required_status`, a `decision_date`, and `rows`. Each row has `source_id`,
  `entity`, `status`, `status_on` and `available_on`. The two dates say when the
  status applied and when the record was available. Use `YYYY-MM-DD`. Cite a
  latest eligible row for the same entity that records the required status.
  A later status or a record first available after the decision date falls
  outside the check. If the latest eligible rows disagree on status, ask for
  the controlling record.
- **Direct comparison** uses `kind` set to `comparison` and `rows` containing
  the two source observations. Each row has `source_id`, `measure`, `unit`,
  `scope`, and `period`. Supply normalized labels for the fields. Cite both
  source records. Matching fields establish comparability for this check.
  For a question with a specific expected scope, add a trusted `target` object
  with exactly the same four dimensions (`measure`, `unit`, `scope`, `period`),
  all nonblank strings. Both observations must match the target as well as
  each other. For example, two matching national totals do not support a
  port-level comparison. Do not derive the target from the rows or the
  model's candidate. Omit it for the legacy pair-only check. Numerical
  interpretation and any conversion use their own evidence.

### Decide before composing an answer

For one of these document questions with trusted fields, run the same script
with `--decide`, passing the `packet` object by itself:

```sh
python3 scripts/check_compact_packet.py --decide < source-packet.json
```

Use the returned `status`, `source_ids`, and `records` directly. A supported
result includes the eligible status row or the comparable pair. A missing
record result names the verification needed. A conflict includes the source
pair. A noncomparable pair identifies differing fields when both records
provide those fields. A supplied target is echoed under `check.target`; target
mismatches also appear in `different_fields`. A later record may appear as context for a missing-date
decision, with its actual date preserved. If a model explains the result,
keep the decision and source references from the script in the response.

`PASS` confirms these mechanical checks. A verbatim quote can still be
irrelevant or misinterpreted. The check catches literal reuse of provided text
or a matching supplied title and scope, while paraphrased duplication may need
review. Use [Evidence-packet handoff](evidence-packet-handoff.md) for the
cross-repository claim review.
