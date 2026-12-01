#!/usr/bin/env python3
"""Build the Final Presentation slide deck for CS663 Project 2 (Group 5).

Output: docs/CS663_Project2_Final_Presentation_Group5.pdf (landscape
letter) and docs/CS663_Project2_Speaker_Notes_Group5.md (the script for
each slide, with timings). The presentation slot is 10 minutes including
questions, so the deck is nine slides and about 6.5 minutes of talk. It
follows the course outline (Problem, Users, Architecture, Models, Data,
Training/Fine-Tuning, Mobile Application, Evaluation, Results, Failures,
Lessons Learned), with neighbouring steps sharing a slide, then
contributions. The full detail is in the results report. Plain student
voice, no em dashes.

Style: white pages, black Times New Roman text, no header bar, footer or
page numbers. Each slide has a small section label, a large title and a
rule; bullet text is sized to fill the space it has.

Where the numbers come from:
- Model A: model-a/metrics.md and metrics.json (v4 test, 235 images).
- Model B: gemini-finetune/results/v4-eval-2026-11-30/ (deployed v2) and
  gemini-finetune/results/tuned-results.md (earlier v1, dataset v3).
- Data: gemini-finetune/real-data-v4/provenance.json.
- Video pipeline, full system and on-device timing: docs/build_report.py
  sections 10.2-10.5. Every on-device number is from the Android emulator.

The architecture figure is the same drawing as Figure 1 of the report
(arch_diagram() in docs/build_report.py), so the two never drift apart.

Run from the docs folder (needs reportlab and pillow, and the macOS
Times New Roman fonts that build_report.py registers):
    python build_deck.py
"""
import sys
from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

DOCS = Path(__file__).resolve().parent
VISION = DOCS.parent
OUT = DOCS / "CS663_Project2_Final_Presentation_Group5.pdf"
NOTES = DOCS / "CS663_Project2_Speaker_Notes_Group5.md"
FIG_APP = DOCS / "figures" / "app"

sys.path.insert(0, str(DOCS))
import build_report  # noqa: E402  (registers Times New Roman; arch_diagram() is used)

W, H = landscape(letter)  # 792 x 612 pt
INK = colors.black

ROMAN = "TNR"
BOLD = "TNR-B"
ITALIC = "TNR-I"

MARGIN = 60
MAXW = W - 2 * MARGIN
KICKER_Y = H - 50      # small section label
TITLE_Y = H - 88       # slide title baseline
RULE_Y = H - 104       # rule under the title
TOP = H - 140          # first content baseline
FLOOR = 44             # lowest y any content may reach (no footer below it)
LEAD = 1.32            # line height as a multiple of the font size


