# SIT attempt screening log — CS663 Project 2 (Dog Training Assistant)

Screened 2026-11-30 (evening PT) from preview frames (1 frame / 5 s) plus 1-fps
fine frames around candidate windows. No postures or verdicts were labelled;
this log records only what was seen in each window and why windows were kept
or dropped. All clips cut with `ffmpeg -ss <start> -t <dur> -c copy`
(no re-encode needed on any clip). Every clip was spot-checked with a
mid-clip frame (see `images/clipcheck/<clip>_mid.jpg`).

## Download notes

- Default yt-dlp web client failed on 6 of 7 videos (YouTube "Sign in to
  confirm you're not a bot" / HTTP 429 / read timeouts). All recovered with
  `--extractor-args "youtube:player_client=android"`; sit07 additionally
  needed `-f "18/best"` (the `bv*[height<=720]+ba` selector found no
  formats under the android client for that video). Android client returns
  format 18 (360p) for most videos, so raws are 360p, not 720p — still
  usable for the attempt dataset.
- sit01 (`_jxy2vlJrro`): the sibling stay-worker had already downloaded the
  identical video ID as `raw_videos/stay01.mp4`; sit01.mp4 is a byte copy of
  that file (verified duration 533.2 s), not a second download.
- Concurrent sibling workers (down/stay) were downloading in the same
  `raw_videos/` directory at the same time; their files (`down*`, `stay*`)
  are not part of this log.
- sit08–sit11 were NOT attempted: all of #1–#7 downloaded and yielded
  10 usable clips, and time was better spent screening than downloading
  lower-priority sources.

## Per-source summary

| ID | Video | Downloaded | Duration | Size | Res | Usable clips |
|----|-------|-----------|----------|------|-----|--------------|
| sit01 | Diamond Dog Training, "How to Teach Your Dog SIT and STAY" (`_jxy2vlJrro`), dog Nicky | yes (copy of stay01, same video ID) | 533.2 s (8:53) | 17 MB | 640x360 | 2 |
| sit02 | Zak George, puppy Hazel Goldendoodle (`DPNz6reMVXY`) | yes (android client) | 441.9 s (7:22) | 36 MB | 640x360 | 2 |
| sit03 | TeleTails Part 1, lure-the-sit (`YhD3JsdRo5E`) | yes (android client) | 55.0 s | 4.6 MB | 360x640 | 1 |
| sit04 | TeleTails Part 3, verbal "sit" + hand signal (`ZOsnhqsMYF0`) | yes (android client) | 58.4 s | 4.4 MB | 360x640 | 0 |
| sit05 | TeleTails Part 2, fading lures (`eB5RiYOWVsY`) | yes (android client) | 37.8 s | 3.0 MB | 360x640 | 2 |
| sit06 | MSPCA "Sit, Reggie!", small dog (`3rXjvEdYzh4`) | yes (default client) | 42.7 s | 5.0 MB | 640x480 | 1 |
| sit07 | MSPCA "Sit, Chicken!", big dog (`XyHtBF5b_fA`) | yes (android client, `-f 18/best`) | 32.0 s | 1.2 MB | 480x360 | 2 |
| sit08–sit11 | K9 Academy / K9-1 / Howdini / Cesar Millan | not attempted | — | — | — | — |

**Total usable sit clips: 10.**

## Clips

All under `clips/` (paths relative to
`~/workspace/cs663-project-2-vision/gemini-finetune/attempts-youtube/`).

### sit01 — Diamond Dog Training, dog Nicky (indoor, tile floor, grey backdrop)
- `clips/sit01_attempt01.mp4` — 175–190 s (15.0 s). Dog standing with the
  trainer's treat lure at its nose (~175–180 s), haunches lowering ~181–184 s,
  sitting by ~185 s, trainer rewarding at ~190 s. Whole dog in frame throughout.
- `clips/sit01_attempt02.mp4` — 255–269 s (14.0 s). Dog standing after a
  down (~255 s), lure at nose, sitting by ~260 s, sitting with hand signal
  held to ~269 s. Whole dog in frame throughout.

### sit02 — Zak George, puppy Hazel (indoor rug)
- `clips/sit02_attempt01.mp4` — 133–148 s (15.0 s). Puppy standing, lure at
  nose (~133 s), jumps up at the lure ~135 s, then lowers into a sit ~140–145 s,
  sitting with hand signal at ~148 s. Whole puppy in frame. Note: the
  mid-attempt jump-up is inside the clip; the labelling stage judges it.
- `clips/sit02_attempt02.mp4` — 246–256 s (10.0 s). Puppy low/crouched on the
  rug (~246 s), trainer's raised hand signal, puppy sitting by ~250 s,
  standing/released ~255 s. Caveat: puppy starts from a lying/crouched
  position rather than a clean stand, and the video cuts wide↔close-up
  around the window edges.

### sit03 — TeleTails Part 1, golden dog (park)
- `clips/sit03_attempt01.mp4` — 19–28 s (9.2 s). Trainer guiding with the
  treat in hand, dog sitting by ~23 s (close-up) and sitting facing the
  trainer in the wide shot ~25–27 s while being rewarded. Caveat: the video
  cuts wide↔close-up inside the clip; in the close-up frames the dog's rear
  is slightly cropped at the frame edge, but the wide shots show the whole dog.

### sit05 — TeleTails Part 2, same golden dog (park)
- `clips/sit05_attempt01.mp4` — 0–12 s (12.0 s). Dog standing at video start,
  trainer luring with a treat at the nose (~1 s), dog lowering into a sit
  ~4–7 s, sitting and taking the treat ~10 s. Whole dog in frame (wide shot;
  a close-up cut lands ~8–12 s).
- `clips/sit05_attempt02.mp4` — 20–28 s (8.2 s). Trainer shows the empty hand
  ("no food in your hand", ~21 s), dog standing, trainer guides with the
  empty hand, dog sitting by ~24 s. Caveat: at ~27 s the dog shifts into a
  low crouch as the clip ends; the sit itself (~24 s) is clear.

### sit06 — MSPCA "Sit, Reggie!", small light dog (office)
- `clips/sit06_attempt01.mp4` — 4–15 s (11.1 s). Dog enters frame ~5 s,
  standing facing the seated trainer, lure ~7 s, sitting by ~9 s, trainer
  rewarding ~14–15 s. Whole dog in frame throughout.

### sit07 — MSPCA "Sit, Chicken!", big shaggy dog (indoor room)
- `clips/sit07_attempt01.mp4` — 3–13 s (10.2 s). Dog enters from behind the
  table ~4–5 s, standing, trainer lures, dog sitting by ~8–9 s, holding
  the sit ~11–12 s. Whole dog in frame once it enters.
- `clips/sit07_attempt02.mp4` — 14–25 s (11.1 s). Dog standing near the gate
  ~15 s, trainer raises the treat hand ~16 s, dog lowering into a sit ~16–17 s,
  sitting and being rewarded ~18–25 s. Whole dog in frame throughout.

## Dropped windows (with reason)

- **sit01 ~40–70 s** (verified chapter "~00:50 teaching sit with treat"):
  trainer talking-head shots with the dog out of frame for most of the
  stretch; no continuous command→response visible. Dropped: dog leaves frame.
- **sit01 ~75–140 s**: dog standing while the trainer lures repeatedly; the
  dog never sits in this stretch (still standing at 140 s). No sit response
  to cut. Dropped: no sit outcome in window.
- **sit01 ~150 s**: dog sniffing the ground / crouched, no cue visible.
  Dropped: command not observable.
- **sit01 ~210–230 s**: camera framing cuts the dog off at the bottom of
  frame; dog sniffing near the trainer's feet. Dropped: dog not whole in frame.
- **sit01 ~250 s**: dog in a DOWN (lying, front stretched), not a sit.
  Dropped: not a sit attempt (down behaviour).
- **sit01 ~355–365 s** (verified chapter "~05:57 sit-stay for time"): the dog
  is already sitting when the shot resumes after a talking-head cut; the
  cue/transition is hidden by the edit. Dropped: command not observable
  (no visible transition).
- **sit01 ~410–440 s** (verified chapter "~07:00 sit-stay for distance"):
  dog lying in a down-stay at distance; no stand→sit transition anywhere
  in the sampled frames. Dropped: not a sit attempt.
- **sit01 ~470 s**: dog partially out of frame at the left edge while the
  trainer walks past. Dropped: dog not whole in frame.
- **sit02 ~0–110 s**: intro / puppy held in laps, no training. Dropped: no
  attempt.
- **sit02 ~200 s**: puppy rearing up on hind legs at the side table.
  Dropped: no sit response.
- **sit02 ~225–235 s**: puppy already sitting when the shot starts; the
  transition happened off-shot. Dropped: command/transition not observable.
- **sit02 ~240 s**: puppy in a DOWN (lying). Dropped: not a sit attempt.
- **sit02 ~290–320 s**: puppy standing/sniffing, trainer talking; no sit.
  Dropped: no sit outcome in window.
- **sit02 ~350–380 s**: puppy lying down. Dropped: not a sit attempt.
- **sit02 ~410 s**: outdoor shot, puppy lying in grass, no trainer/cue.
  Dropped: command not observable, not a sit attempt.
- **sit03 ~0–12 s**: lure shown, but the dog jumps up at the treat instead
  of sitting ("he's jumping instead of sitting", ~14 s); the window ends
  before any sit. Not cut as its own clip — the successful sit from the
  same sequence is attempt01 (19–28 s). Dropped: no sit outcome in window.
- **sit03 ~40 s**: dog lying down (down lure demo). Dropped: not a sit attempt.
- **sit03 ~50 s**: dog standing in close-up, rear out of frame.
  Dropped: dog not whole in frame, no sit outcome.
- **sit04 (whole video, 0–58 s)**: no usable sit attempt. 0–30 s the dog is
  already sitting while the trainer demonstrates adding the cue (no
  stand→sit transition); ~38–50 s the dog offers a sit spontaneously with
  the trainer's hands at her sides (no observable command — the cue, if
  any, is verbal-only and unverifiable from frames). The ~30 s frame also
  has the dog standing in a close-up with its rear cut off. Dropped:
  command not observable / no visible transition.
