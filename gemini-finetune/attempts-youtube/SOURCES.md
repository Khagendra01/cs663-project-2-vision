# Sources — CS663 Project 2 Attempt Dataset (YouTube)

Every attempt in `datasets/` comes from one of the 22 public YouTube
videos below. Each video contributes one `source_id` (`down01`–`down06`,
`sit01`–`sit07` except sit04, which yielded no usable attempts, and
`stay01`–`stay12` except stay03 and stay11, which failed to download).
The per-source attempt counts and verdicts are read directly from the
label JSONs in `datasets/labels/`; the counts sum to 88 attempts
(50 SUCCESS / 29 EARLY_BREAK / 9 UNCERTAIN).

Screening detail (windows kept/dropped, clip time ranges) is in
`SCREENING_DOWN.md`, `SCREENING_SIT.md`, and `SCREENING_STAY.md`.

## DOWN sources

### down01 — GSP puppy shaping session

- URL: https://www.youtube.com/watch?v=hY3hnV9RPX0
- Dog/trainer: German Shorthaired Pointer puppy, unedited shaping session
- Attempts: 10 — SUCCESS 2, EARLY_BREAK 3, UNCERTAIN 5
  (down01_attempt01–down01_attempt10)
- Split: train

### down02 — McCann Dogs, Minnie

- URL: https://www.youtube.com/watch?v=ugNWDPwSxyk
- Dog/trainer: Minnie (McCann Dogs)
- Attempts: 17 — SUCCESS 10, EARLY_BREAK 6, UNCERTAIN 1
  (down02_attempt01–down02_attempt17)
- Split: train

### down03 — Zak George, Inertia

- URL: https://www.youtube.com/watch?v=dvha29ZZiMA
- Dog/trainer: Inertia the puppy (Zak George)
- Attempts: 12 — SUCCESS 6, EARLY_BREAK 5, UNCERTAIN 1
  (down03_attempt01–down03_attempt12)
- Split: train

### down04 — Howcast, Jack

- URL: https://www.youtube.com/watch?v=KI10cPj7kYA
- Dog/trainer: Jack (Howcast)
- Attempts: 2 — SUCCESS 1, EARLY_BREAK 1
  (down04_attempt01–down04_attempt02)
- Split: validation
- Note: heavily edited (wide↔close-up cuts); only 2 windows survived
  the no-cuts-inside rule.

### down05 — Battersea

- URL: https://www.youtube.com/watch?v=c9wN8p1Huyk
- Dog/trainer: spaniel (Battersea, three approaches shown)
- Attempts: 1 — SUCCESS 1 (down05_attempt01)
- Split: validation
- Note: only 1 clean continuous attempt; the other approaches are
  broken up by talking-head cutaways or the dog is cropped/obscured.

### down06 — Reliable Down Stay, Lab on mat

- URL: https://www.youtube.com/watch?v=qq6QcLD7FAU
- Dog/trainer: chocolate Labrador on a mat (Reliable Down Stay)
- Attempts: 7 — SUCCESS 3, EARLY_BREAK 4
  (down06_attempt01–down06_attempt07)
- Split: test
- Note: mostly a down-stay hold (dog lies on the mat for minutes at a
  time); only 7 genuine sit→down transitions in the 20:48 video.
  Attempts 06 and 07 are back-to-back re-downs 10 s apart.

## SIT sources

### sit01 — Diamond, Nicky

- URL: https://www.youtube.com/watch?v=_jxy2vlJrro
- Dog/trainer: Nicky (Diamond Dog Training, "How to Teach Your Dog SIT and STAY")
- Attempts: 2 — SUCCESS 2 (sit01_attempt01–sit01_attempt02)
- Split: train

### sit02 — Zak George, Hazel

- URL: https://www.youtube.com/watch?v=DPNz6reMVXY
- Dog/trainer: Hazel, Goldendoodle puppy (Zak George)
- Attempts: 2 — SUCCESS 1, EARLY_BREAK 1
  (sit02_attempt01–sit02_attempt02)
- Split: train
- Note: jump cut wide↔close-up inside sit02_attempt02; the puppy
  starts that attempt from a lying/crouched position rather than a
  clean stand.

