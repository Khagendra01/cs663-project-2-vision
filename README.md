# CS663 Project 2: Dog Training Assistant

Computer Vision (CS663), California State University, East Bay, Fall 2026
Group 5: Arnav Verma, Khagendra Khatri

> **Two repos.** Repo 1 = app (GitHub B):
> https://github.com/Khagendra01/cs663-project-2-app, the Android app and the
> Cloud Run backend it calls. Repo 2 = vision (GitHub A, this repo):
> https://github.com/Khagendra01/cs663-project-2-vision, the models, the data,
> the evaluations, the testing docs and the report.

A mobile vision system that watches a dog through the phone camera and tells
the trainer whether the dog did the command and held it: sitting, standing,
lying down or walking. Models C (detector) and A (posture) run on the phone on
every frame, a time-based state machine gives the verdict, and Model B (a
fine-tuned Gemini) checks the decisive frames after the verdict. Base Gemini
writes the coaching tip.

Proposal graded 28/30. Project 2 - Results due Dec 1, 2026.

- **Report (PDF):** [`docs/CS663_Project2_Results_Report_Group5.pdf`](docs/CS663_Project2_Results_Report_Group5.pdf)
  (built by `docs/build_report.py`)
- **Final presentation (PDF):** [`docs/CS663_Project2_Final_Presentation_Group5.pdf`](docs/CS663_Project2_Final_Presentation_Group5.pdf)
- **Final presentation (PowerPoint, speaker notes included):** [`docs/CS663_Project2_Final_Presentation_Group5.pptx`](docs/CS663_Project2_Final_Presentation_Group5.pptx)
  (built by `docs/build_deck.py`)
- **Demo video (YouTube):** <https://youtu.be/-kCnFCE31_k>
- **Testing:** [`TESTING.md`](TESTING.md) · **Methodology:** [`METHODOLOGY.md`](METHODOLOGY.md) ·
  **Project history and requirements audit:** [`JOURNEY.md`](JOURNEY.md)

## Contributions

From the commit history of both repos.

| Member | Main technical contributions |
|---|---|
| Khagendra Khatri | Proposal; dataset collection and licensing v1-v4 (1,000 images, 250/class, split by uploader); Model B: Gemini fine-tuning (v1 = Job A on dataset v3, v2 = job 2177832170381377536 on dataset v4, v3 = the attempt-level tune on 62 of 88 YouTube attempts) and their evaluation; Model A training (MobileNetV3Small, curves, TFLite export); Model C YOLOv8n study; Cloud Run backend and GCP project, including the Nov 30 swap to the v2 endpoint; first Android app (single-photo comparison, cloud Start Sequence mode, READY gate, JSON feedback contract); video sequence layer: state machine, 6 real-video sequences, 180-scenario Model B corpus; METHODOLOGY, TESTING and JOURNEY docs. |
| Arnav Verma | On-device three-model app: CameraX pipeline, Model C (EfficientDet-Lite0 via MediaPipe) and Model A (LiteRT) on the phone, Model B verdict check and base-Gemini coaching; time-based SequenceSession state machine with 21 JUnit tests; replay mode and the emulator runs; offline detector-recall and crop-vs-whole-frame checks; Python state-machine port to the app rules (42 tests) and the Nov 25 video re-run; report generator (`docs/build_report.py`) and the results report; pretrained-vs-fine-tuned Model A test comparison; Nov 30 close-out doc fixes. |

Most of Arnav's code is in repo 1 (the on-device app); most of Khagendra's is
in this repo.

## What's in this repo

| Folder | Contents |
|---|---|
| `model-a/` | **Model A**, posture classifier: MobileNetV3Small fine-tuned on dataset v4. Training script, curves, confusion matrix, metrics, test predictions, pretrained-vs-fine-tuned comparison, Keras model and `model_a.tflite` (the file the app runs). |
| `gemini-finetune/` | **Model B**, fine-tuned Gemini: the dataset (v1 to v4), collection and assembly scripts, Vertex AI tuning JSONL, evaluation scripts and results. Also the 180-scenario sequence-advice corpus (`model-b-scenarios/`). |
| `model-c/` | **Model C**, dog detector: offline study of pretrained YOLOv8n (COCO). The app's detector on the phone is EfficientDet-Lite0 (in repo 1), see below. |
| `video-sequence-layer/` | Temporal state machine (frame postures to SUCCESS / EARLY_BREAK / UNCERTAIN), 42 unit tests on the app's rules (Nov 11 rules kept in `state_machine_nov11.py`), sequence evaluation harness and 6 real-video test sequences. See its README. |
| `docs/` | Report and deck (PDF and the Python scripts that build them), proposal, figures, lab deliverables and plans. |
| `android-app/` | Old copy of the v1 lab app (single photo, cloud only). Not the current app; the current app is in repo 1. |
| `cloud-run-backend/` | Copy of the Cloud Run backend. Repo 1 holds the current backend and its README; the defaults here match it. |
| `internal-notes/` | Working notes and project history. |

## The three models

