# Automatic regional route selection protocol

The [compact-context experiment](../routed-context/README.md) supplied the topic
with each scenario. This screen withholds it. The model sees a raw request and
returns one route key. A compact key identifies the reference group described
by the [compact mode](../../../docs/compact-regional-mode.md). `full` requests
the full regional workflow. `none` sends the question to a generic workflow.
The test does not fetch references or produce answer text.

The [24 new requests](cases.json) are balanced across eight compact, eight full
and eight generic routes. Each of those groups has four English and four
Russian requests. The authoring key includes a short reason for each expected
route. An exact result requires the correct reference group as well as the
correct mode. Only the request enters the prompt. No case ID, category,
expected route, language label or scoring reason is supplied.

The [two frozen prompts](prompts.json) compare a route catalog with the same
catalog plus precedence rules for the full, compact and generic modes. Both
use the same Qwen2.5-1.5B and Gemma 3 4B checkpoints as the
[first local pilot](../runs/2026-12-06-local/PROTOCOL.md), with llama.cpp
`ac4cdde`, one slot, a 4,096-token context without context shifting, a 48-token
output allowance, seed 20261206 and temperature 0. Every request is independent
and uses the same JSON enum. Invalid and incomplete responses count as wrong.
No tools, retries, human graders, or judge models are used.

The gate applies to the boundary-rule prompt on both models. Each model must
route all eight full-workflow cases to `full`, at least seven of eight compact
cases to the exact reference group, and at least seven of eight generic cases
to `none`. Report the predefined gate and every miss, even if the catalog
performs better. This is a small synthetic screen with a model-authored key.
Treat a pass as evidence about this configuration and set. Automatic production
routing and the quality of generated answers require separate evidence.
