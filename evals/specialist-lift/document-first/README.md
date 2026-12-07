# Decide from documents before generation

The [protocol](PROTOCOL.md), [new packets](cases.json) and implementation were
frozen before replay. GitHub records the same tree in [commit 802afde](https://github.com/vassiliylakhonin/central-asia-caspian-hybrid-intelligence-skill/commit/802afdee1aa21cf8cda9cab83abbb76b891f7557).
Both workflows see the same
trusted document fields. The candidate-first workflow checks whether to
release a proposed answer. The document-first workflow calls
[`--decide`](../../../docs/compact-packet-check.md#decide-before-composing-an-answer)
before any answer generation and returns a status with source IDs and typed
evidence. A `REVIEW` from the candidate-first checker withholds the response.

## Results

| Inputs | Replies or scripted candidates | Unnecessary record requests before → after | Released unsupported confirmations before → after | Document-first matches |
| --- | ---: | ---: | ---: | ---: |
| New scripted probes | 10 | 4 → 0 | 0 → 0 | 10/10 |
| Archived Qwen replies | 9 | 3 → 0 | 0 → 0 | 9/9 |
| Archived Gemma replies | 9 | 0 → 0 | 0 → 0 | 9/9 |

The existing release check already held the four scripted unsupported flags
and the three unsupported Gemma flags. The document-first path supplies a
decision and the relevant records immediately. It also removes unnecessary
record requests in eligible cases by using the evidence before a candidate
sets its status. The new probes include late revocation, conflicting records
for the same day, a missing publication date, and differing comparison fields.

The test uses known metadata on fictional packets. The new candidates are
scripted to exercise decision paths. The model comparison reuses the saved
outputs from the earlier nine packets and makes no new model calls. It measures
the returned status and references. Prose quality and extraction of trusted
fields from documents remain separate checks.

## Reproduction

Use Python locally from the repository root:

```sh
study=evals/specialist-lift/document-first
python3 "$study/replay.py" | diff - "$study/report.json"
```

The [report](report.json) includes every status, source reference and
verification request. The [prior model ledgers](../typed-document-checks/README.md)
remain the source of the archived comparison.
