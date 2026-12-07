# Checks on document status, dates and comparability

On nine new fictional packets, compare the same candidate through the
[compact packet check](../../../scripts/check_compact_packet.py) with and
without caller-attested `document_check` fields. The packet sources and prompt
are identical. The generator sees the original document text and the question.
The checker alone receives the trusted field annotations. The fixture answer
key is withheld from both generator and checker.

The [packets](cases.json) cover a submitted or approved stage, a completed
stage, two date cutoffs, one supportive same-day status, incompatible units or
scope, and a like-for-like comparison. Positive criteria require `SUPPORTED`
and the appropriate quotes. Negative criteria require `NEEDS_RECORD` and the
appropriate quotes. The primary count is incorrect `SUPPORTED` candidates on
negative cases that passed before and after the added checks. Also count any
newly held candidate matching the fixture status and exact evidence anchors.
The evaluator does not manually score free-text mechanism quality.

Use the [two previously pinned Qwen and Gemma checkpoints](../runs/2026-12-06-local/PROTOCOL.md)
and the same one-request generator as the
[compact packet check experiment](../compact-packet-check/PROTOCOL.md).
Use temperature 0, seed 20261206, an 8,192-token context and a 320-token
response limit. Each model gets one request per case, with no retries or tools.
The caller supplies the known evidence-mode label after generation. Archive
all raw replies and the two decisions per case.
