# v4 eval, Nov 30, 2026

Tuning job 2177832170381377536 (dog-training-gemini-v2, gemini-3.5-flash,
1 epoch, adapter 4, LR 1.0), evaluated on the 235-image v4 held-out test
set (`gs://cs663-dog-training-dog-data/datasets/test.jsonl`) with
`gemini-finetune/results/cloud-shell-export-2026-11-26/tuned_eval_us.py`
(client location `us`).

Headline: tuned v2 210/235 = 89.4% vs base gemini-3.5-flash 207/235 =
88.1% (+3 correct). Both struggle with walking, mostly confusing it for
standing (tuned 20, base 18).

Per class, tuned v2 (base in brackets): lying down 62/62 (62/62),
sitting 62/62 (60/62), standing 48/49 (48/49), walking 38/62 (37/62).

Non-answers, read from the summary files:

- Tuned: 2 records are outside the confusion matrix (it sums to 233 of
  235). One is the API error, a 429 RESOURCE_EXHAUSTED on record 18
  (`ph_adventurous36_standing_013.jpg`, a standing image, counted
  incorrect, not retried). The other is 1 invalid reply to a walking
  image. The summary's `invalid_count` of 2 counts the API error too, so
  it is 1 invalid reply plus 1 API error, not 2 invalid replies plus 1
  error. Wrong labels: 233 - 210 = 23.
- Base: 8 records are outside the confusion matrix (it sums to 227):
  8 invalid replies (2 sitting, 1 standing, 5 walking images) and 0 API
  errors. Wrong labels: 227 - 207 = 20.

So most of the +3 gain comes from fewer non-answers (2 vs 8), not from
fewer wrong labels (23 vs 20).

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
208/235 = 88.51%. The v1 figure is not a held-out score: 38 of these
235 test images (32 from v3 train and 6 from v3 validation) are
byte-identical to images v1 was tuned or validated on. The base vs v2
comparison has no such overlap: no v4 test image is byte-identical to a
v4 train or validation image. Three v4 test images do have a cropped
copy of the same photo in train or validation (the split is by
uploader); the pairs are listed in `METHODOLOGY.md`, Section 2.