| Model | What it is | Where it runs | Held-out result |
|---|---|---|---|
| A, posture | MobileNetV3Small (ImageNet), fine-tuned by us on v4 | Phone (LiteRT), whole frame, every frame | **74.9%** (176/235) on the v4 test set; validation 77.7%; macro-F1 0.744. Pretrained, frozen backbone with only the new head: 67.7% (159/235), macro-F1 0.671 (`model-a/pretrained_baseline.md`) |
| B, verdict check | gemini-3.5-flash supervised fine-tune (image + text), v2: job 2177832170381377536, trained on v4 (626 train / 139 validation) | Cloud (Vertex AI endpoint behind Cloud Run), 2-3 decisive frames after the verdict | **89.4%** (210/235) vs base gemini-3.5-flash 88.1% (207/235) on the v4 test set |
| C, dog detector | Pretrained COCO detector, not fine-tuned. Phone: EfficientDet-Lite0 int8 (MediaPipe). Offline study: YOLOv8n | Phone, every frame, as a gate (no dog, frame not judged) | EfficientDet-Lite0 with the app's accept rule: dog found in 96% of the 111 clip frames (repo 1 `eval/model_c_recall_results.md`). YOLOv8n offline study: 81.7% (49/60) of v4 test photos, 58.6% (65/111) of clip frames |

Model B per class on the v4 test set, tuned v2 (base in brackets): lying down
62/62 (62/62), sitting 62/62 (60/62), standing 48/49 (48/49), walking 38/62
(37/62). Most of the +3 gain comes from fewer non-answers (tuned 1 invalid
reply + 1 API error, base 8 invalid replies), not fewer wrong labels (23 vs 20).
Summary files: `gemini-finetune/results/v4-eval-2026-11-30/`. The deployed v2
tuning is single-image posture classification, not the attempt-level format in
proposal Section 7 (issue #6).

Model B v3, the attempt-level tune (job 4661016509550690304, Nov 30): trained on
62 whole attempts (7-15 frames at 1 fps plus the attempt prompt, verdict as the
reply) cut from public YouTube training videos, split by source video. On 15
held-out attempts it scored 13/15 = 86.7%, the same as base gemini-3.5-flash, so
the app keeps v2 (the app sends single frames, v3 expects a whole attempt).
Details: METHODOLOGY.md Section 4,
`gemini-finetune/results/v3-attempt-eval-2026-11-30/`.

Earlier v1 Model B (Job A 1708100736908263424, dataset v3, 102/26/43), before
the Nov 30 swap: tuned 38/43 = 88.4% vs base 37/43 = 86.0% on the v3 test set
(`gemini-finetune/results/tuned-results.md`, `base-results.md`).

Model A judges the whole frame because it scored higher that way: 75.3% whole
frame vs 68.5% on Model C's crop, on the same 235 test photos (repo 1
`eval/model_a_crop_vs_full.md`).

Full system: the app samples up to about 5 fps. On-device time per frame
(Model C + Model A) was measured on the Android emulator only: median 94-149 ms,
p90 128-335 ms over 4 full attempts. A Nov 30 emulator smoke test of the main
build gave SUCCESS with Model B VERIFIED 2/2 (6.4-6.8 s per frame) and a
coaching tip in 3.2 s. The app has not yet run on a physical phone with a real
dog (issue #2). The 6 video clips used for replay share source videos with the
training data, so they are not held out. Details in `TESTING.md`.

## Dataset (v4, used by Models A and B)

1,000 visually verified dog images, 250 per class, from 483 sources. All
licensed stock from Wikimedia Commons (CC0, public domain, CC BY, CC BY-SA),
not the group's own dogs. Title, URL, licence, artist and uploader for every
image: `gemini-finetune/real-data-v4/provenance.json`.

- Split by source (photo uploader or video id), never shuffled: train 626 /
  validation 139 / test 235. No test image is byte-identical to a train or
  validation image. Splitting by uploader does not catch a photo uploaded
  twice: 3 test images have a cropped copy in train or validation (4 pairs
  across splits, listed in `METHODOLOGY.md` Section 2).
- JSONL for Vertex AI tuning: `gemini-finetune/real-jsonl-v4/` (bucket
  placeholder `gs://YOUR_BUCKET`) and `real-jsonl-v4-ready/` (the group's own
  bucket URIs).
- Earlier versions kept in full: v1 (`real-data/`, 37), v2 (`real-data-v2/`,
  110), v3 (`real-data-v3/`, 171, used for the v1 Model B).
- Source videos the clip frames came from: `gemini-finetune/real-videos/`.
- Prompt used in every training record and evaluation: "Look at the image of
  the dog. What is the dog doing? Answer with exactly one of: sitting,
  standing, lying down, walking."

## Pipeline scripts

In `gemini-finetune/`:

- `download_candidates.py`, `download_round3.py`, `download_sitting2.py`,
  `collect_v4.py`, `collect_v4_walk2.py`, `collect_v4_walk3.py`: collect
  candidate stock photos and videos
- `make_sheets_v4.py`: contact sheets used to check every image by eye
- `extract_frames.py`: extract frames from source videos
- `build_jsonl.py`, `assemble_v2.py`, `assemble_v3.py`, `assemble_v4.py`: build
  the train / validation / test JSONL, split by source
- `upload_to_gcs.sh`: upload images and JSONL to the Cloud Storage bucket
- `test_tuned_model.py`, `evaluate.py`,
  `results/cloud-shell-export-2026-11-26/tuned_eval_us.py`: evaluate tuned vs
  base (accuracy, per class, confusion matrix)

In `model-a/`: `train_model_a.py` (about 7 min on CPU) and
`eval_pretrained_baseline.py` (phase 1 alone, scored on test). In `model-c/`:
`detect_dogs.py`.

## Backend

The deployed backend is Cloud Run service `cs663-gemini-service` (project
`cs663-dog-training`, region `us-central1`), calling the Model B v2 endpoint
`projects/917815040923/locations/us/endpoints/3106533764839243776`. Its source
and README are in repo 1, `cloud-run-backend/`.

## Maintainer

khagendra01 — khagendrakhatri365@gmail.com
