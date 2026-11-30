# CS663 Project 2 — Attempt Dataset (YouTube): DOWN + SIT + STAY

Attempt-level fine-tuning dataset for the Dog Training Assistant: short
clips of one dog-training command (`DOWN`, `SIT`, or `STAY`), sampled as
still frames at 1 fps, judged with a verdict, a time-to-target, and one
line of coaching advice. Built 2026-11-30 from public YouTube training
videos. See `../SOURCES.md` for the source videos.

## Files

| File | Contents |
|------|----------|
| `train.jsonl` | 62 attempts — training split |
| `validation.jsonl` | 11 attempts — validation split |
| `test.jsonl` | 15 attempts — test split |
| `down_labels_A.jsonl` | 27 attempts (down01 + down02) — labelers' original file |
| `down_labels_B.jsonl` | 22 attempts (down03–down06) — labelers' original file |
| `sit_labels.jsonl` | 10 attempts (sit01–sit07) — labelers' original file |
| `stay_labels_A.jsonl` | 16 attempts (stay01, stay02, stay04–stay06) — labelers' original file |
| `stay_labels_B.jsonl` | 13 attempts (stay07–stay10, stay12) — labelers' original file |
| `labels/*.json` | 88 per-attempt label JSONs (one per attempt) |

The split files (`train.jsonl`, `validation.jsonl`, `test.jsonl`) contain
the labelers' lines byte-for-byte, copied unchanged from
`down_labels_A.jsonl`, `down_labels_B.jsonl`, `sit_labels.jsonl`,
`stay_labels_A.jsonl`, and `stay_labels_B.jsonl` —
no reformatting. Together they contain all 88 attempts, with no overlap
and no attempt left out. The `labels/*.json` files are the human-readable
labels behind each JSONL line (same verdict, times, coaching note, and
per-frame postures).

Frames live in `../images/` (`<attempt_id>_fNN.jpg`) and clips in
`../clips/`; neither is part of the redistributable dataset (see
`../SOURCES.md`). In the JSONL files each frame is referenced by its
Google Cloud Storage URI,
`gs://cs663-dog-training-dog-data/images/<attempt_id>_fNN.jpg`.

## Counts

| | Attempts | Frames |
|---|---:|---:|
| **Total** | **88** | **1079** |
| DOWN | 49 | 589 |
| SIT | 10 | 115 |
| STAY | 29 | 375 |
| Train | 62 | 795 |
| Validation | 11 | 126 |
| Test | 15 | 158 |

Frames per attempt: 6–15 (train 7–15, validation 6–15, test 7–15).

### Verdict mix

| Verdict | Overall | DOWN | SIT | STAY |
|---|---:|---:|---:|---:|
| SUCCESS | 50 | 23 | 5 | 22 |
| EARLY_BREAK | 29 | 19 | 5 | 5 |
| UNCERTAIN | 9 | 7 | 0 | 2 |
| **Total** | **88** | **49** | **10** | **29** |

Per-split verdict mix:

| Split | SUCCESS | EARLY_BREAK | UNCERTAIN | Total |
|---|---:|---:|---:|---:|
| Train | 34 | 21 | 7 | 62 |
| Validation | 7 | 2 | 2 | 11 |
| Test | 9 | 6 | 0 | 15 |

Per-source counts and verdicts are in `../SOURCES.md`.

### Frame postures (label JSONs, 1079 frames total)

| Posture | Frames |
|---|---:|
| sitting | 539 |
| standing | 241 |
| lying down | 241 |
| walking | 33 |
| unclear | 25 |

## Prompt / reply format

Each JSONL line is one Gemini fine-tuning example: a `user` turn with
the attempt's frames (in order) followed by the prompt text, and a
`model` turn with the verdict reply. The prompt text is identical in
structure for every example; only the command, start posture, and
target posture vary.

### User text — DOWN

