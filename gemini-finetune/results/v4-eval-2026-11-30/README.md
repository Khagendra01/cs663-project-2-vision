# v4 eval, Nov 30, 2026

Tuning job 2177832170381377536 (dog-training-gemini-v2, gemini-3.5-flash,
1 epoch, adapter 4, LR 1.0), evaluated on the 235-image v4 held-out test
set (`gs://cs663-dog-training-dog-data/datasets/test.jsonl`) with
`gemini-finetune/results/cloud-shell-export-2026-11-26/tuned_eval_us.py`
(client location `us`).

Headline: tuned v2 210/235 = 89.4% vs base gemini-3.5-flash 207/235 =
88.1% (+3 correct). Both struggle with walking, mostly confusing it for
standing (tuned 20, base 18). The tuned run had 1 API error (429
RESOURCE_EXHAUSTED on record 18, a standing image, counted incorrect,
not retried) and 2 invalid replies; the base run had 8 invalid replies
and 0 API errors.

## Files here

These `*_summary.json` files hold the metrics blocks exactly as the eval
run printed them. They are **not** the full per-image eval outputs.

## Full per-image files (Cloud Storage)

- `gs://cs663-dog-training-dog-data/results/v4-eval-2026-11-30/v4_tuned_eval_us.json`
  (66,225 bytes, 2026-11-30T08:46:18Z)
- `gs://cs663-dog-training-dog-data/results/v4-eval-2026-11-30/v4_base_eval_us.json`
  (65,766 bytes, 2026-11-30T08:46:18Z)

Tuned endpoint evaluated:
`projects/917815040923/locations/us/endpoints/3106533764839243776`.
The Cloud Run backend now calls the v2 endpoint (revision
cs663-gemini-service-00003-rms), swapped Nov 30, 2026 at 01:08 AM PT
after v2 won the v4 comparison, 210/235 = 89.36% against v1's
208/235 = 88.51%.