- **sit06 ~20–42 s**: dog remains seated in a sustained sit-hold after the
  first attempt, with a hand signal at ~30 s; no new stand→sit transition.
  Dropped: no new attempt (sit-hold, not a sit transition).
- **sit07 ~0–3 s**: dog mostly hidden behind the table, only its rear
  visible. Dropped: dog not whole in frame.

## Files

- Raws: `raw_videos/sit01.mp4` … `raw_videos/sit07.mp4`
- Clips: `clips/sitNN_attemptMM.mp4` (10 files, listed above)
- Preview frames (1/5 s): `images/preview_sitNN/`
- Fine frames (1 fps, candidate windows): `images/fine_sitNN/`,
  `images/fine_sit01/`, `images/fine_sit02/`
- Mid-clip verification frames: `images/clipcheck/`

## Handoff notes for the labelling stage

- All 10 clips are single continuous command→response windows, 8–15 s each.
- Known imperfections kept in the log (not hidden): jump cuts wide↔close-up
  inside sit02_attempt02, sit03_attempt01, sit05_attempt01; brief partial
  framing in sit03_attempt01 close-ups; sit05_attempt02 ends as the dog
  shifts posture at ~27 s; sit02_attempt01 contains a mid-attempt jump-up
  at the lure before the sit.
- sit04 is the only zero-yield source; its ~38–50 s spontaneous sit could be
  re-reviewed with audio if the labelling stage wants verbal-cue attempts.
- Nothing was committed to git.