def wrap(text, font, size, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if stringWidth(trial, font, size) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def check_floor(y, floor, title):
    if y < floor:
        raise SystemExit(f"slide '{title}' overflows: content reaches y={y:.0f}, limit {floor:.0f}")


def spaced(c, x, y, text, font, size, space):
    # Character spacing is part of the PDF graphics state, so it is set
    # inside saveState/restoreState or it would leak into every later line.
    c.saveState()
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setCharSpace(space)
    t.textLine(text)
    c.drawText(t)
    c.restoreState()


def header(c, s):
    """Section label, title and a full-width rule. No bar, no colour."""
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    num, name = s["section"]
    spaced(c, MARGIN, KICKER_Y, f"{num:02d}   {name.upper()}", ROMAN, 12.5, 1.6)
    c.setFont(BOLD, 30)
    c.drawString(MARGIN, TITLE_Y, s["title"])
    c.setLineWidth(1.2)
    c.line(MARGIN, RULE_Y, W - MARGIN, RULE_Y)


def bullet_height(items, width, size, gap):
    lead = size * LEAD
    h = 0
    for b in items:
        h += len(wrap(b, ROMAN, size, width - size * 1.3)) * lead + gap
    return h - gap


def fit_size(items, width, avail, max_size, min_size=12):
    """Largest size (in 0.5 pt steps) at which the bullets fit in avail points."""
    size = max_size
    while size > min_size and bullet_height(items, width, size, size * 0.6) > avail:
        size -= 0.5
    return size


def bullets(c, items, x, y, width, size, gap=None, lead=None):
    """Draw bullets from baseline y down. Returns the y below the last line."""
    lead = lead or size * LEAD
    gap = size * 0.6 if gap is None else gap
    c.setFont(ROMAN, size)
    c.setFillColor(INK)
    sq = size * 0.26
    for b in items:
        lines = wrap(b, ROMAN, size, width - size * 1.3)
        c.rect(x + 1, y + size * 0.30, sq, sq, stroke=0, fill=1)
        for line in lines:
            c.drawString(x + size * 1.3, y, line)
            y -= lead
        y -= gap
    return y + gap + lead - size  # bottom of the last line's descenders, roughly


def subhead(c, text, x, y, size=16):
    c.setFont(BOLD, size)
    c.setFillColor(INK)
    c.drawString(x, y, text)


def picture(c, path, x, y, w=None, h=None, border=True):
    """Draw an image with its bottom-left at (x, y), keeping its aspect."""
    im = ImageReader(str(path))
    iw, ih = im.getSize()
    if w is None:
        w = h * iw / ih
    if h is None:
        h = w * ih / iw
    c.drawImage(im, x, y, w, h)
    if border:
        c.setStrokeColor(INK)
        c.setLineWidth(0.6)
        c.rect(x, y, w, h, stroke=1, fill=0)
    return w, h


def caption(c, text, x, y, width, size=11, centred=False):
    c.setFont(ITALIC, size)
    c.setFillColor(INK)
    for line in wrap(text, ITALIC, size, width):
        if centred:
            c.drawCentredString(x + width / 2, y, line)
        else:
            c.drawString(x, y, line)
        y -= size + 3
    return y


# ----------------------------------------------------------------------------- slide kinds
def title_slide(c, s):
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    x = MARGIN + 30
    spaced(c, x, H - 150, "CS663 COMPUTER VISION   PROJECT 2   GROUP 5", ROMAN, 12, 2)
    c.setFont(BOLD, 56)
    c.drawString(x, H - 230, "Dog Training Assistant")
    c.setLineWidth(1.5)
    c.line(x, H - 256, W - MARGIN - 30, H - 256)
    c.setFont(ITALIC, 22)
    c.drawString(x, H - 300, "The app watches a dog through the phone camera and judges")
    c.drawString(x, H - 328, "whether it holds a commanded posture.")
    c.setFont(ROMAN, 18)
    c.drawString(x, 150, "Arnav Verma and Khagendra Khatri")
    c.drawString(x, 124, "Final presentation, December 1, 2026")


def bullet_slide(c, s):
    header(c, s)
    items, avail = s["bullets"], TOP - FLOOR - 20
    size = fit_size(items, MAXW, avail, s.get("max_size", 24))
    # Spread any space left over into the gaps between bullets, up to about
    # one line each, so short lists do not leave the bottom of the slide bare.
    spare = avail - bullet_height(items, MAXW, size, size * 0.6)
    gap = size * 0.6 + min(spare / max(1, len(items) - 1), size * 0.75)
    y = bullets(c, items, MARGIN, TOP, MAXW, size, gap=gap)
    check_floor(y, FLOOR, s["title"])


def table_slide(c, s):
    header(c, s)
    colw = s["colw"]
    tw = sum(colw)
    size = s.get("size", 14)
    lead = size * 1.3
    x0, y = MARGIN, TOP
    c.setStrokeColor(INK)
    c.setFont(BOLD, size)
    x = x0
    for h, w in zip(s["headers"], colw):
        c.drawString(x + 4, y, h)
        x += w
    y -= 9
    c.setLineWidth(0.8)
    c.line(x0, y, x0 + tw, y)
    for ri, row in enumerate(s["rows"]):
        y -= lead + s.get("pad", 5)
        cells = []
        for ci, (cell, w) in enumerate(zip(row, colw)):
            font = BOLD if (ci == 0 and s.get("bold_first")) else ROMAN
            cells.append((font, wrap(cell, font, size, w - 12)))
        nlines = max(len(lines) for _, lines in cells)
        x = x0
        for (font, lines), w in zip(cells, colw):
            c.setFont(font, size)
            for li, line in enumerate(lines):
                c.drawString(x + 4, y - li * lead, line)
            x += w
        y -= (nlines - 1) * lead + s.get("pad", 5) + 6
        last = ri == len(s["rows"]) - 1
        c.setLineWidth(1.2 if last else 0.3)
        c.line(x0, y, x0 + tw, y)
    if s.get("note"):
        y = caption(c, s["note"], x0, y - 26, tw, size=14)
    if s.get("closing"):
        c.setFont(BOLD, 30)
        c.drawString(x0, FLOOR + 30, s["closing"])
    check_floor(y, FLOOR, s["title"])


def _box(c, x, y, w, h, title, lines, tsize=16, lsize=13, lw=1.0):
    c.setLineWidth(lw)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=0)
    cy = y + h - 24
    c.setFont(BOLD, tsize)
    c.drawCentredString(x + w / 2, cy, title)
    c.setFont(ROMAN, lsize)
    for i, ln in enumerate(lines):
        if ln:
            c.drawCentredString(x + w / 2, cy - 21 - i * (lsize + 3.5), ln)


