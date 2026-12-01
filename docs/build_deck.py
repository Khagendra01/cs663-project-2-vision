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


def _box2(c, x, y, w, h, title, lines, tsize=13, lsize=11):
    """Compact box: title near the top, lines tightly below (for short boxes)."""
    c.setLineWidth(1.0)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=0)
    c.setFont(BOLD, tsize)
    c.drawCentredString(x + w / 2, y + h - 17, title)
    c.setFont(ROMAN, lsize)
    for i, ln in enumerate(lines):
        c.drawCentredString(x + w / 2, y + h - 32 - i * (lsize + 3), ln)


def architecture_slide(c, s):
    """Fast phone judgment plus a separate whole-attempt cloud review.

    Separate models with separate jobs: C gates A on the phone, timing rules
    decide locally, and the video-trained v3 reviews the ordered attempt
    frames in the cloud without overwriting the phone verdict."""
    header(c, s)
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    lane_r = 606
    # Phone lane: Camera feeds C and A in parallel; both feed the timing rules.
    _lane(c, MARGIN, 330, lane_r - MARGIN, 160, "PHONE — IMMEDIATE JUDGMENT (WORKS OFFLINE)")
    _box(c, 72, 356, 110, 108, "Camera input", ["CameraX or replay", "upright frames", "+ timestamps"], tsize=15)
    _box2(c, 194, 410, 160, 54, "Model C: find the dog", ["EfficientDet-Lite0", "box + presence gate"])
    _box2(c, 194, 352, 160, 54, "Model A: read posture", ["MobileNetV3Small", "whole frame → posture"])
    _box(c, 362, 356, 144, 108, "Timing rules",
         ["not a model", "READY gate + timers", "SUCCESS, EARLY_BREAK,", "UNCERTAIN"], tsize=15, lsize=11.5)
    _box(c, 514, 356, 84, 108, "Verdict", ["spoken cue", "+ vibration", "shown at once"], tsize=14, lsize=12)
    _arrow(c, [(182, 437), (194, 437)])
    _arrow(c, [(182, 379), (194, 379)])
    _arrow(c, [(354, 437), (362, 437)])
    _arrow(c, [(354, 379), (362, 379)])
    _arrow(c, [(506, 410), (514, 410)])
    _arrow(c, [(598, 430), (626, 430)])
    # Attempt evidence buffer between the lanes.
    c.setLineWidth(1.0)
    c.roundRect(72, 300, 338, 22, 5, stroke=1, fill=0)
    c.setFont(ROMAN, 11.5)
    c.drawCentredString(241, 307.5, "Attempt buffer: ordered frames + timestamps (6–15)")
    _arrow(c, [(127, 356), (127, 322)])
    _arrow(c, [(400, 356), (400, 322)])
    c.setFont(ROMAN, 10.5)
    c.drawString(406, 340, "START / end")
    # Cloud lane: the v3 review path is the main line; v2 and base support it.
    _lane(c, MARGIN, 96, lane_r - MARGIN, 196, "CLOUD — WHOLE-ATTEMPT REVIEW")
    _box(c, 72, 186, 150, 84, "Cloud Run API", ["validates frames", "calls v3 endpoint"], tsize=14.5)
    _box(c, 234, 186, 178, 84, "Model B v3: review",
         ["Gemini fine-tuned on 62", "hand-curated video attempts", "judgment + coaching note"], tsize=14.5, lsize=12)
    _box2(c, 424, 228, 182, 44, "Model B v2 (supporting)", ["checks decisive frames"], tsize=12.5, lsize=11)
    _box2(c, 424, 178, 182, 44, "Base Gemini (supporting)", ["existing coaching tip"], tsize=12.5, lsize=11)
    c.setLineWidth(1.0)
    c.roundRect(72, 112, 534, 24, 5, stroke=1, fill=0)
    c.setFont(ROMAN, 11)
    c.drawCentredString(339, 120, "Attempt log: outputs kept separately · version, frame times, latency")
    _arrow(c, [(150, 300), (150, 270)])
    _arrow(c, [(222, 228), (234, 228)])
    _arrow(c, [(412, 200), (418, 200), (418, 158), (626, 158)])
    _arrow(c, [(470, 356), (470, 272)])
    c.setFont(ROMAN, 10.5)
    c.drawRightString(464, 278, "decisive frames")
    _arrow(c, [(558, 356), (558, 222)])
    c.drawRightString(552, 278, "verdict facts")
    _arrow(c, [(606, 250), (626, 250)])
    _arrow(c, [(606, 200), (626, 200)])
    _arrow(c, [(320, 186), (320, 136)])
    # Optional READY assistance: v2 can help open READY before START.
    _arrow(c, [(500, 272), (500, 356)], dashed=True)
    c.setFont(ROMAN, 10.5)
    c.drawString(506, 316, "READY help")
    # Result card spanning both lanes on the right.
    card_x, card_w = 626, W - MARGIN - 626
    _box(c, card_x, 96, card_w, 394, "Result card",
         ["", "phone verdict", "+ timing", "", "v3 attempt review:", "agrees / differs /", "inconclusive", "",
          "v3 coaching note", "", "v2 frame check:", "VERIFIED /", "DISPUTED /", "PARTLY /", "NOT CHECKED", "",
          "CSV + JSON log"], tsize=15, lsize=12)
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
     "say": "We're Group 5, Arnav and Khagendra. Our project is called the Dog Training Assistant."},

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
     "say": "When training a dog, the hard part is catching exactly when it breaks a sit, down or stay. When we miss that moment, the reward comes late. To tell whether the dog held the command, we need to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY, then tap START. The phone speaks and vibrates the result, so they can keep their eyes on the dog."},

    # Architecture
    {"kind": "architecture", "section": (2, "Architecture"), "title": "Fast phone judgment + video-attempt review",
     "time": 75,
     "caption": "The phone watches the dog and decides right away. After that, the cloud reviews the whole "
                "attempt. The review never changes the verdict.",
     "say": "You just saw one attempt. Here's what happens inside during an attempt. Model C finds the dog and draws a box around it. Model A reads posture. It always picks one of four postures, even in an empty room. Model C makes sure that reading only counts when a dog is there. Model A reads the whole picture because cropping to the box did worse in our tests. The READY gate checks the dog's starting pose before enabling START. Timing rules track posture over time and produce a verdict: SUCCESS, EARLY_BREAK, or UNCERTAIN. The phone speaks that verdict right away. Our first version sent every frame to the cloud and took about 3.5 seconds per frame, far too slow to catch a break. That is why the verdict lives on the phone. Then we send frames to the cloud. Model B uses Gemini. Its video-trained version, B v3, reviews the whole attempt and gives its own verdict and a coaching note. Both appear on the result card. The cloud verdict can differ from the phone's verdict, which stays on the card. The older, photo-trained B v2 checks single frames and can also help the READY gate."},

    # Models
    {"kind": "table", "section": (3, "Models"), "title": "Different models, different jobs", "time": 60,
     "size": 13.5, "pad": 9,
     "headers": ["Model", "What it does", "How well it did"],
     "colw": [190, 262, 220], "bold_first": True,
     "rows": [
         ["Model A: MobileNetV3Small", "Reads the dog's posture on the phone. Trained by us on 626 images.",
          "Right on 176 of 235 test images (74.9%). Without our training: 159 (67.7%)"],
         ["Model B v2: Gemini", "Checks single frames in the cloud. Fine-tuned by us on 626 images.",
          "Right on 210 of 235 (89.4%); base model 207 (88.1%)"],
         ["Model B v3: Gemini", "Reviews the whole attempt in the cloud. Fine-tuned by us on 62 video attempts.",
          "13 of 15 held-out attempts; base also 13 of 15 (tie)"],
         ["Model C: EfficientDet-Lite0", "Finds the dog and draws the box. Pretrained, runs in the app.",
          "Found the dog in 96% of 111 development frames (not held out)"],
         ["Model C study: YOLOv8n", "Offline comparison only. Not used in the app.",
          "Found dogs in 49 of 60 photos, 65 of 111 video frames"],
     ],
     "note": "Base Gemini also supplies the existing coaching text. It is not another student-trained model.",
     "say": "These five rows show the models behind those three jobs: finding the dog, reading posture, and reviewing the attempt. For Model C, we used a pretrained model with its existing training. EfficientDet runs in the app, and we used YOLO for an offline comparison. Model A reads posture on the phone. We trained it on 626 images. For the cloud review, we fine-tuned B v2 and B v3, meaning we trained them further on our own data. B v2 checks single images, and B v3 reviews whole attempts. B v3 matched the accuracy of its base model—the original model before our training—on fifteen held-out attempts. These were test attempts it never saw during training. The exact scores are on the slide."},

    # Data and training
    {"kind": "columns", "section": (4, "Data and training"), "title": "Images and whole video attempts", "time": 55,
     "cols": [
         ("Image dataset v4 → A and B v2", [
             "1,000 labeled images, 250 per posture (963 photos, 37 frames).",
             "Train 626 · Validation 139 · Test 235, split by source group.",
             "A: 15 head epochs, then 8 fine-tuning epochs; TFLite 1.95 MB.",
             "B v2: 1 epoch of supervised tuning, adapter size 4.",
             "Limits: stock dogs; 0 shared source groups, 4 cropped-copy pairs cross splits.",
         ]),
         ("Hand-curated video attempts → B v3", [
             "88 attempts, 1,079 hand-labeled frames from 21 YouTube videos.",
             "Train 62 · Validation 11 · Test 15, split by source video.",
             "Each attempt labeled with verdict + time to target: 50 SUCCESS, 29 EARLY_BREAK, 9 UNCERTAIN.",
             "Commands: DOWN 49, SIT 10, STAY 29. B v3: multi-frame fine-tuning on the 62.",
             "YouTube source is not redistributed; labels and metadata are in the repo.",
         ]),
     ],
     "say": "That training used two datasets. First, we used a dataset of one thousand labeled images for Model A and B v2. Then we collected eighty-eight dog-training attempts from public videos and labeled them by hand. For each attempt, we marked the posture in every sampled frame, the final verdict, and when the dog reached the target. Sixty-two attempts went into training B v3. We split the data by source video, so test attempts came from videos the model never saw during training. The dataset was uneven. Most attempts were Down. Only ten were Sit. The test set had no UNCERTAIN examples."},

    # Mobile application
    {"kind": "app", "section": (5, "Mobile application"), "title": "Mobile application", "time": 55,
     "bullets": [
         "One screen: live preview with the dog's box and posture, command pickers, START and STOP, and a result "
         "card.",
         "Models C and A run on the phone, and a time-based state machine (21 JUnit tests) gives the verdict "
         "with no network.",
         "At the verdict: a spoken cue and vibration. Then the result card shows the v3 whole-attempt review, "
         "Model B v2's frame check and a coaching tip, and a CSV and JSON log of the attempt.",
     ],
     "note": "Screenshots: Android emulator in replay mode, Nov 25, earlier v1 Model B endpoint. The current "
             "build adds the v3 review section to this card; the physical-phone supplement video shows it live.",
     "shots": [("02_attempt_running.jpg", "Attempt running: held 0.5 / 5.0 s"),
               ("05_success_card_modelB_coaching.jpg", "SUCCESS card: Model B check and coaching tip")],
     "say": "We brought these models together in an app where the attempt happens on one screen. The live preview shows the dog's box and posture, alongside command pickers and START and STOP buttons. Models C and A run on the phone. Timing rules decide the verdict without internet. We checked those rules with 21 unit tests. The result card then shows the B v3 review, Model B's frame check, and a coaching tip. Every attempt is saved as a log file. These screenshots show an emulator, a simulated phone running on a computer. It replayed a video with the earlier Model B. The supplement video is a second short video we recorded on a real phone. It shows the current app."},

    # Evaluation and results
    {"kind": "table", "section": (6, "Evaluation and results"), "title": "Evaluation and results", "time": 70,
     "size": 14, "pad": 5,
     "headers": ["What we tested", "Test set", "Result"], "colw": [246, 150, 276], "bold_first": False,
     "rows": [
         ["Model A (MobileNetV3Small)", "235 held-out images", "74.9% (176/235); pretrained 67.7%"],
         ["Model B tuned v2 vs base gemini-3.5-flash", "same 235 images", "89.4% (210/235) vs 88.1% (207/235); "
          "mostly fewer non-answers"],
         ["Model B v3, whole attempts", "15 held-out attempts", "13/15 vs base 13/15 (tie)"],
         ["Model B v3 review, live backend (Dec 1)", "held-out attempts, /api/attempt-review",
          "Stay + Down attempts reviewed correctly (9-10 frames, 5-8 s)"],
         ["Model C (EfficientDet-Lite0), offline", "same 235 images", "dog found in 223 of 235"],
         ["Full app, emulator replay, Nov 25 (earlier v1 Model B)", "5 attempts on project clips (1 spliced)",
          "4 of 5 expected verdicts; Nov 30 re-run with v2: SUCCESS"],
         ["Per-frame time, Models C + A (emulator)", "4 full attempts", "median 94-149 ms"],
     ],
     "note": "Takeaway: fine-tuning helps a little, v3 ties its base, and the full system works end to end. "
             "Every on-device number is from the Android emulator; the physical-phone run is in the supplement "
             "video. The replay clips are not held out.",
     "say": "We tested both the individual models and the app. Model A scored 74.9 percent on 235 held-out test images. B v2 scored 89.4 percent on photos, compared with 88.1 for its base model. That's three more photos correct, mainly because it gave fewer non-answers after training. For whole-attempt review, B v3 tied its base model at 13 of 15. We also checked its live review connection against the deployed server using held-out attempts. For the app test, we replayed our project clips on the emulator with the earlier Model B. Four of five attempts gave the expected verdict. A re-run with the current model also gave SUCCESS. The phone models took about 94 to 149 milliseconds per frame on the emulator. The supplement video shows the current build on a real phone. The remaining numbers are on the slide."},

    # Failures and lessons
    {"kind": "columns", "section": (7, "Failures and lessons learned"), "title": "Failures and lessons learned",
     "time": 70,
     "cols": [
         ("Failures", [
             "Model A reads some standing dogs as sitting (11 of 49 test images); in the emulator the Stand "
             "clip's dog read as sitting, so READY never opened.",
             "Model B (v2) gets only 38 of 62 walking test images right; 20 of the misses read as standing.",
             "Stock photos and public videos, not our own dogs; phone testing is one supplement recording.",
         ]),
         ("Lessons", [
             "Judge the attempt, not the photo.",
             "Keep the verdict on the phone; the cloud reviews, never overwrites.",
             "Measure before choosing: for Model A the whole frame beat the detector crop (75.3% vs 68.5%, "
             "re-measured with the app's pipeline).",
             "Next: our own video dataset and phone tests with real dogs.",
         ]),
     ],
     "say": "Those tests also showed where attempts can go wrong. Model A mistook standing for sitting in 11 of 49 standing test images. In one emulator clip, it read the dog as sitting, so the attempt never started. B v2 got 38 of 62 walking photos right. Most misses were read as standing. A single photo cannot show movement. Our data comes from stock photos and public videos. Testing with our own dogs is still ahead. Our phone testing is limited to one supplement recording, with larger measurements still to come. We learned to judge the whole attempt over time, keep the verdict on the phone, and add the cloud review alongside it. We also learned to measure before choosing: the whole frame beat the detector crop for Model A. What we built is a complete system: the phone judges live, the cloud reviews after, and every attempt is logged. The attempt dataset and these measurements are what we take forward. Next, we would collect our own video dataset and test with real dogs."},

    # Contributions and questions
    {"kind": "contrib", "section": (8, "Contributions"), "title": "Who did what", "time": 20, "size": 17,
     "pad": 13, "headers": ["Member", "Main technical contributions"], "colw": [170, 502], "bold_first": True,
     "rows": [
         ["Khagendra Khatri",
          "Proposal; datasets v1-v4 and licensing; Model A training; Model B fine-tuning (v1, v2, v3) and "
          "evaluation; YOLOv8n study; Cloud Run backend + v3 review wiring; first Android app; video sequence "
          "layer (first Python state machine); METHODOLOGY, TESTING and JOURNEY docs."],
         ["Arnav Verma",
          "On-device three-model app (CameraX, Models C and A on the phone, Model B check, coaching); "
          "the app's Java state machine and 21 JUnit tests; replay mode and emulator runs; detector, crop and "
          "pretrained-vs-fine-tuned checks; results report."],
     ],
     "note": "Code: cs663-project-2-app and cs663-project-2-vision on GitHub. Full numbers are in the results "
             "report.",
     "closing": "Thank you. Questions?",
     "say": "I'm Khagendra. I built the datasets, trained Model A, fine-tuned Gemini and set up the backend. I'm Arnav. I built the on-device app that runs the three models, its state machine and the report. Thank you. We're happy to take questions."},
]