### sit03 — TeleTails Part 1

- URL: https://www.youtube.com/watch?v=YhD3JsdRo5E
- Dog/trainer: golden dog, park (TeleTails, lure-the-sit, Part 1)
- Attempts: 1 — EARLY_BREAK 1 (sit03_attempt01)
- Split: train
- Note: jump cut wide↔close-up inside the clip; in the close-up
  frames the dog's rear is slightly cropped at the frame edge.

### sit05 — TeleTails Part 2

- URL: https://www.youtube.com/watch?v=eB5RiYOWVsY
- Dog/trainer: same golden dog, park (TeleTails, fading lures, Part 2)
- Attempts: 2 — EARLY_BREAK 2 (sit05_attempt01–sit05_attempt02)
- Split: train
- Note: jump cut (close-up lands ~8–12 s) inside sit05_attempt01;
  sit05_attempt02 ends as the dog shifts into a low crouch at ~27 s.

### sit06 — MSPCA, Reggie

- URL: https://www.youtube.com/watch?v=3rXjvEdYzh4
- Dog/trainer: Reggie, small light dog (MSPCA, "Sit, Reggie!")
- Attempts: 1 — SUCCESS 1 (sit06_attempt01)
- Split: validation

### sit07 — MSPCA, Chicken

- URL: https://www.youtube.com/watch?v=XyHtBF5b_fA
- Dog/trainer: Chicken, big shaggy dog (MSPCA, "Sit, Chicken!")
- Attempts: 2 — SUCCESS 1, EARLY_BREAK 1
  (sit07_attempt01–sit07_attempt02)
- Split: test

## STAY sources

### stay01 — Diamond, Nicky

- URL: https://www.youtube.com/watch?v=_jxy2vlJrro
- Dog/trainer: Nicky (Diamond Dog Training, "How to Teach Your Dog SIT and STAY")
- Attempts: 3 — SUCCESS 3
  (stay01_attempt01–stay01_attempt03)
- Split: train
- Note: same source video as sit01. Attempts 01 and 03 are sit-stays;
  attempt 02 is a down-stay.

### stay02 — Zak George, stay in 3 steps

- URL: https://www.youtube.com/watch?v=GAziMECDxD0
- Dog/trainer: chocolate Lab puppy (Zak George, "stay in 3 steps")
- Attempts: 4 — SUCCESS 2, EARLY_BREAK 2
  (stay02_attempt01–stay02_attempt04)
- Split: train

### stay04 — Kikopup, stay training

- URL: https://www.youtube.com/watch?v=Vk4PPcE1CqY
- Dog/trainer: two dogs (Kikopup, release-cue-first stay training)
- Attempts: 3 — SUCCESS 3
  (stay04_attempt01, stay04_attempt02, stay04_attempt04)
- Split: train
- Note: attempt 01 is a small brown/white dog indoors; attempts 02 and
  04 are a white dog outdoors on grass. stay04_attempt03 was dropped
  by the labeler (text slides, no dog) — no label exists for it.

### stay05 — Kikopup, sit stay

- URL: https://www.youtube.com/watch?v=ksBLKi6lj1s
- Dog/trainer: border collie, outdoors on a lawn (Kikopup, "sit stay",
  3 Ds proofing)
- Attempts: 3 — SUCCESS 3
  (stay05_attempt01–stay05_attempt03)
- Split: train

### stay06 — McCann, 5-minute stay plan

- URL: https://www.youtube.com/watch?v=2EGY6fNHESc
- Dog/trainer: border collie, indoor training room on a mat (McCann
  Dogs, 5-minute stay plan)
- Attempts: 3 — SUCCESS 2, EARLY_BREAK 1
  (stay06_attempt01–stay06_attempt03)
- Split: train
- Note: the video is actually 15:26 long, not ~5 minutes.

### stay07 — Deaf Dogs Rock, Sydney

- URL: https://www.youtube.com/watch?v=cSRShSkB9Ho
- Dog/trainer: Sydney, blue heeler (Deaf Dogs Rock / Savvy Dog Training)
- Attempts: 3 — SUCCESS 3
  (stay07_attempt01–stay07_attempt03)
