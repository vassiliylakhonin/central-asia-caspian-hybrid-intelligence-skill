# Compact packet check evaluation protocol

The [previous source-packet screen](../compact-evidence/README.md) found
responses that invented a record ID, named an existing document as the missing
record, or selected one side of a conflict. The [packet check](../../../scripts/check_compact_packet.py)
uses structured source references and holds the whole candidate when a check
fails. Tests cover those failure types and a valid request for a different
period of the same record.

The [eight new fictional packets](cases.json) cover supported, incomplete, and
conflicting inputs. Two conflicts are marked by the caller and shown to the
generator and checker as known source pairs. The third is unmarked. The keys
are frozen before generation and withheld from both the model and packet check.
Both models get the same compact handoff and a topic-specific reference from
the [frozen cards](../routed-context/cards.json), with the packet in the user role.

Generate one candidate per case on each of the [pinned Qwen and Gemma checkpoints](../runs/2026-12-06-local/PROTOCOL.md).
Use llama.cpp `ac4cdde`, an 8,192-token context without shifting, one slot,
temperature 0, seed 20261206, 320 output tokens, and no retries or external tools.
Measure the same candidates before and after the check. A fixture miss is a
wrong status, absent required verbatim source span, or an evidence request
missing the expected diagnostic terms. Report held and passed misses, the
number of passed candidates, and candidates that matched the fixture key but
were held by the check. A term match is a screening signal and can miss valid
paraphrases or accept a misleading request.

The run does not establish that model claims follow from their citations.
The packet check tests declared conflicts, not all possible conflicts in prose.
