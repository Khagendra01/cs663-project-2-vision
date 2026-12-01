# STAY screening log — CS663 Project 2 attempt dataset (YouTube)

Worked 2026-11-30. Worker: DOWNLOAD + SCREEN (stay). No posture labels or
hold/break verdicts assigned here — a later stage does that. Nothing committed to git.

Method: `yt-dlp -f "bv*[height<=720]+ba/b[height<=720]"`; preview frames every
5 s (`ffmpeg -vf fps=1/5,scale=640:-1`) viewed as contact sheets; windows cut with
`ffmpeg -ss <start> -t <dur> -c copy` (no re-encode needed); every clip duration
verified with ffprobe (all within 0.25 s of target) and a mid-frame of all 30 clips
visually checked. A window starts just before the stay cue (or the dog being placed
in sit/down) and ends at the release/break or before the next cut. Clips are 5–15 s,
one continuous hold-or-break, no cuts inside.

## Download summary

Plain yt-dlp was bot-blocked ("Sign in to confirm you're not a bot") on stay02,
stay03, stay05, stay06; stay01 timed out; stay07 reported "not available" (a
bot-check artifact). All recovered with
`--extractor-args "youtube:player_client=android"` except stay03/stay11 (see failures).

sit01 overlap: `raw_videos/` was EMPTY at start and no `sit01` file existed anywhere
under `cs663-project-2-vision`, so stay01 was downloaded fresh. (The parallel SIT
worker later wrote `sit01.mp4` into the same shared folder — byte-identical size
17,126,609 to `stay01.mp4`, confirming it is the same video. Do not confuse the
other stages' files in this folder — `sit*`, `down*` — with stay sources.)

| source | video | downloaded | duration | file | attempts |
|---|---|---|---|---|---|
| stay01 | _jxy2vlJrro — Diamond Dog Training, Nicky | yes (android retry) | 533 s (8:53) | stay01.mp4, 17.1 MB, 640x360 | 3 |
| stay02 | GAziMECDxD0 — Zak George | yes (android retry) | 609 s (10:09) | stay02.mp4, 56.7 MB, 640x360 | 4 |
| stay03 | 2-_rxxKxseU — Zak George, distraction-proofing | NO — see failures | 657 s claimed (10:57) | none (truncated file deleted) | 0 |
| stay04 | Vk4PPcE1CqY — Kikopup, release-cue-first | yes (plain, 1st try) | 1117 s (18:37) | stay04.mkv, 84.5 MB, 854x472 | 4 |
| stay05 | ksBLKi6lj1s — Kikopup, 3 Ds proofing | yes (android retry) | 469 s (7:49) | stay05.mp4, 31.0 MB, 640x360 | 3 |
| stay06 | 2EGY6fNHESc — McCann, 5-min stay plan | yes (android retry) | 926 s (15:26 — NOT ~5 min; title vs actual length differ) | stay06.mp4, 28.7 MB, 640x360 | 3 |
| stay07 | cSRShSkB9Ho — Deaf Dogs Rock / Savvy, dog Sydney | yes (android retry) | 261 s (4:21) | stay07.mp4, 17.9 MB, 640x360 | 3 |
| stay08 | xGy_awTyuIw — Courageous Canines, 300 Peck, Bran | yes (android) | 999 s (16:39) | stay08.mp4, 49.5 MB, 630x360 | 4 |
| stay09 | b7d2Ef0rXQY — PetCoach SG, Gretel | yes (android) | 23 s — the video IS a 23 s vertical Short, not a full tutorial | stay09.mp4, 1.7 MB, 360x640 portrait | 2 |
| stay10 | LbyKZ08JbEY — Top Dog Tips | yes (android) | 308 s (5:08) | stay10.mp4, 17.5 MB, 638x360 | 2 |
| stay11 | _XFGgiQnoY0 — Howcast, dog Walter | NO — see failures | 120 s claimed (2:00) | none (truncated file deleted) | 0 |
| stay12 | vYRlD8uB1yg — Howcast, puppy Darwin | yes (android) | 123 s (2:03) | stay12.mp4, 6.1 MB, 640x360 | 2 |

**Total usable stay clips: 30** (stay01: 3, stay02: 4, stay04: 4, stay05: 3, stay06: 3,
stay07: 3, stay08: 4, stay09: 2, stay10: 2, stay12: 2).

## Download failures

- **stay03 (2-_rxxKxseU) — FAILED.** Android client serves format 18 with a bogus
  total size: `--list-formats` says ≈49.88 MiB but the server delivers only
  278.91 KiB and reports 100%; yt-dlp warns "Some android client https formats have
  been skipped as they are missing a URL. YouTube may have enabled the SABR-only
  streaming experiment for the current session." The 285,599-byte file is truncated:
  ffprobe reads the 657 s duration from metadata but ffmpeg errors
  (`stream 0, offset 0x45cff: partial file`, "Cannot determine format of input")
  and extracts 0 frames. Retried 3× (android format 18 with retries; iOS client —
  "Requested format is not available"; web client — bot-blocked). Later retries hit
  HTTP 429 Too Many Requests. No usable file; truncated copy deleted.
- **stay11 (_XFGgiQnoY0) — FAILED, same cause.** Android format 18 delivers only
  48.43 KiB for a 2:00 video; ffmpeg extracts 0 frames ("partial file"). Web client
  bot-blocked. No usable file; truncated copy deleted.
- Both would need browser cookies / a logged-in session to recover — out of scope
  for this worker (no live browser access).

## Clips

Paths are under `attempts-youtube/clips/`. "Start posture" = the dog's posture at
the start of the window. Times are seconds into the source video.

### stay01 — Diamond Dog Training, Nicky (whippet-type, indoor, white backdrop)
- `clips/stay01_attempt01.mp4` — 355–370 s (15 s). Start posture: sitting. Sit-stay
  for time; trainer standing close, hand near dog, dog holds sit on mat.
- `clips/stay01_attempt02.mp4` — 425–440 s (15 s). Start posture: lying down.
  Down-stay for distance; trainer ~2 m away, dog holds the down (stands just after
  440 s — outside the clip).
- `clips/stay01_attempt03.mp4` — 455–470 s (15 s). Start posture: sitting. Sit-stay
  for distance; trainer steps back from the dog, dog holds sit on mat.

### stay02 — Zak George, chocolate Lab puppy (backyard)
- `clips/stay02_attempt01.mp4` — 300–307 s (7 s). Start posture: sitting. Trainer
  walks away from the sitting dog (distance). Cut short to avoid the drone shot
  that starts ~308 s.
- `clips/stay02_attempt02.mp4` — 339–348 s (9 s). Start posture: sitting. Dog sits
  at distance while trainer gestures, then stands up ~345 s (hold-then-stand inside
  the clip). Starts after the close-up cutaway to avoid a non-whole-dog shot.
- `clips/stay02_attempt03.mp4` — 503–518 s (15 s). Start posture: sitting.
  Troubleshooting segment; dog holds sit while trainer moves around at distance.
- `clips/stay02_attempt04.mp4` — 533–545 s (12 s). Start posture: sitting. Trainer
  runs past the sitting dog (distraction); dog stays seated.

### stay04 — Kikopup, release-cue-first (two dogs in the video; each clip is one dog)
- `clips/stay04_attempt01.mp4` — 228–243 s (15 s). Start posture: sitting. Small
  brown/white dog indoors; trainer sitting close, hand signals, dog holds sit.
- `clips/stay04_attempt02.mp4` — 650–665 s (15 s). Start posture: lying down. White
  dog outdoors on grass; trainer standing ~1–2 m away, dog holds the down.
- `clips/stay04_attempt03.mp4` — 700–712 s (12 s). Start posture: lying down. Same
  white dog outdoors; trainer bends to reward the lying dog.
- `clips/stay04_attempt04.mp4` — 820–835 s (15 s). Start posture: lying down. Same
  white dog outdoors; trainer standing nearby, dog holds the down.

### stay05 — Kikopup, border collie (outdoors, lawn)
- `clips/stay05_attempt01.mp4` — 218–233 s (15 s). Start posture: sitting. "Step 5
  proof the release cue"; dog holds sit ~3 m from trainer.
- `clips/stay05_attempt02.mp4` — 333–348 s (15 s). Start posture: sitting. Trainer
  shows/throws a frisbee (distraction) while the dog holds sit.
- `clips/stay05_attempt03.mp4` — 373–388 s (15 s). Start posture: sitting. Dog
  holds sit while trainer walks around at distance.

### stay06 — McCann, border collie (indoor training room, on leash, on a mat)
- `clips/stay06_attempt01.mp4` — 442–457 s (15 s). Start posture: sitting. "Now It's
  Time To STAY!"; dog holds sit on mat while trainer steps away and back.
- `clips/stay06_attempt02.mp4` — 475–490 s (15 s). Start posture: sitting. Dog holds
  sit on mat, trainer standing ~1.5 m away.
- `clips/stay06_attempt03.mp4` — 705–720 s (15 s). Start posture: sitting. "We're
  Going The Distance!"; dog holds sit on mat, trainer at distance holding the leash.

### stay07 — Deaf Dogs Rock / Savvy Dog Training, Sydney (blue heeler, indoors)
- FLAG: cue is SIGNED (ASL), not audible — the dog is deaf. A cat also wanders
  through some frames. Trainer is a woman signing with both hands.
- `clips/stay07_attempt01.mp4` — 123–138 s (15 s). Start posture: sitting (seen from
  behind). Dog holds sit facing the trainer ~2 m away.
- `clips/stay07_attempt02.mp4` — 198–213 s (15 s). Start posture: sitting. Distance
  rep; trainer walks away to ~3 m, dog holds sit (stands just after 213 s — outside
  the clip).
- `clips/stay07_attempt03.mp4` — 153–168 s (15 s). Start posture: sitting. Trainer
  kneeling close, signing; dog holds sit.

### stay08 — Courageous Canines, shelter dog Bran (fenced yard, wide shots, dog small but whole)
- `clips/stay08_attempt01.mp4` — 232–244 s (12 s). Start posture: sitting. Dog sits
  near the trainer after approaching.
- `clips/stay08_attempt02.mp4` — 283–295 s (12 s). Start posture: sitting. Dog sits
  near the trainer.
- `clips/stay08_attempt03.mp4` — 500–515 s (15 s). Start posture: sitting. Dog holds
  sit ~4 m from the trainer.
- `clips/stay08_attempt04.mp4` — 548–560 s (12 s). Start posture: sitting. Dog holds
  sit at distance from the trainer.

### stay09 — PetCoach SG, Gretel (23 s vertical Short; captions overlaid at the bottom, dog unobscured)
- `clips/stay09_attempt01.mp4` — 0–8 s (8 s). Start posture: sitting. Merle dog
  sits while the trainer steps back; "IN POSITION" caption at the bottom from ~5 s.
- `clips/stay09_attempt02.mp4` — 13–19 s (6 s). Start posture: lying down. Dog lies
  on a bench while the trainer walks away; "ALL SKILLS" caption at the bottom.

### stay10 — Top Dog Tips, two chocolate Labs (backyard)
- NOTE: two dogs appear in most of the video. Clips below use segments where only
  one dog is in frame; the second dog is out of frame for the whole clip.
- `clips/stay10_attempt01.mp4` — 230–242 s (12 s). Start posture: sitting. One dog
  holds sit near the trainer (ends before the dog lies down ~243 s).
- `clips/stay10_attempt02.mp4` — 253–267 s (14 s). Start posture: sitting. One dog
  holds sit, trainer ~2 m away.

### stay12 — Howcast, puppy Darwin (small brown curly puppy, white studio)
- `clips/stay12_attempt01.mp4` — 24–33 s (9 s). Start posture: lying down. Puppy
  holds the down, trainer standing ~1 m away on a red leash. Cut before the
  close-up at ~35 s.
- `clips/stay12_attempt02.mp4` — 63–70 s (7 s). Start posture: sitting. Puppy sits,
  then stands/walks ~70 s (hold-then-stand inside the clip). Per the brief, the
  puppy sometimes slips into a down on the slippery floor — position changes are
  visible in this video; labeling stage to judge.

## Dropped / not-cut windows (and why)

- stay01 500–530 s: dog standing beside the trainer throughout — no stay hold.
- stay02 close-ups (t≈105, 155, 335, 380, 430, 530 s): dog's face/body fills the
  frame, dog not whole — dropped.
- stay02 drone/aerial shots (t≈310–315, 555 s): dog tiny/far, not usable — dropped.
- stay02 385–395 s: dog alternates sit/stand between 5 s samples, outcome unclear — dropped.
- stay04 title/text cards (t≈425, 475–480, 600–645, 800–815 s and others): no dog — dropped.
- stay04 430–442 s: dog changes posture lying→sitting mid-window, ambiguous transition — not cut.
- stay04 850–895 s indoor frisbee segment: two dogs in frame plus choppy cuts — dropped.
- stay05 200–210 s: window straddles the "Step 5" title card; dog also stands ~205 s — not cut.
- stay06 "Sit At Your Side" (t≈100–195 s): trainer adjacent holding the leash, no
  stay cue or distance — not a stay attempt, not cut.
- stay06 black-Lab close-ups (t≈430–435 s): different dog, close-up, not whole — dropped.
- stay07 25–60 s: dog only partly in frame (ears/head at the bottom edge) — dropped.
- stay07 225–255 s: dog standing next to the trainer, no hold — dropped.
- stay08 close-ups (t≈245–255 s): dog not whole — dropped.
- stay09 20–23 s: outro card, dog tiny in the distance — dropped.
- stay10 most of 0–200 s: both dogs in frame, ambiguous which dog is the attempt —
  only single-dog windows cut.
- stay12 close-ups (t≈10, 35, 50, 60, 80, 90 s): dog fills frame / partial — windows
  chosen to avoid them.
- stay12 95–99 s: puppy sitting alone, trainer out of frame, cue not observable — dropped.
- stay03, stay11: no clips — downloads failed (see above).

## QC notes

- All 30 clips: ffprobe duration matches the target within 0.25 s; mid-frame of
  every clip visually checked (dog present, whole, in the expected posture;
  `images/clip_check/` holds the 30 mid-frames).
- Contact-sheet quirk: ffmpeg `tile` emitted only partial sheets for the clip QC
  montages, so the last 10 clips were checked via an xstack sheet and the first
  clips via individual mid-frames — all 30 confirmed visually in the end.
- Preview frames: `images/preview_stayNN/f_*.jpg` (1 per 5 s) for stay01, 02, 04–10,
  12. stay03/stay11 have none (no decodable source). stay09 has 5 frames.
- Other files in `raw_videos/` (`sit*`, `down*`, incl. `sit01.mp4`) and `clips/`
  (`sit07_attempt*.mp4`) belong to the parallel SIT/DOWN stages — not touched.
