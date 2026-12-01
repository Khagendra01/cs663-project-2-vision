# SCREENING_LOG — DOWN attempts (YouTube) — CS663 Project 2 attempt dataset

Screened 2026-11-30. Method: each source downloaded at <=720p, preview frames
extracted every 5 s (640 px wide), viewed as timestamped contact sheets
(frame fK = K*5 s into the video). Windows chosen so the clip starts just
before the trainer's down cue/lure and ends a few seconds after the dog is
fully down (or clearly fails). Clips 10-15 s, one continuous command->response.
No posture labels or verdicts assigned here — labeling is a later stage.
"Partial" / "failed" notes below describe only what was visible in the frames,
for the labeler to judge.

Download note: plain yt-dlp was bot-blocked on 5 of 6 videos ("Sign in to
confirm you're not a bot"). All 6 were recovered with
`--extractor-args "youtube:player_client=android"`; down05 downloaded on the
plain attempt. No downloads failed in the end.

## Sources

| ID | URL | Duration | Downloaded file | Attempts cut |
|----|-----|----------|-----------------|--------------|
| down01 | https://www.youtube.com/watch?v=hY3hnV9RPX0 | 424.3 s (7:04) | raw_videos/down01.mp4 (22.8 MB) | 10 |
| down02 | https://www.youtube.com/watch?v=ugNWDPwSxyk | 878.2 s (14:38) | raw_videos/down02.mp4 (36.9 MB) | 17 |
| down03 | https://www.youtube.com/watch?v=dvha29ZZiMA | 625.9 s (10:26) | raw_videos/down03.mp4 (45.6 MB) | 12 |
| down04 | https://www.youtube.com/watch?v=KI10cPj7kYA | 158.5 s (2:38) | raw_videos/down04.mp4 (10.2 MB) | 2 |
| down05 | https://www.youtube.com/watch?v=c9wN8p1Huyk | 227.0 s (3:47) | raw_videos/down05.mkv (25.4 MB) | 1 |
| down06 | https://www.youtube.com/watch?v=qq6QcLD7FAU | 1248.1 s (20:48) | raw_videos/down06.mp4 (49.6 MB) | 7 |
| **Total** | | | | **49** |

down01: GSP puppy, unedited shaping session. Repeated lure reps; early reps are
partial downs (front elbows to floor, rear up) — cut anyway, labeler judges.
down02: McCann Dogs, Minnie. Dog is small in frame in wide shots but whole.
Chapters covered: first taught downs ~01:16, down-stay mistake ~02:02,
body position ~05:16, distractions ~05:45, correcting a broken down-stay
~06:04, proofing ~10:20.
down03: Zak George, puppy Inertia. Down section from ~04:19; hand signals
~05:13; phasing treats ~05:37.
down04: Howcast, dog Jack. Heavily edited (wide<->close-up cuts); only 2
windows survived the no-cuts-inside rule.
down05: Battersea, three approaches. Only 1 clean continuous attempt; the other
approaches are broken up by talking-head cutaways or the dog is cropped/obscured.
down06: Reliable Down Stay, mat-based, chocolate Lab. Mostly a down-STAY hold
(the dog lies on the mat for minutes at a time); only 7 genuine sit->down
transitions in 20:48.

## Clips

Format: `clips/<file>` — source start-end (s), what was seen in the frames.

### down01 (GSP puppy shaping session)
- down01_attempt01.mp4 — 0-14 — lure hand low at 0 s, dog lowers head, front elbows to floor by 10 s (partial down), reset to sit by 15 s.
- down01_attempt02.mp4 — 38-52 — dog re-enters frame, follows lure down, front legs extended flat by 45 s (partial), still head-down at 50 s.
- down01_attempt03.mp4 — 63-77 — lure at 65 s, dog sits at 70 s, then head down and front lowering at 75 s (messy/partial rep).
- down01_attempt04.mp4 — 117-132 — lure at ~110-120 s, partial down at 120-125 s, FULLY DOWN lying flat at 130 s.
- down01_attempt05.mp4 — 138-152 — lure/head-down at 140 s, FULLY DOWN at 145 s, holding down at 150 s.
- down01_attempt06.mp4 — 196-210 — head down to lure at 195 s, front elbows to floor at 200 s (partial), standing/moving by 205 s.
- down01_attempt07.mp4 — 228-240 — head down at 230 s, front lowering, partial down at 235 s, moving off by 240 s.
- down01_attempt08.mp4 — 248-258 — head down at 250 s, front lowering at 255 s (partial in progress; dog leaves frame at 260 s, clip ends first).
- down01_attempt09.mp4 — 283-295 — lure at 285 s, FULLY DOWN lying flat at 290 s.
- down01_attempt10.mp4 — 403-418 — lure at 405 s, head down 410 s, front lowering 415 s (partial in progress).

### down02 (McCann Dogs, Minnie)
- down02_attempt01.mp4 — 58-73 — lure at 60 s, dog sitting, lowers front at 70 s (partial; sits again after).
- down02_attempt02.mp4 — 88-100 — dog sitting at 90 s, DOWN lying at 95 s.
- down02_attempt03.mp4 — 108-118 — dog sitting at 110 s, DOWN at 115 s.
- down02_attempt04.mp4 — 128-139 — trainer bends to standing dog at 130 s, dog going down at 135 s (released/walking by 140 s).
- down02_attempt05.mp4 — 173-183 — dog going down at 175 s, DOWN lying at 180 s.
- down02_attempt06.mp4 — 203-217 — "correcting a broken down": sitting at 205 s, DOWN lying at 215 s.
- down02_attempt07.mp4 — 263-276 — sitting at 265-270 s, jumps up at trainer at 275 s (failed rep; lure visible).
- down02_attempt08.mp4 — 393-405 — sitting close-up at 395 s, DOWN lying close-up at 400 s.
- down02_attempt09.mp4 — 458-473 — sitting at 460 s, standing at 465 s, lowering at 470 s, sitting again at 475 s (partial/failed).
- down02_attempt10.mp4 — 508-522 — sitting at 510 s, going down at 515 s, DOWN at 520 s.
- down02_attempt11.mp4 — 548-563 — lure at 550 s, dog lowering at 560 s, outcome unclear at 563 s (partial).
- down02_attempt12.mp4 — 593-608 — sitting at 595 s, DOWN at 600-605 s.
- down02_attempt13.mp4 — 628-642 — standing dog at 630 s, going down at 635 s, DOWN at 640 s.
- down02_attempt14.mp4 — 673-688 — lure at 675 s, dog lowering at 680 s, sitting again at 685 s (partial/failed).
- down02_attempt15.mp4 — 773-783 — dog standing at 775 s, DOWN at 780 s.
- down02_attempt16.mp4 — 798-812 — sitting/lure at 800 s, lowering at 805 s, DOWN at 810 s.
- down02_attempt17.mp4 — 818-832 — lure at 820 s, lowering at 825 s, sitting again at 830 s (partial/failed).

### down03 (Zak George, Inertia)
- down03_attempt01.mp4 — 103-113 — sitting at 105 s, DOWN lying at 110 s.
- down03_attempt02.mp4 — 123-133 — sitting at 125 s, DOWN at 130 s.
- down03_attempt03.mp4 — 153-163 — sitting at 155 s (hand signal), DOWN at 160 s.
- down03_attempt04.mp4 — 233-243 — sitting at 235 s, DOWN at 240 s.
- down03_attempt05.mp4 — 243-253 — sitting at 245 s, DOWN at 250 s.
- down03_attempt06.mp4 — 298-310 — sitting at 300 s, DOWN at 305 s, holding at 310 s.
- down03_attempt07.mp4 — 343-358 — hand signal at 345-350 s, puppy sits then stands, no down by 355 s (failed hand-signal rep).
- down03_attempt08.mp4 — 383-393 — sitting at 385 s, DOWN at 390 s.
- down03_attempt09.mp4 — 408-418 — sitting at 410 s, hand signal, puppy walks away at 415 s (failed rep).
- down03_attempt10.mp4 — 418-428 — walking at 420 s, DOWN at 425 s.
- down03_attempt11.mp4 — 508-518 — standing at 510 s, DOWN at 515 s.
- down03_attempt12.mp4 — 528-543 — lure at 530 s, standing at 535 s, sitting at 540 s, no down (failed rep).

### down04 (Howcast, Jack)
- down04_attempt01.mp4 — 43-53 — sitting/lure at 45 s, DOWN lying at 50 s (same wide shot throughout).
- down04_attempt02.mp4 — 58-68 — lure at 60 s, dog stays sitting at 65 s (failed rep; clip ends before the wide->close-up cut at 70 s).

### down05 (Battersea, spaniel)
- down05_attempt01.mp4 — 43-53 — sitting on mat at 45 s, DOWN lying on mat at 50 s (same wide shot throughout).

### down06 (Reliable Down Stay, chocolate Lab on mat)
- down06_attempt01.mp4 — 213-223 — sitting at 215 s, DOWN at 220 s (trainer bending with lure).
- down06_attempt02.mp4 — 318-328 — sitting at 320 s, trainer lure, DOWN at 325 s.
- down06_attempt03.mp4 — 408-418 — dog standing on mat at 410 s, trainer bends, DOWN at 415 s.
- down06_attempt04.mp4 — 528-538 — trainer crouches/lures at 530 s, dog re-downs at 535 s.
- down06_attempt05.mp4 — 918-928 — dog standing on mat at 920 s, trainer bending, DOWN at 925 s.
- down06_attempt06.mp4 — 1058-1068 — dog standing at 1060 s, DOWN at 1065 s.
- down06_attempt07.mp4 — 1068-1078 — dog standing again at 1070 s, DOWN at 1075 s.

## Dropped windows (with reasons)

- down01 ~35 s (f7), ~100 s (f20), ~185-195 s (f37-f38), ~260 s (f52), ~305-315 s (f61-f62), ~340-385 s (f68-f77): dog off-frame / too far away to judge — no usable attempt.
- down01 ~300-320 s (f60-f64): dog very close to camera, partly cropped while lowering — not whole in frame.
- down02 ~75-85 s (f15-f16): "THE STEPS" graphic covers half the frame, dog partly hidden.
- down02 ~223-252 s (f45-f50): sit->down spans a wide-to-close-up camera cut mid-attempt; cue not cleanly observable in the down shot.
- down02 ~358-372 s (f72-f74): sit->down spans a wide-to-close-up camera cut.
- down02 ~440-458 s (f88-f91): sit->down spans a camera cut; lure not observable in the close-up down shot.
- down02 ~480-510 s (f96-f102): down follows B&W flashback insets — not a continuous attempt.
- down03 ~140-150 s (f28-f29): close-up, puppy's body cropped — not whole in frame.
- down03 ~445-475 s (f89-f94): sit->down spans a wide-to-close-up camera cut.
- down03 ~545-550 s (f109-f110): down visible only in close-up, cue not observable.
- down04 ~28-38 s (f6-f7): lure->down spans a wide-to-close-up camera cut.
- down04 ~83-93 s (f17-f18): hand signal->down spans a wide-to-close-up camera cut.
- down04 ~113-120 s (f21-f23): contradictory close-up/wide shots of the same seconds (edit), outcome unclear.
- down04 ~140-150 s (f28-f29): dog lying at trainer's feet but cropped at frame bottom — not whole in frame.
- down05 ~75-95 s (f15-f18): down happens during talking-head cutaways — cue/response not continuous.
- down05 ~160-200 s (f32-f39): "leg-bridge" approach; dog obscured by trainer's legs / not whole in frame, cue not observable.
- down05 ~205-215 s (f41-f42): dog standing/jumping on mat, no down follows.
- down06 ~0-200 s: dog already lying on mat (down-stay hold) or only partly in frame (head/ears at bottom edge) — no sit->down transition.
- down06 ~400-900 s except the two cut windows: dog holding down on mat while trainer talks — no new transition (down-stay, not an attempt).
- down06 ~1068 s note: attempts 06 and 07 are back-to-back re-downs 10 s apart; kept separate because each is one cue->response.

## Files
- Raw videos: `raw_videos/down01.mp4`, `down02.mp4`, `down03.mp4`, `down04.mp4`, `down05.mkv`, `down06.mp4`
- Preview frames: `images/preview_downNN/f_NNNN.jpg` (1 frame / 5 s, 640 px wide)
- Contact sheets used for screening: `images/sheets/sheet_downNN_MM.jpg` (frame fK = K*5 s)
- Clips: `clips/downNN_attemptMM.mp4` (49 total; h264 + AAC, frame-accurate re-encode)
- Cut script: `cut_down.sh`
- Videos down07-down12 NOT downloaded (time; top 6 yielded 49 clips).