> These frames are sampled at 1 frame per second from one dog training attempt, in order. Command: DOWN. Start posture: {start_posture}. Target posture: lying down. Judge the attempt from the frames. Reply with the verdict (SUCCESS, EARLY_BREAK, or UNCERTAIN), the time the dog reached the target posture in seconds (or 'never'), and one line of coaching advice.

### User text — SIT

> These frames are sampled at 1 frame per second from one dog training attempt, in order. Command: SIT. Start posture: {start_posture}. Target posture: sitting. Judge the attempt from the frames. Reply with the verdict (SUCCESS, EARLY_BREAK, or UNCERTAIN), the time the dog reached the target posture in seconds (or 'never'), and one line of coaching advice.

`{start_posture}` is the dog's posture in the first frame, one of:
`standing`, `sitting`, `lying down`, `walking`, `unclear` (22 / 35 /
20 / 4 / 7 attempts respectively).

### User text — STAY

> These frames are sampled at 1 frame per second from one dog training attempt, in order. Command: STAY. Start posture: {start_posture}. Target posture: {target_posture}. Judge the attempt from the frames. Reply with the verdict (SUCCESS, EARLY_BREAK, or UNCERTAIN), how long the dog held the target posture in seconds, and one line of coaching advice.

For STAY the target posture is not fixed: it is the posture the dog
was placed in for the stay — `sitting` (23 attempts) or `lying down`
(6 attempts). The reply asks for the hold duration, not a
time-to-target.

### Model reply templates

SUCCESS — dog reached the target and held it to the end of the clip
(DOWN / SIT):

> Verdict: SUCCESS. Reached target at {N}s. Coaching: {one line of coaching advice}.

EARLY_BREAK, target reached then broken — dog reached the target and
then left it before the clip ended (DOWN / SIT):

> Verdict: EARLY_BREAK. Reached target at {N}s. Broke at {M}s. Coaching: {one line of coaching advice}.

EARLY_BREAK, target never reached — dog left the attempt / broke
position before ever reaching the target (DOWN / SIT):

> Verdict: EARLY_BREAK. Never reached target. Broke at {M}s. Coaching: {one line of coaching advice}.

UNCERTAIN — the frames do not show clearly whether the target was
reached (e.g. partial down, dog out of frame) (DOWN / SIT):

> Verdict: UNCERTAIN. Never reached target. Coaching: {one line of coaching advice}.

STAY replies use the hold duration instead of a reached-at time:

SUCCESS — dog held the target posture to the end of the clip:

> Verdict: SUCCESS. Held target for {N}s. Coaching: {one line of coaching advice}.

EARLY_BREAK — dog held the target, then broke before the clip ended:

> Verdict: EARLY_BREAK. Held target for {N}s. Broke at {M}s. Coaching: {one line of coaching advice}.

UNCERTAIN — the frames do not show clearly whether the stay held
(e.g. edited montage, cuts inside the clip):

> Verdict: UNCERTAIN. Held target for {N}s. Coaching: {one line of coaching advice}.

For STAY, `{N}` (the held duration) is the labelers' hold figure: it
is **not** a field in the label JSONs, which carry only
`time_to_target_s` and `break_time_s`. In the stay A batch
(stay01–stay06) the held figure equals the count of target-posture
frames from `time_to_target_s` onward for SUCCESS, and the break time
for EARLY_BREAK. In the stay B batch (stay07–stay12) it equals the
clip length in seconds for SUCCESS and UNCERTAIN, and the break time
for EARLY_BREAK — so for B-batch SUCCESS attempts where the dog only
reached the target part-way through the clip, the stated hold is
longer than the time actually spent in the target posture (see Known
Limitations, stay07_attempt01).

Times are in whole seconds from the start of the clip. `time_to_target_s`
is set on 78 attempts (range 0–12 s) and `break_time_s` on all 29
EARLY_BREAK attempts. Verdict meanings: SUCCESS = reached the target
posture and held it; EARLY_BREAK = reached it then broke, or broke
before reaching it; UNCERTAIN = the outcome cannot be judged from the
frames. For STAY, SUCCESS = held the target posture to the end of the
clip; EARLY_BREAK = left the target posture before the clip ended.

