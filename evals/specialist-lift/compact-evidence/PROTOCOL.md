# Compact answers from small source packets

Test nine new fictional evidence packets with one declared regional topic
each. Three have enough supplied evidence, three need a missing record, and
three contain conflicting statements about the same scope. Responses contain a
free-text mechanism and evidence request. No mechanism or artifact choices
are supplied. The response schema also requires a packet status, the caller's
evidence-mode label, and one or two quotes tied to packet record IDs.

Both arms use the same user message, closed packet, and answer contract. The
packet-only arm gets that contract. The compact arm adds a snapshot of the
[compact handoff instructions](../../../docs/compact-regional-mode.md) and one
topic reference from the [prior frozen cards](../routed-context/cards.json).
System instructions and the user's scenario are sent in separate roles.

The deterministic key checks a complete output, correct status, exact evidence
mode, distinct IDs with verbatim quotes, required literal anchors in the cited
records, and case-specific diagnostic terms in the evidence request. The last
check requires at least one term from each predefined group. It can miss valid
paraphrases or accept a misleading sentence containing the right words.
The mechanism text is archived for inspection. The checks do not establish its
semantic quality or the factual adequacy of an actual operational decision.

Use the [recorded Qwen2.5-1.5B and Gemma 3 4B IT checkpoints](../runs/2026-12-06-local/PROTOCOL.md),
llama.cpp `ac4cdde`, one slot, an 8,192-token context without shifting, no tools,
temperature 0 and seed 20261206. Each generation gets 300 output tokens.
Archive the first reply in each arm and case. Incomplete or invalid output
fails the checks. Report each model and condition separately, with all misses.
Interpret results about the compact instructions and selected references as a
combined treatment. The experiment does not exercise automatic topic routing.
