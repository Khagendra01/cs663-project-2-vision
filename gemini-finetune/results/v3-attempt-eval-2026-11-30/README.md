# Model B v3 attempt eval — Nov 30, 2026

Multimodal fine-tune (job 4661016509550690304, `dog-training-gemini-v3`,
base gemini-3.5-flash, 1 epoch, adapter size 4, LR multiplier 1.0),
trained on 62 attempts from `gemini-finetune/attempts-youtube/datasets/train.jsonl`.
Evaluated on the 15 held-out attempts in `attempts-test.jsonl`
(from videos unseen in training; labeled 10 SUCCESS / 5 EARLY_BREAK /
0 UNCERTAIN). Each attempt sent its full frames (7-15) plus prompt to
the model; the verdict was pulled from the reply and compared with the
labeled verdict. Client location `us`; v3 called through its endpoint
`projects/917815040923/locations/us/endpoints/4234122521542131712`.

## Result: a tie

| Model | Correct | Accuracy |
|---|---|---|
| Tuned v3 | 13/15 | 86.7% |
| Base gemini-3.5-flash | 13/15 | 86.7% |

v3 missed down06_attempt05 and down06_attempt06 (both called SUCCESS
instead of EARLY_BREAK). Base missed down06_attempt03 and
down06_attempt06. Both were wrong on down06_attempt06. v3 fixed the
base's down06_attempt03 error; base got down06_attempt05 right.
No errors, no retries needed; every attempt returned a verdict.

Per class, both models: SUCCESS 10/10, EARLY_BREAK 3/5, UNCERTAIN 0/0
(none in the test split). 15 attempts is small: one attempt either way
is noise, so this is not a win for either model. The value is that the
multimodal fine-tune now exists and was measured on real held-out
attempts; the live app still runs v2 (single-image posture), because v3
takes multi-frame attempt input while the app sends single frames, and
a tie gives no reason to risk the demo.

## Files

- `v3_attempt_eval_summary.json` — v3 metrics + per-attempt table.
  Built by `build_summaries.py` from the eval run report; the full
  per-attempt JSON is in Cloud Storage (see below).
- `base_attempt_eval_summary.json` — same for the base model.
- `build_summaries.py` — rebuilds the two summary JSONs from the
  per-attempt table in the eval run report. No numbers here are
  invented: the table is the one the eval run reported.

Full per-attempt JSONs, the eval script (`attempts_eval_us.py`) and
both run logs live only in Cloud Storage at
`gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/`:
`v3_attempt_eval.json`, `base_attempt_eval.json`,
`comparison_summary.json`, `attempts_eval_us.py`, `v3_attempt_eval.log`,
`base_attempt_eval.log`.