MAX_TALK_S = 8 * 60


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
             "**Who speaks:** Khagendra opens and carries the main talk (slides 1, 3-5, 7 first half, 8, "
             "and the closing line). Arnav takes the problem setup (slide 2), the app (slide 6), the "
             "whole-system half of slide 7, and his own line on slide 9. Handoff cues are marked in "
             "brackets.", "",
             "**Map (slide -> who -> point at):**", "",
             "- 1 Title -> Khagendra -> face the class, point at the title once.",
             "- 2 Problem and users -> Arnav -> point at the late-reward line, then the user lines. THEN PLAY THE VIDEO.",
             "- 3 Architecture -> Khagendra -> phone lane first (C box, A posture, verdict), then cloud lane (v3 review), then the result card.",
             "- 4 Models -> Khagendra -> point at each row as you name it: C, A, B v2, B v3, YOLO last.",
             "- 5 Data -> Khagendra -> left side (images) first, then right side (attempts), then the split line.",
             "- 6 Mobile application -> Arnav -> screenshot: preview and box, START button, result card (the screen from the video, up close).",
             "- 7 Evaluation -> Khagendra then Arnav -> point at each row as you name it; Arnav points at the full-app and per-frame rows.",
             "- 8 Failures and lessons -> Khagendra -> failures list first, lessons second, contribution line last.",
             "- 9 Who did what -> both -> point at your own name when you speak.", "",
             "**Video:** play the supplement video (real phone) right after slide 2, before the architecture. "
             "The audience sees one full attempt first, so every term after that (READY, verdict, review card) "
             "points at something they have already seen. In class, play the Stay attempt (about 1 min) to "
             "protect question time; the full supplement with both attempts is linked in the submission. Say "
             "one line first: \"Here is the app running on a real phone.\" Arnav's full 4:34 demo is linked in "
             "the Canvas submission; play it in class only if Grewe asks.", ""]
    POINT = {
        1: "Face the class. Point at the title once, then look at the audience.",
        2: "Point at the line about the late reward when you say the reward comes late. Point at the user "
           "lines when you describe the owner propping up the phone. After your last line, play the video "
           "(see cue below).",
        3: "First half: point at the phone lane, top to bottom (C box, A posture, timing rules, verdict). "
           "Second half: point at the cloud lane (v3 review). At \"both appear on the result card\", point "
           "at the result card box.",
        4: "Point at each row as you name it: Model C row, Model A row, B v2 row, B v3 row, YOLO row last. "
           "At \"the exact scores are on the slide\", sweep your hand across the right column.",
        5: "Point at the left column (1,000 images) first. Then the right column (88 attempts). When you "
           "say the split is by source video, point at the split line under the attempts.",
        6: "Point at the screenshot: the live preview and dog box first, then the START button, then the "
           "result card. This is the same screen from the video, now up close.",
        7: "Khagendra: point at the Model A row, then the B v2 row, then the v3 rows. Arnav: point at the "
           "full-app row, then the per-frame row.",
        8: "Point at the failures list during the first half. Move to the lessons for the second half. "
           "Point at the takeaway line when you say what we built.",
        9: "Point at your own name and line when you speak. Khagendra closes facing the class.",
    }
    SPEAKERS = {1: "Khagendra", 2: "Arnav", 3: "Khagendra", 4: "Khagendra", 5: "Khagendra",
                6: "Arnav", 8: "Khagendra"}
    SAY_SPLIT = {
        7: [("Khagendra",
             "We tested both the individual models and the app. Model A scored 74.9 percent on 235 held-out "
             "test images. B v2 scored 89.4 percent on photos, compared with 88.1 for its base model. "
             "That's three more photos correct, mainly because it gave fewer non-answers after training. "
             "For whole-attempt review, B v3 tied its base model at 13 of 15. We also checked its live "
             "review connection against the deployed server using held-out attempts."),
            ("Arnav",
             "For the app test, we replayed our project clips on the emulator with the earlier Model B. "
             "Four of five attempts gave the expected verdict. A re-run with the current model also gave "
             "SUCCESS. The phone models took about 94 to 149 milliseconds per frame on the emulator. The "
             "supplement video shows the current build on a real phone. The remaining numbers are on "
             "the slide.")],
        9: [("Khagendra",
             "I'm Khagendra. I built the datasets, trained Model A, fine-tuned Gemini and set up the backend."),
            ("Arnav",
             "I'm Arnav. I built the on-device app that runs the three models, its state machine and the report."),
            ("Khagendra", "Thank you. We're happy to take questions.")],
    }
    t = 0
    prev_speaker = None
    for i, s in enumerate(SLIDES, 1):
        c.setFillColor(colors.white)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        KINDS[s["kind"]](c, s)
        c.showPage()
        words = len(s["say"].split())
        notes.append(f"## {i}. {s.get('title', 'Title')}  ({t // 60}:{t % 60:02d}, about {s['time']} s, "
                     f"{words} words)")
        notes += ["", f"*[point: {POINT[i]}]*"]
        if i in SAY_SPLIT:
            first = SAY_SPLIT[i][0][0]
            if prev_speaker and first != prev_speaker:
                notes += ["", f"*[hand to {first}]*"]
            for name, text in SAY_SPLIT[i]:
                notes += ["", f"**{name}:** {text}"]
            prev_speaker = SAY_SPLIT[i][-1][0]
        else:
            name = SPEAKERS[i]
            if prev_speaker and name != prev_speaker:
                notes += ["", f"*[hand to {name}]*"]
            notes += ["", f"**{name}:** {s['say']}"]
            prev_speaker = name
        if i == 2:
            notes += ["", "**[PLAY VIDEO NOW]** Say: \"Here is the app running on a real phone.\" Play the "
                      "Stay attempt from the supplement video (about 1 min). Watch for: READY, START, the "
                      "verdict, then the v3 review filling in on the card. When it ends, hand to Khagendra "
                      "for slide 3."]
        notes.append("")
        t += s["time"]
    notes.append(f"End of talk: {t // 60}:{t % 60:02d}. Then questions.")
    c.save()
    NOTES.write_text("\n".join(notes) + "\n")
    print(f"wrote {OUT} ({len(SLIDES)} slides, {total_s} s of talk) and {NOTES.name}")


if __name__ == "__main__":
    build()