## Label JSON schema (`labels/<attempt_id>.json`)

```json
{
  "attempt_id": "down03_attempt01",
  "command": "down",
  "source_video_url": "https://www.youtube.com/watch?v=dvha29ZZiMA",
  "source_id": "down03",
  "clip_path": "clips/down03_attempt01.mp4",
  "frames": ["down03_attempt01_f01.jpg", "..."],
  "frame_postures": ["sitting", "sitting", "...", "lying down"],
  "start_posture": "sitting",
  "target_posture": "lying down",
  "time_to_target_s": 5,
  "break_time_s": null,
  "verdict": "SUCCESS",
  "coaching_note": "Reward the moment the elbows touch the floor so the down gets faster."
}
```

- `frames` and `frame_postures` always have equal length (6–15 entries).
- `frame_postures` values are only `sitting`, `standing`, `lying down`,
  `walking`, or `unclear`.
- `verdict` is only `SUCCESS`, `EARLY_BREAK`, or `UNCERTAIN`.
- `command` is `down` (target `lying down`), `sit` (target `sitting`),
  or `stay` (target `sitting` or `lying down`).
- The `model` reply in the JSONL line restates the same verdict, times,
  and coaching note as the label JSON; the `user` text restates the same
  start and target postures. Validated 2026-11-30 (see below).

## Frames

- Sampled at **1 frame per second** from each clip, in order.
- **JPEG**, max width **640 px** (verified: every one of the 1079
  referenced frames is 640 px wide; heights are 360 px for landscape
  sources, 1138 px for the portrait TeleTails clips, 480 px for the
  MSPCA clips, 354–366 px for the stay landscape sources, and 1138 px
  for the portrait stay09 Short).
- Frame naming: `<attempt_id>_fNN.jpg`, 1-indexed. In the down B batch
  (`down_labels_B.jsonl`, down03–down06) frames are 1-indexed with
  **f01 = t = 0 s**, so frame `fNN` is at `NN − 1` seconds into the clip
  (e.g. `down03_attempt01_f06.jpg` is t = 5 s, matching
  `time_to_target_s: 5`).

## Split — by source video

The split is by **source video**, not by attempt, so the test set comes
from videos the model has never seen in training. No source video
appears in more than one split.

| Split | Source videos | Attempts |
|---|---|---:|
| Train | down01, down02, down03, sit01, sit02, sit03, sit05, stay01, stay02, stay04, stay05, stay06 | 62 |
| Validation | down04, down05, sit06, stay07, stay09, stay10 | 11 |
| Test | down06, sit07, stay08, stay12 | 15 |