def _arrow(c, pts, dashed=False):
    import math
    c.setLineWidth(1.3)
    if dashed:
        c.setDash(5, 3)
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0)
    c.setDash()
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    L, Wd = 9, 4.2
    b1 = (x2 - L * math.cos(a) + Wd * math.sin(a), y2 - L * math.sin(a) - Wd * math.cos(a))
    b2 = (x2 - L * math.cos(a) - Wd * math.sin(a), y2 - L * math.sin(a) + Wd * math.cos(a))
    h = c.beginPath()
    h.moveTo(x2, y2)
    h.lineTo(*b1)
    h.lineTo(*b2)
    h.close()
    c.drawPath(h, stroke=0, fill=1)


def _lane(c, x, y, w, h, label):
    c.setLineWidth(0.8)
    c.setDash(4, 3)
    c.roundRect(x, y, w, h, 8, stroke=1, fill=0)
    c.setDash()
    spaced(c, x + 12, y + h - 18, label, BOLD, 11.5, 1.2)


def architecture_slide(c, s):
    """A simplified, slide-sized version of Figure 1 of the report.

    The report's figure carries more detail than can be read when projected,
    so the slide keeps the same boxes and arrows with shorter text."""
    header(c, s)
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    lane_r = 606
    # Phone lane and its four boxes.
    _lane(c, MARGIN, 318, lane_r - MARGIN, 172, "PHONE   (ON DEVICE, WORKS OFFLINE)")
    bw, bh, by = 118, 118, 334
    xs = [72, 207, 342, 477]
    phone = [("Camera", ["CameraX frames", "made upright", "up to ~5 fps"]),
             ("Model C", ["EfficientDet-Lite0", "is there a dog,", "and where?"]),
             ("Model A", ["MobileNetV3Small", "trained by us", "posture per frame"]),
             ("State machine", ["READY gate + timer", "gives the verdict", "on the phone"])]
    for x, (t, ls) in zip(xs, phone):
        _box(c, x, by, bw, bh, t, ls)
    for i in range(3):
        _arrow(c, [(xs[i] + bw, by + bh / 2), (xs[i + 1], by + bh / 2)])
    # Result card spanning both lanes on the right.
    card_x, card_w = 626, W - MARGIN - 626
    _box(c, card_x, 78, card_w, 412, "Result card",
         ["", "verdict + time", "spoken cue", "+ vibration", "", "Model B check:", "VERIFIED /",
          "DISPUTED /", "PARTLY /", "NOT CHECKED", "", "coaching tip", "", "CSV + JSON log"], tsize=15, lsize=12.5)
    _arrow(c, [(xs[3] + bw, by + bh - 30), (card_x, by + bh - 30)])
    # Cloud lane and its three boxes: the offline v3 evaluation path, the live
    # Model B check, and base Gemini.
    _lane(c, MARGIN, 78, lane_r - MARGIN, 222, "CLOUD")
    v3_x, v3_w, mb_x, mb_w, gb_x, gb_w, cb_y, cb_h = 72, 158, 246, 164, 426, 164, 108, 118
    _box(c, v3_x, cb_y, v3_w, cb_h, "Model B v3",
         ["video-trained", "attempt frames in,", "verdict out", "offline eval: 13/15", "tie: live keeps v2"])
    _box(c, mb_x, cb_y, mb_w, cb_h, "Model B", ["fine-tuned", "gemini-3.5-flash", "checks the verdict"])
    _box(c, gb_x, cb_y, gb_w, cb_h, "Base Gemini", ["gemini-3-flash", "-preview", "writes a coaching tip"])
    # Offline evaluation path: recorded attempt frames to the video-trained v3.
    _arrow(c, [(130, by), (130, cb_y + cb_h)], dashed=True)
    c.setFont(ROMAN, 12)
    c.drawString(138, 244, "attempt frames")
    c.drawString(138, 230, "offline eval")
    # State machine -> Model B (2-3 decisive frames) and -> base Gemini.
    _arrow(c, [(500, by), (500, 310), (328, 310), (328, cb_y + cb_h)])
    c.setFont(ROMAN, 12)
    c.drawString(340, 274, "2-3 decisive frames")
    c.drawString(340, 260, "after the verdict")
    _arrow(c, [(572, by), (572, cb_y + cb_h)])
    c.drawRightString(566, 244, "verdict +")
    c.drawRightString(566, 230, "timeline")
    _arrow(c, [(mb_x + mb_w, cb_y + 60), (gb_x, cb_y + 60)])
    _arrow(c, [(gb_x + gb_w, cb_y + 30), (card_x, cb_y + 30)])
    _arrow(c, [(328, cb_y), (328, 92), (card_x, 92)])
    # READY tie-break: one Model C crop to Model B when Model A is unsure.
    _arrow(c, [(238, by), (238, cb_y + 30), (mb_x, cb_y + 30)], dashed=True)
    c.setFont(ROMAN, 12)
    for i, ln in enumerate(["Cloud Run", "service; models", "on Vertex AI."]):
        c.drawString(145, 288 - i * 14.5, ln)
    yb = caption(c, s["caption"], MARGIN, 68, MAXW, size=11.5, centred=True)
    check_floor(yb, FLOOR - 6, s["title"])


