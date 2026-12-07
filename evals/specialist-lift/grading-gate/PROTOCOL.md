# Calibration before rescoring the specialist-lift pilot

Use the existing 16 independent, frozen calibration checks. The archived
Gemma baseline scored 9/16 on these checks, including six false positive
evidence choices. This follow-up screens a single revised prompt and response
schema with the same judge checkpoint. It uses the archived pilot's local
request implementation, temperature and seed. Run one request per check in
fixture order. Give the judge 160 output tokens so it can record a short
reason before deciding. Hide the expected answers and score the same
applicability labels and evidence IDs as the original calibration.

Accept the screen at the existing 16/16 gate. Unparseable, incomplete or
out-of-set replies fail their checks. Preserve the first reply and use no
correction requests. This is follow-up calibration on a known set of probes.
Any passing outcome would still require a separate applicability and evidence
check using longer texts before the six-case analytical comparison could be
reported. Keep the original rubric, generation and scores archived. If this
screen fails, stop the planned analytical comparison and publish the
calibration outcome, including missed evidence and applicability checks.

The revised wording was chosen after learning the original error categories.
The screen measures the combined change to instructions, schema and output
budget on this checkpoint.
