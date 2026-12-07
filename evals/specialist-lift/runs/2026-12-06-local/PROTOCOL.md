# Local specialist-lift pilot protocol

This pilot uses the six existing cases, including the monitoring-cadence control.
Condition A gets the question and decision context, B also gets GTTA, and C gets
GTTA and the six frozen regional references. The same Qwen model receives the
three prepared prompts as user messages in separate requests. No tools, system
message, examples, or retrieval are added. The generator gets 2,048 output
tokens per request and a 32,768-token context with context shifting disabled.
All requests use temperature 0 and seed 20261206. The manifest freezes the
inputs, prompt hashes, and case order. Generated text, including an answer that
reaches the output cap, is kept as returned. Record usage and finish reasons.

- Regional source: [Central Asia–Caspian `9911bb25`](https://github.com/vassiliylakhonin/central-asia-caspian-hybrid-intelligence-skill/commit/9911bb25d439be1572d0536c5459cbc3c36c5f5b).
- Horizontal source: [GTTA `ca55362d`](https://github.com/vassiliylakhonin/global-think-tank-analyst/blob/ca55362d9af67bbc5cbd2c166ecde975fe8ebdfb/SKILL.md).
- Generator: [Qwen2.5-1.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`.
- Judge: [Gemma 3 4B IT Q4_K_M](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF/blob/d097622/gemma-3-4b-it-Q4_K_M.gguf), SHA-256 `882e8d2db44dc554fb0ea5077cb7e4bc49e7342a1f0da57901c0802ea21a0863`.
- Runtime: Docker llama.cpp model runner `1 (ac4cdde)` on arm64, one local slot.

The evaluator reads the blind packets only. It uses Gemma in two stages. First,
Gemma decides applicability from the question, role and rubric without seeing
any answers. Second, it grades each anonymous answer in a fresh context, with
the same applicable-item set for all three answers. For a positive grade the
judge must point to an exact numbered evidence line in the answer. The adapter
copies that line to the score file. It records all responses, permits one repair
for an incomplete or invalid structured reply, and stops if the repair fails.
No score is assigned manually. The judge gets 1,536 output tokens and a
16,384-token context with context shifting disabled. Temperature and seed are
the same as generation. The rubric text is the only reference supplied to the
judge. It can identify content and cite output text. Its agreement with the
regional source documents is not independently checked in this pilot.

Read the control first, then report B−A and C−B per case, including ties and
losses. Report raw and normalized C−B means excluding the control. A positive
control delta undermines the specificity of the instrument. This one generator,
one judge run cannot establish general lift or equivalence. The rubric was
model-drafted from the regional documentation and awaits author review.
