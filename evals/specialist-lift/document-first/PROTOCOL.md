# Candidate-first release versus decision before generation

Compare two workflows using the same trusted packet fields. Candidate-first
submits an answer to the compact check. Document-first asks the checker to
resolve the packet directly. The [implementation](../../../scripts/check_compact_packet.py)
uses the same fact rules for both workflows. `REVIEW` counts as withheld, so
it is distinct from a released unsupported confirmation.

1. The [10 new fictional packets](cases.json) have fixed statuses, reasons
   and source IDs. The old path receives a deliberately supplied candidate
   status and genuine quotes. These are scripted probes, not model outputs.
   Include unnecessary requests, unsupported positive flags, a conflict, a
   genuine missing field and an accepted positive control.
2. Replay all 18 [archived Qwen and Gemma replies](../typed-document-checks/README.md)
   on their nine original packets. Use the saved status and quotation key to
   check the document result. The old and new workflows read the same trusted
   annotations. No model inference or file retrieval takes place in this run.

Report released unsupported confirmations and requests for a record on packets
whose key is `SUPPORTED`. On the new cases also compare the precise reason,
source IDs, and any expected differing fields. The script evaluates a decision
derived from trusted annotations. It does not extract those annotations or
measure prose quality.