Why this way: attempts from the same video share the same dog, trainer,
room, camera, and lighting, so a random split by attempt would leak
near-duplicates across train and test and inflate test scores. Splitting
by source video makes the test set (down06: chocolate Lab on a mat;
sit07: MSPCA "Sit, Chicken!"; stay08: shelter dog Bran; stay12: Howcast
puppy Darwin) a genuine unseen-video check. The validation set is small
(11 attempts) by design — it is a smoke check, not a second test set.
Note stay01 and sit01 are the SAME source video (Diamond "How to Teach
Your Dog SIT and STAY"), and both are in train, so that video still
appears in only one split.

## Validation (2026-11-30, assembly check)

All checks passed; **no records were excluded** (88 / 88 kept).

- Every line in `down_labels_A.jsonl` (27), `down_labels_B.jsonl`
  (22), `sit_labels.jsonl` (10), `stay_labels_A.jsonl` (16), and
  `stay_labels_B.jsonl` (13) parses as JSON.
- Every `fileUri` basename in every JSONL line exists in `images/`
  (1079 frame references, all present).
- Every `labels/*.json` (88) parses; `frames` and `frame_postures`
  have equal length in all 88; every posture is in
  `{sitting, standing, lying down, walking, unclear}`; every verdict
  is in `{SUCCESS, EARLY_BREAK, UNCERTAIN}`.
- The set of attempt IDs in the JSONL files equals the set in
  `labels/` (88 = 88, no missing, no extra).
- Cross-checks (not required, also passed): each JSONL line's frame
  list equals its label JSON's `frames`; each line's user text states
  the label's start/target postures; each model reply states the
  label's verdict, times, and coaching note.
- Split check: train + validation + test = 88 unique lines, identical
  to the union of the five source JSONL files, no duplicates, no
  source video in more than one split.
- stay04_attempt03 was dropped by its labeler (text slides, no dog):
  confirmed — no label JSON and no JSONL line exist for it. Its clip
  (`clips/stay04_attempt03.mp4`) and 12 extracted frames
  (`images/stay04_attempt03_f*.jpg`) are still on disk but are not
  part of the dataset.

No labels were changed during assembly. No frames were re-viewed.

## Known limitations

Read from the label JSONs and the screening logs
(`../SCREENING_DOWN.md`, `../SCREENING_SIT.md`, `../SCREENING_STAY.md`).
These are properties of the data, not errors — do not "fix" them by
editing labels.

- **Sit raws are 360p.** The YouTube download for most sit videos
  returned format 18 (360p) under the Android player client, so the
  sit source videos — and therefore the sit frames — are 360p, not
  720p. Down sources were downloaded at up to 720p. Sit frames are
  still usable, but lower-resolution than the down frames.
- **Jump cuts inside three sit clips.** The source videos cut
  wide↔close-up inside `sit02_attempt02`, `sit03_attempt01`, and
  `sit05_attempt01`. The attempt is still one continuous
  command→response, but the camera angle changes mid-attempt, and in
  the `sit03_attempt01` close-ups the dog's rear is slightly cropped
  at the frame edge (the wide shots show the whole dog).
- **Partial downs are not credited as reached.** A "partial down"
  (front elbows to the floor, rear still up — common in the down01
  GSP puppy shaping session) does not count as reaching `lying down`.
  Several down01 attempts are UNCERTAIN for exactly this reason
  (down01: 5 UNCERTAIN of 10 attempts). The model must learn the
  full-down bar, not the elbow-touch bar.
- **Some clips start with the dog already lying down.** 14 of the 59
  down+sit attempts have `lying down` as the first frame's posture:
  down02_attempt03, down02_attempt07, down02_attempt09,
  down02_attempt12, down02_attempt15, down03_attempt02,
  down03_attempt05, down03_attempt09, down06_attempt03,
  down06_attempt04, down06_attempt05, down06_attempt06,
  down06_attempt07, and sit02_attempt02. In these clips the dog
  typically leaves the down (reset / walks off) and is lured back
  down, and in 5 of the 14 `time_to_target_s` refers to that
  **re-down**, not to t = 0 s (down02_attempt03 at 5 s,
  down02_attempt09 at 12 s, down02_attempt12 at 7 s,
  down02_attempt15 at 6 s, sit02_attempt02 at 3 s). In the other 9
  the label does record the target as reached at 0 s. A model that
  assumes "already down at frame 1" always means "reached at 0 s"
  will be wrong on those 5 re-down cases — and the only SUCCESS at
  0 s in the whole dataset is down06_attempt07.
- **"unclear" frames where the dog is out of frame.** 25 of 1079
  frames are labelled `unclear`, across 13 attempts
  (down01_attempt02 ×3, down01_attempt06 ×1, down01_attempt09 ×3,
  down03_attempt10 ×2, down04_attempt02 ×3, down05_attempt01 ×2,
  sit05_attempt01 ×1, sit05_attempt02 ×1, sit06_attempt01 ×1,
  stay01_attempt01 ×3, stay01_attempt02 ×2, stay02_attempt04 ×2,
  stay07_attempt01 ×1).
  These are frames where the dog is out of frame, partly cropped,
  or otherwise not judgeable — not a posture. 7 attempts also have
  `unclear` as their `start_posture`.
- **Down B batch frame indexing.** In `down_labels_B.jsonl`
  (down03–down06) frames are 1-indexed with f01 = t = 0 s (see
  "Frames" above). Do not read `fNN` as t = NN s.
- **Small, imbalanced, single-dog-per-source data.** 88 attempts
  from 22 videos; down01 alone contributes 5 of the 9 UNCERTAIN
  labels, and sit has only 10 attempts with no UNCERTAIN examples.
  down06's 7 attempts are mostly a down-stay hold with only 7
  genuine sit→down transitions in a 20:48 video (attempts 06 and 07
  are back-to-back re-downs 10 s apart). Treat test-set scores as
  indicative, not precise.
- **Screening drops are not in this dataset.** Windows were dropped
  at screening when the dog was off-frame, cropped, hidden by
  graphics/cutaways, or when the cue→response spanned a camera cut
  (see the screening logs for the full lists). sit04 (TeleTails
  Part 3) yielded 0 usable attempts and is not represented here.
- **stay07 cue is signed ASL, not audible.** stay07 (Deaf Dogs Rock,
  Sydney the blue heeler) is a deaf dog: the stay cue is a signed
  hand signal, not a spoken word. The frames show the trainer signing
  with both hands; a model must not expect an audible cue in this
  video. A cat also wanders through some frames.
- **stay09 is a 23 s vertical Short, and both its clips are UNCERTAIN
  edited montages.** stay09 (PetCoach SG, Gretel) is a 23-second
  vertical Short, not a full tutorial; its two clips (8 s and 6 s)
  are edited montages with scene changes inside the clip, so neither
  stay can be judged from start to finish and both are labelled
  UNCERTAIN. Candidates to drop from tuning — kept as UNCERTAIN.
- **stay04_attempt01 has `time_to_target_s` 3.** The dog is standing
  at t = 0–2 s and sits at t = 3 s, so the label records the sit at
  3 s — though the stay schema only defined 0 / null for
  `time_to_target_s` (stay assumes the dog is already in the target
  posture at the start of the clip). Do not "fix" this to 0: the
  frames show the dog standing first.
- **stay07_attempt01 model text says "Held target for 15s" though the
  dog reached the sit at t = 3.** The dog is standing at t = 0–2 s
  (one frame `unclear`), sits at t = 3 s, and holds the sit for the
  remaining 12 frames — but the model reply states a 15 s hold,
  because the stay B batch's hold figure uses the clip length (see
  "Prompt / reply format", STAY). The label JSON itself is
  consistent (`time_to_target_s: 3`, 12 sitting frames from t = 3).
- **stay02_attempt03 is EARLY_BREAK per the frame-0 rule, though the
  remaining frames show a clean sit.** The attempt is a down-stay:
  the dog is lying down at frame 0 (target reached at t = 0), then
  sits up at t = 2 s (`break_time_s: 2`) and holds a clean sit for
  the remaining 13 frames. The verdict is EARLY_BREAK because the
  dog left the *target* posture (lying down), even though the sit it
  moved into is itself steady.
- **stay04_attempt03 dropped (text slides, no dog).** The screened
  clip (stay04, 700–712 s) turned out to be title/text cards with no
  dog visible, so the labeler dropped the attempt: no label JSON and
  no JSONL line exist for it. The clip and its 12 frames remain on
  disk but are not part of the dataset.
- **stay03 / stay11 downloads failed (SABR-only streams, need browser
  cookies).** stay03 (Zak George, distraction-proofing) and stay11
  (Howcast, Walter) could not be downloaded: the Android client
  serves SABR-only streams that deliver only a few hundred KB of a
  multi-MB file, and the web client is bot-blocked. Both would need
  browser cookies / a logged-in session to recover (see
  `../SCREENING_STAY.md` and the batch-1 report). Neither is
  represented in the dataset.