def app_slide(c, s):
    header(c, s)
    shots = s["shots"]
    cap_h = 52
    top = RULE_Y - 18
    img_h = top - FLOOR - cap_h
    img_w = img_h * 720 / 1606
    gap = 16
    block_w = len(shots) * img_w + (len(shots) - 1) * gap
    x = W - MARGIN - block_w
    text_w = x - MARGIN - 28
    y_img = top - img_h
    for fname, cap in shots:
        picture(c, FIG_APP / fname, x, y_img, w=img_w, h=img_h)
        yb = caption(c, cap, x - 6, y_img - 18, img_w + 12, size=12, centred=True)
        check_floor(yb, FLOOR - 8, s["title"] + " (caption)")
        x += img_w + gap
    items = s["bullets"]
    note = s.get("note")
    note_h = (len(wrap(note, ITALIC, 12.5, text_w)) * 15.5 + 24) if note else 0
    size = fit_size(items, text_w, TOP - FLOOR - note_h, 17, 11)
    y = bullets(c, items, MARGIN, TOP, text_w, size)
    if note:
        y = caption(c, note, MARGIN, y - 26, text_w, size=12.5)
    check_floor(y, FLOOR, s["title"])


def columns_slide(c, s):
    """Two columns, each a bold subhead over bullets, at one shared size."""
    header(c, s)
    gap = 40
    colw = (MAXW - gap) / 2
    avail = TOP - 30 - FLOOR - 10
    size = min(fit_size(items, colw, avail, 21) for _, items in s["cols"])
    lows = []
    for k, (head, items) in enumerate(s["cols"]):
        x = MARGIN + k * (colw + gap)
        subhead(c, head, x, TOP, size=19)
        y = bullets(c, items, x, TOP - 34, colw, size, gap=size * 0.9)
        check_floor(y, FLOOR, f"{s['title']} ({head})")
        lows.append(y)
    c.setLineWidth(0.4)
    c.line(MARGIN + colw + gap / 2, TOP + 14, MARGIN + colw + gap / 2, min(lows) - 4)


