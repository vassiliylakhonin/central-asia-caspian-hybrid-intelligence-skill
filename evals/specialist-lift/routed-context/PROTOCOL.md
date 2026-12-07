# Routed regional context protocol

The earlier [structured screen](../structured-transfer/README.md) found a tie in
total choices between GTTA and GTTA plus the shared excerpt package. This
follow-up tests a compact, topic-routed variant on 10 new fictional regional
scenarios and two controls. Each has a fixed mechanism key and artifact key.
The two decisions are separate requests with independently shuffled positions
that remain the same across all arms and both models. The frozen keys stay out
of each prompt.

- A receives the scenario and three choices for the question at hand.
- B adds a fixed compact excerpt from GTTA.
- C adds one short regional card to B. The caller-supplied case topic selects
  the card. Both controls receive the scope card, so they also encounter extra
  context. Routing accuracy on unlabelled requests is outside this comparison.

The card file pins verbatim excerpts from the prior GTTA snapshot and the
regional repo at `5d488ce`. C changes content and length together. Selecting
the correct mechanism or evidence option earns one point. An incomplete or
invalid reply earns zero. There are no retries, tools, or model judges.

Use the Qwen2.5-1.5B-Instruct and Gemma 3 4B IT Q4_K_M checkpoints from the
[first local pilot](../runs/2026-12-06-local/PROTOCOL.md). Both use llama.cpp
`ac4cdde`, one slot, a 4,096-token context without context shifting, a 48-token
response limit, temperature 0 and seed 20261206. Position shuffling uses a
separate seed keyed by case and field.

C should improve the regional combined total over B on **both** models, avoid a
fall in regional evidence points on either model, and avoid a drop in combined
points on **each** control. Report all per-model and per-case comparisons even
if this gate fails. The experiment screens a candidate context pattern. It
does not measure prose quality, operational accuracy, or production use.
