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

`PASS` confirms these mechanical checks. A verbatim quote can still be
irrelevant or misinterpreted. The check catches literal reuse of provided text
or a matching supplied title and scope, while paraphrased duplication may need
review. Use [Evidence-packet handoff](evidence-packet-handoff.md) for the
cross-repository claim review.