- Split: validation
- Note: Sydney is deaf — the stay cue is signed ASL, not audible. A
  cat also wanders through some frames.

### stay08 — Courageous Canines, Bran

- URL: https://www.youtube.com/watch?v=xGy_awTyuIw
- Dog/trainer: Bran, shelter dog (Courageous Canines, 300 Peck)
- Attempts: 4 — SUCCESS 3, EARLY_BREAK 1
  (stay08_attempt01–stay08_attempt04)
- Split: test

### stay09 — PetCoach SG, Gretel

- URL: https://www.youtube.com/watch?v=b7d2Ef0rXQY
- Dog/trainer: Gretel, merle dog (PetCoach SG)
- Attempts: 2 — UNCERTAIN 2
  (stay09_attempt01–stay09_attempt02)
- Split: validation
- Note: the video is a 23 s vertical Short, not a full tutorial; both
  clips are edited montages with scene changes inside the clip, so
  neither stay can be judged start to finish. Candidates to drop from
  tuning — kept as UNCERTAIN.

### stay10 — Top Dog Tips

- URL: https://www.youtube.com/watch?v=LbyKZ08JbEY
- Dog/trainer: two chocolate Labs, backyard (Top Dog Tips)
- Attempts: 2 — SUCCESS 1, EARLY_BREAK 1
  (stay10_attempt01–stay10_attempt02)
- Split: validation
- Note: two dogs appear in most of the video; the clips use segments
  where only one dog is in frame.

### stay12 — Howcast, puppy Darwin

- URL: https://www.youtube.com/watch?v=vYRlD8uB1yg
- Dog/trainer: Darwin, small brown curly puppy, white studio (Howcast)
- Attempts: 2 — SUCCESS 2
  (stay12_attempt01–stay12_attempt02)
- Split: test

## Screened but not in the dataset

- **sit04** — TeleTails Part 3, verbal "sit" + hand signal
  (`https://www.youtube.com/watch?v=ZOsnhqsMYF0`): downloaded and
  screened, 0 usable attempts — the dog is already sitting while the
  cue is demonstrated (no stand→sit transition), and the one
  spontaneous sit has no observable command. Not represented in the
  dataset.
- **stay03** — Zak George, distraction-proofing
  (`https://www.youtube.com/watch?v=2-_rxxKxseU`): download FAILED —
  the Android client serves SABR-only streams that deliver only ~279 KB
  of a ~50 MB file (0 frames extractable); web client bot-blocked.
  0 attempts. Would need browser cookies / a logged-in session to
  recover.
- **stay11** — Howcast, dog Walter
  (`https://www.youtube.com/watch?v=_XFGgiQnoY0`): download FAILED,
  same cause as stay03 (Android format delivers only ~48 KB for a
  2:00 video; web client bot-blocked). 0 attempts. Would need browser
  cookies / a logged-in session to recover.

## Licensing / redistribution — read this before sharing

The source videos are third-party YouTube content owned by their
respective creators/channels (McCann Dogs, Zak George, Howcast,
Battersea, Diamond Dog Training, TeleTails, MSPCA, Kikopup,
Deaf Dogs Rock / Savvy Dog Training, Courageous Canines, PetCoach SG,
Top Dog Tips, and the other uploaders above). **The video files (`raw_videos/`), extracted frames
(`images/`), and clips (`clips/`) are NOT licensed for redistribution.**
Do not publish, upload, or share them, and do not commit them to git.

What may be shared (after parent review) is only the derived,
non-media material in this folder:

- the JSONL files in `datasets/` (`train.jsonl`, `validation.jsonl`,
  `test.jsonl`, plus the labelers' original `down_labels_A.jsonl`,
  `down_labels_B.jsonl`, `sit_labels.jsonl`, `stay_labels_A.jsonl`,
  and `stay_labels_B.jsonl`),
- the per-attempt label JSONs in `datasets/labels/`,
- `datasets/README.md`, and
- this `SOURCES.md` (URLs + attribution, so anyone can re-derive the
  frames from the original videos themselves).

Anyone reusing the dataset should fetch the videos from the URLs above
themselves and respect the creators' rights and YouTube's terms of use.
This dataset was built for a CS663 course project (non-commercial,
educational use).