KINDS = {"columns": columns_slide, "title": title_slide, "bullets": bullet_slide, "table": table_slide,
         "architecture": architecture_slide, "app": app_slide,
         "contrib": table_slide}

# ----------------------------------------------------------------------------- content
# Nine slides for a 10-minute slot that includes questions. "time" is the
# target speaking time in seconds; the build fails if the total passes 7
# minutes, which leaves about 3 minutes for questions.
SLIDES = [
    {"kind": "title", "time": 10,
     "say": "Hi, we are Group 5, Arnav and Khagendra. Our project is the Dog Training Assistant."},

    # Problem and users
    {"kind": "bullets", "section": (1, "Problem and users"), "title": "Problem and users", "time": 45,
     "bullets": [
         "Owners and amateur trainers find it hard to see the moment a dog breaks a Sit, Down or Stay, so the "
         "reward comes late or at the wrong time.",
         "One photo cannot show whether the dog held the command. A timed sequence of frames can.",
         "Users prop the phone up facing the dog, pick a command (and for Stand, Stay or Walk a duration), wait "
         "for READY and tap START.",
         "The phone speaks and vibrates the verdict: SUCCESS, EARLY_BREAK (with the second the dog broke) or "
         "UNCERTAIN, plus one coaching tip.",
     ],
     "say": "When you train a dog, the hard part is seeing the exact moment it breaks a sit, down or stay, so the "
            "reward often comes late. One photo cannot tell you whether the dog held the command; you have to "
            "watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing "
            "the dog, pick a command, wait for READY and tap START. The phone then speaks and "
            "vibrates the result, so the trainer can keep their eyes on the dog."},

    # Architecture
    {"kind": "architecture", "section": (2, "Architecture"), "title": "Architecture", "time": 55,
     "caption": "A simplified Figure 1 of the report. Solid: per-attempt data flow. Dashed: READY tie-break "
                "and offline v3 path. Cloud steps never change the verdict; offline the card says NOT CHECKED.",
     "say": "On the phone, the camera feeds Model C, a detector that finds the dog, and then Model A, our posture "
            "classifier, on every frame. A state machine times the attempt and gives the verdict, all on the "
            "phone, so it works offline. Apart from an optional READY tie-break, we call the cloud only after "
            "the verdict: our fine-tuned Gemini, Model B, re-checks the two or three frames that decided it, and "
            "base Gemini writes a coaching tip. The cloud can annotate the verdict but never changes it, so the "
            "verdict never waits on the network. We also fine-tuned a second Gemini, v3, on whole video attempts "
            "we curated; it runs in offline evaluation and tied its base, so the live check keeps v2."},

    # Models
    {"kind": "table", "section": (3, "Models"), "title": "The models", "time": 55, "size": 14, "pad": 10,
     "headers": ["Model", "Runs on", "Customization", "Input to output", "Next step"],
     "colw": [164, 68, 146, 158, 136], "bold_first": True,
     "rows": [
         ["Model C: EfficientDet-Lite0", "Phone", "Pretrained (COCO, int8)", "Camera frame to dog box and score",
          "No dog, no judgement; its crop goes to Model B"],
         ["Model A: MobileNetV3Small", "Phone", "Fine-tuned by us on dataset v4", "Whole frame (224 x 224) to "
          "posture", "State machine (analysis capped at about 5 fps)"],
         ["Model B: gemini-3.5-flash", "Cloud", "Supervised fine-tuning on Vertex AI (v2)", "Dog crop and prompt "
          "to one posture word", "Checks the verdict on the result card"],
         ["Model B v3: gemini-3.5-flash", "Cloud, offline", "Fine-tuned on 88 curated video attempts",
          "Attempt frames to verdict", "13/15 tie; live keeps v2"],
         ["Base Gemini: gemini-3-flash-preview", "Cloud", "Pretrained", "Verdict facts and a frame to a "
          "coaching tip", "Result card"],
     ],
     "say": "Model C, a pretrained detector, answers is there a dog and where; no frame is judged without it. "
            "Model A, MobileNetV3Small, which we fine-tuned ourselves, names the posture on every frame and is "
            "fast enough for the phone. Model B is gemini-3.5-flash, which we fine-tuned on Vertex AI. It is more "
            "accurate than Model A but takes seconds per call, so it checks the verdict instead of making it. A "
            "second fine-tune, v3, learned from whole video attempts instead of photos; it tied its base at 13 "
            "of 15 held-out attempts, so the app keeps v2. Base Gemini turns the result into one coaching tip."},

    # Data and training
    {"kind": "columns", "section": (4, "Data and training"), "title": "Data and training", "time": 50,
     "cols": [
         ("Datasets", [
             "Dataset v4 (photos): 1,000 licensed Wikimedia Commons images, 250 per class: sitting, standing, "
             "lying down, walking.",
             "Split by uploader: train 626 / validation 139 / test 235, shared by Models A and B.",
             "Attempt dataset (video), curated by us: 88 whole attempts cut from 22 YouTube videos, 1,079 frames, "
             "every frame hand-labeled with its posture and each attempt with its verdict.",
             "Split by source video: train 62 / validation 11 / test 15. Verdicts: 50 SUCCESS, 29 EARLY_BREAK, "
             "9 UNCERTAIN.",
             "Limits: photo dogs are stock, not ours, and 4 cropped copies cross the photo splits. The video is "
             "public YouTube, so only its labels are in the repo.",
         ]),
         ("Training", [
             "Model A: a new head on a frozen backbone (15 epochs), then the top 30 layers (8 epochs); exported "
             "to TFLite, 1.95 MB.",
             "Model B (v2), trained on photos: Vertex AI supervised tuning of gemini-3.5-flash on the v4 training "
             "split; 1 epoch, adapter size 4.",
             "Model B v3 (Nov 30), trained on video: supervised tuning on the 62 training attempts; tied its base "
             "at 13/15 on held-out attempts, so the app keeps v2.",
         ]),
     ],
     "say": "We built two datasets. Dataset v4 is a thousand licensed Wikimedia photos, 250 per posture, split by "
            "uploader so one photographer's dogs stay in one split. Models A and B learn from the same split, so "
            "their test scores are comparable. The second dataset is video: 88 whole attempts we cut from 22 "
            "YouTube videos and labeled frame by frame, split by source video. Model A trained in two phases: "
            "first a new head on a frozen backbone, then the top 30 layers. Model B v2 is one epoch of supervised "
            "tuning on the training photos. Model B v3 trained on the video attempts; it tied its base at 13 of "
            "15 held-out attempts, so the app keeps the single-image version."},

    # Mobile application
    {"kind": "app", "section": (5, "Mobile application"), "title": "Mobile application", "time": 45,
     "bullets": [
         "One screen: live preview with the dog's box and posture, command pickers, START and STOP, and a result "
         "card.",
         "Models C and A run on the phone, and a time-based state machine (21 JUnit tests) gives the verdict "
         "with no network.",
         "At the verdict: a spoken cue and vibration. Then Model B's check and a coaching tip on the result "
         "card, and a CSV and JSON log of the attempt.",
     ],
     "note": "Screenshots: Android emulator in replay mode, Nov 25, earlier v1 Model B endpoint. The fps and "
             "milliseconds on the preview are emulator numbers.",
     "shots": [("02_attempt_running.jpg", "Attempt running: held 0.5 / 5.0 s"),
               ("05_success_card_modelB_coaching.jpg", "SUCCESS card: Model B check and coaching tip")],
     "say": "One screen shows the live preview with the dog's box and posture, the command pickers and START and "
            "STOP. Models C and A run on the phone, and a time-based state machine with 21 unit tests decides "
            "the verdict without the network. Then the result card shows Model B's check and a coaching tip, "
            "and every attempt is logged. These screenshots are from the Android emulator replaying a video, with "
            "the earlier version of Model B."},

    # Evaluation and results
    {"kind": "table", "section": (6, "Evaluation and results"), "title": "Evaluation and results", "time": 55,
     "size": 16, "pad": 7,
     "headers": ["What we tested", "Test set", "Result"], "colw": [246, 150, 276], "bold_first": False,
     "rows": [
         ["Model A (MobileNetV3Small)", "235 held-out photos", "74.9% (176/235); pretrained 67.7%"],
         ["Model B tuned v2 vs base gemini-3.5-flash", "same 235 photos", "89.4% (210/235) vs 88.1% (207/235); "
          "mostly fewer non-answers"],
         ["Model B v3, whole attempts", "15 held-out attempts", "13/15 vs base 13/15 (tie)"],
         ["Model C (EfficientDet-Lite0), offline", "same 235 photos", "dog found in 223 of 235"],
         ["Full app, emulator replay, Nov 25 (earlier v1 Model B)", "5 attempts on project clips (1 spliced)",
          "4 of 5 expected verdicts; Nov 30 re-run with v2: SUCCESS"],
         ["Per-frame time, Models C + A (emulator)", "4 full attempts", "median 94-149 ms"],
     ],
     "note": "Every on-device number is from the Android emulator; no physical phone has been measured yet. The "
             "replay clips are not held out.",
     "say": "We tested each model on held-out photos first, then the whole app. On the 235 test photos Model A "
            "got 74.9 percent, and Model B 89.4 percent against 88.1 for its base, a gain of three photos that "
            "comes mostly from fewer non-answers. For the whole system we replayed our project clips, which are "
            "not held out, through the app on the Android emulator with the earlier Model B, and four of five "
            "attempts gave the expected verdict; a re-run with the current model also gave SUCCESS. Models C "
            "and A take about 94 to 149 milliseconds per frame on the emulator. We have not measured a physical "
            "phone yet."},

    # Failures and lessons
    {"kind": "columns", "section": (7, "Failures and lessons learned"), "title": "Failures and lessons learned",
     "time": 45,
     "cols": [
         ("Failures", [
             "Model A reads some standing dogs as sitting (11 of 49 test photos); in the emulator the Stand "
             "clip's dog read as sitting, so READY never opened.",
             "Model B (v2) gets only 38 of 62 walking test photos right; 20 of the misses read as standing.",
             "Stock photos only, and no physical-phone test yet.",
         ]),
         ("Lessons", [
             "Judge the attempt, not the photo.",
             "Keep the verdict on the phone; the cloud only annotates it.",
             "Measure before choosing: for Model A the whole frame beat the detector crop (75.3% vs 68.5%, "
             "re-measured with the app's pipeline).",
             "Next: our own video dataset and phone tests with real dogs.",
         ]),
     ],
     "say": "Model A reads some standing dogs as sitting, 11 of 49 test photos, and in the emulator the Stand "
            "clip's dog was read as sitting, so the attempt never started. Model B gets only 38 of 62 walking "
            "photos right; most misses are read as standing. Our data is stock photos, not our own "
            "dogs. The lessons: judge the whole attempt, not one photo; keep the verdict on the phone and let the "
            "cloud only annotate it; and measure before choosing, since the whole frame beat the detector crop "
            "for Model A. Next we would build our own video dataset and test on a phone with real dogs."},

    # Contributions and questions
    {"kind": "contrib", "section": (8, "Contributions"), "title": "Who did what", "time": 20, "size": 18,
     "pad": 16, "headers": ["Member", "Main technical contributions"], "colw": [170, 502], "bold_first": True,
     "rows": [
         ["Khagendra Khatri",
          "Proposal; datasets v1-v4 and licensing; Model A training; Model B fine-tuning (v1, v2, v3) and "
          "evaluation; YOLOv8n study; Cloud Run backend; first Android app; video sequence layer (first Python "
          "state machine); METHODOLOGY, TESTING and JOURNEY docs."],
         ["Arnav Verma",
          "On-device three-model app (CameraX, Models C and A on the phone, Model B check, coaching); "
          "the app's Java state machine and 21 JUnit tests; replay mode and emulator runs; detector, crop and "
          "pretrained-vs-fine-tuned checks; results report."],
     ],
     "note": "Code: cs663-project-2-app and cs663-project-2-vision on GitHub. Full numbers are in the results "
             "report.",
     "closing": "Thank you. Questions?",
     "say": "Khagendra built the datasets, trained Model A, fine-tuned Gemini and set up the backend. Arnav built "
            "the on-device app that runs the three models, its state machine and the report. Thank you, we are happy "
            "to take questions."},
]

MAX_TALK_S = 7 * 60


def build():
    total_s = sum(s["time"] for s in SLIDES)
    if total_s > MAX_TALK_S:
        raise SystemExit(f"talk is {total_s} s, over the {MAX_TALK_S} s limit")
    c = canvas.Canvas(str(OUT), pagesize=landscape(letter))
    c.setTitle("CS663 Project 2 Final Presentation, Group 5")
    c.setAuthor("Arnav Verma, Khagendra Khatri")
    words_all = sum(len(s["say"].split()) for s in SLIDES)
    read_s = round(words_all / 130 * 60)
    notes = ["# Speaker notes: CS663 Project 2 final presentation, Group 5", "",
             f"The slot is 10 minutes including questions. The script is {words_all} words, about "
             f"{read_s // 60} min {read_s % 60:02d} s read at 130 words a minute. The slide budgets add up to "
             f"{total_s // 60} min {total_s % 60:02d} s to allow for a slower pace and slide changes, which still "
             f"leaves about {(600 - total_s) // 60} min {(600 - total_s) % 60:02d} s for questions. Rehearse "
             "once with a timer.", "",
             "Suggested split (change freely): Arnav on slides 1-3 and 6-7, Khagendra on slides 4-5 and 8, "
             "and each of you says your own line on slide 9. That is three handoffs.", ""]
    t = 0
    for i, s in enumerate(SLIDES, 1):
        c.setFillColor(colors.white)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        KINDS[s["kind"]](c, s)
        c.showPage()
        words = len(s["say"].split())
        notes.append(f"## {i}. {s.get('title', 'Title')}  ({t // 60}:{t % 60:02d}, about {s['time']} s, "
                     f"{words} words)")
        notes += ["", s["say"], ""]
        t += s["time"]
    notes.append(f"End of talk: {t // 60}:{t % 60:02d}. Then questions.")
    c.save()
    NOTES.write_text("\n".join(notes) + "\n")
    print(f"wrote {OUT} ({len(SLIDES)} slides, {total_s} s of talk) and {NOTES.name}")


if __name__ == "__main__":
    build()
