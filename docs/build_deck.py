#!/usr/bin/env python3
"""Build the Final Presentation slide deck for CS663 Project 2 (Group 5).

Output: docs/CS663_Project2_Final_Presentation_Group5.pdf (landscape
letter). The slide order follows the course outline: Problem, Users,
Architecture, Models, Data, Training/Fine-Tuning, Mobile Application,
Evaluation, Results, Failures, Lessons Learned, then contributions.
Plain student voice, no em dashes.

Where the numbers come from:
- Model A: model-a/metrics.md and metrics.json (v4 test, 235 images).
- Model B: gemini-finetune/results/v4-eval-2026-11-30/ (deployed v2) and
  gemini-finetune/results/tuned-results.md (earlier v1, dataset v3).
- Data: gemini-finetune/real-data-v4/provenance.json.
- Video pipeline, full system and on-device timing: docs/build_report.py
  sections 10.2-10.5. Every on-device number is from the Android emulator.

The architecture figure is the same drawing as Figure 1 of the report
(arch_diagram() in docs/build_report.py), so the two never drift apart.

Run from the docs folder (needs reportlab and pillow):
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
FIG_APP = DOCS / "figures" / "app"
CURVES = VISION / "model-a" / "curves.png"

sys.path.insert(0, str(DOCS))
import build_report  # noqa: E402  (only arch_diagram() is used)

W, H = landscape(letter)  # 792 x 612 pt
NAVY = colors.HexColor("#1f3864")
LIGHT = colors.HexColor("#c9d4e8")
GRAY = colors.HexColor("#555555")
DARK = colors.HexColor("#111111")

TITLE_FONT = "Helvetica-Bold"
BODY_FONT = "Helvetica"
SAY_FONT = "Helvetica-Oblique"
TITLE_SIZE = 22
BODY_SIZE = 16
SAY_SIZE = 11
FOOT_SIZE = 9
MARGIN = 48
MAXW = W - 2 * MARGIN
TOP = H - 108  # first baseline under the title bar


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


def footer(c, n, total):
    c.setFont(BODY_FONT, FOOT_SIZE)
    c.setFillColor(GRAY)
    c.drawString(MARGIN, 26, "Dog Training Assistant, Group 5, CS663 Project 2")
    c.drawRightString(W - MARGIN, 26, f"{n} / {total}")


def say_line(c, text):
    """Speaker line at the bottom. Returns the lowest y the content may use."""
    lines = wrap("Say: " + text, SAY_FONT, SAY_SIZE, MAXW) if text else []
    y = 42 + 14 * (len(lines) - 1)
    floor = y + 22
    c.setFont(SAY_FONT, SAY_SIZE)
    c.setFillColor(GRAY)
    for line in lines:
        c.drawString(MARGIN, y, line)
        y -= 14
    return floor if lines else 50


def header(c, title):
    c.setFillColor(NAVY)
    c.rect(0, H - 72, W, 72, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(TITLE_FONT, TITLE_SIZE)
    c.drawString(MARGIN, H - 46, title)
    c.setFillColor(DARK)


def check_floor(y, floor, title):
    if y < floor:
        raise SystemExit(f"slide '{title}' overflows: content reaches y={y:.0f}, limit {floor:.0f}")


def bullets(c, items, x, y, width, size=BODY_SIZE, gap=8, lead=None):
    """Draw bullets from baseline y down. Returns the y below the last one."""
    lead = lead or size * 1.55
    c.setFont(BODY_FONT, size)
    c.setFillColor(DARK)
    for b in items:
        lines = wrap(b, BODY_FONT, size, width - size * 1.4)
        c.drawString(x, y, chr(8226))
        for line in lines:
            c.drawString(x + size * 1.4, y, line)
            y -= lead
        y -= gap
    return y + gap


def subhead(c, text, x, y, size=15):
    c.setFont(TITLE_FONT, size)
    c.setFillColor(NAVY)
    c.drawString(x, y, text)
    c.setFillColor(DARK)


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
        c.setStrokeColor(LIGHT)
        c.setLineWidth(0.75)
        c.rect(x, y, w, h, stroke=1, fill=0)
    return w, h


def caption(c, text, x, y, width, size=10, centred=False):
    c.setFont(SAY_FONT, size)
    c.setFillColor(GRAY)
    for line in wrap(text, SAY_FONT, size, width):
        if centred:
            c.drawCentredString(x + width / 2, y, line)
        else:
            c.drawString(x, y, line)
        y -= size + 3
    c.setFillColor(DARK)
    return y


# ----------------------------------------------------------------------------- slide kinds
def title_slide(c, s, n, total):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(TITLE_FONT, 40)
    c.drawCentredString(W / 2, H - 190, "Dog Training Assistant")
    c.setFont(BODY_FONT, 20)
    c.drawCentredString(W / 2, H - 240, "Group 5: Arnav Verma, Khagendra Khatri")
    c.drawCentredString(W / 2, H - 275, "CS663 Project 2 Results, Dec 1, 2026")
    c.setFont(SAY_FONT, 16)
    c.drawCentredString(W / 2, H - 340,
                        "The app watches a dog through the phone camera and judges")
    c.drawCentredString(W / 2, H - 365,
                        "whether it holds a commanded posture.")
    c.setFont(BODY_FONT, FOOT_SIZE)
    c.setFillColor(LIGHT)
    c.drawCentredString(W / 2, 26, "Dog Training Assistant, Group 5, CS663 Project 2")
    c.drawRightString(W - MARGIN, 26, f"{n} / {total}")


def bullet_slide(c, s, n, total):
    header(c, s["title"])
    floor = say_line(c, s.get("say"))
    y = bullets(c, s["bullets"], MARGIN, TOP, MAXW, size=s.get("size", BODY_SIZE))
    check_floor(y, floor, s["title"])
    footer(c, n, total)


def table_slide(c, s, n, total):
    header(c, s["title"])
    floor = say_line(c, s.get("say"))
    colw = s["colw"]
    size = s.get("size", 13)
    lead = size + 4
    x0, y = MARGIN, TOP
    c.setFont(TITLE_FONT, size)
    x = x0
    for h, w in zip(s["headers"], colw):
        c.drawString(x, y, h)
        x += w
    y -= 8
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.5)
    c.line(x0, y, x0 + sum(colw), y)
    for row in s["rows"]:
        y -= lead + 2  # baseline of the row's first line
        cells = []
        for ci, (cell, w) in enumerate(zip(row, colw)):
            font = TITLE_FONT if (ci == 0 and s.get("bold_first")) else BODY_FONT
            cells.append((font, wrap(cell, font, size, w - 10)))
        nlines = max(len(lines) for _, lines in cells)
        x = x0
        for (font, lines), w in zip(cells, colw):
            c.setFont(font, size)
            for li, line in enumerate(lines):
                c.drawString(x, y - li * lead, line)
            x += w
        y -= (nlines - 1) * lead + 8  # just under the last line's descenders
        c.setStrokeColor(LIGHT)
        c.setLineWidth(0.75)
        c.line(x0, y, x0 + sum(colw), y)
    if s.get("note"):
        y = caption(c, s["note"], x0, y - 16, sum(colw), size=11)
    check_floor(y, floor, s["title"])
    footer(c, n, total)


def architecture_slide(c, s, n, total):
    header(c, s["title"])
    floor = say_line(c, s.get("say"))
    d = build_report.arch_diagram()
    cap_h = 30
    avail_h = TOP + 18 - floor - cap_h
    scale = min(MAXW / d.width, avail_h / d.height)
    dw, dh = d.width * scale, d.height * scale
    x = (W - dw) / 2
    y = TOP + 18 - dh
    c.saveState()
    c.translate(x, y)
    c.scale(scale, scale)
    renderPDF.draw(d, c, 0, 0)
    c.restoreState()
    yb = caption(c, s["caption"], x, y - 14, dw, size=10, centred=True)
    check_floor(yb, floor - 10, s["title"])
    footer(c, n, total)


def training_slide(c, s, n, total):
    header(c, s["title"])
    floor = say_line(c, s.get("say"))
    left_w, gap = 400, 24
    right_x = MARGIN + left_w + gap
    right_w = W - MARGIN - right_x
    subhead(c, "Model A: MobileNetV3Small, two phases", MARGIN, TOP)
    img_w = left_w
    _, img_h = picture(c, CURVES, MARGIN, TOP - 12 - img_w * 672 / 1760, w=img_w)
    y = caption(c, "Accuracy and loss, train vs validation, all 23 epochs (model-a/curves.png).",
                MARGIN, TOP - 12 - img_h - 13, left_w, size=10)
    y = bullets(c, s["model_a"], MARGIN, y - 8, left_w, size=12.5, gap=4, lead=16)
    check_floor(y, floor, s["title"] + " (Model A)")
    subhead(c, "Model B: Gemini supervised tuning (v2)", right_x, TOP)
    y = bullets(c, s["model_b"], right_x, TOP - 26, right_w, size=12.5, gap=5, lead=16)
    check_floor(y, floor, s["title"] + " (Model B)")
    footer(c, n, total)


def app_slide(c, s, n, total):
    header(c, s["title"])
    floor = say_line(c, s.get("say"))
    shots = s["shots"]
    cap_h = 44
    img_h = TOP + 18 - floor - cap_h
    img_w = img_h * 720 / 1606
    gap = 14
    block_w = len(shots) * img_w + (len(shots) - 1) * gap
    x = W - MARGIN - block_w
    text_w = x - MARGIN - 20
    y_img = TOP + 18 - img_h
    for fname, cap in shots:
        picture(c, FIG_APP / fname, x, y_img, w=img_w, h=img_h)
        yb = caption(c, cap, x, y_img - 13, img_w, size=9.5, centred=True)
        check_floor(yb, floor - 8, s["title"] + " (caption)")
        x += img_w + gap
    y = bullets(c, s["bullets"], MARGIN, TOP, text_w, size=13, gap=6, lead=17)
    check_floor(y, floor, s["title"])
    footer(c, n, total)


def contrib_slide(c, s, n, total):
    table_slide(c, s, n, total)


KINDS = {"title": title_slide, "bullets": bullet_slide, "table": table_slide,
         "architecture": architecture_slide, "training": training_slide, "app": app_slide,
         "contrib": contrib_slide}

# ----------------------------------------------------------------------------- content
SLIDES = [
    {"kind": "title"},

    # 1. Problem
    {"kind": "bullets", "title": "Problem", "bullets": [
        "Owners and amateur trainers find it hard to time the reward and to notice the moment a dog breaks a "
        "Sit, Down or Stay.",
        "A reward that comes late, or after the dog has already moved, sends the dog a confusing signal.",
        "One photo cannot show whether the dog held the command. A timed sequence of frames can.",
        "Whether a dog held a posture is a visual question asked over time, so it fits a phone camera.",
    ], "say": "Judging a command is a question asked over time, so we built an app that watches the whole "
              "attempt instead of one photo."},

    # 2. Users
    {"kind": "bullets", "title": "Users: who uses it and how", "bullets": [
        "Who: dog owners and amateur trainers working with one dog, at home or outdoors.",
        "Set up: prop the phone up facing the dog and pick a command (Sit, Down, Stand, Stay or Walk); for "
        "Stand, Stay and Walk also a duration of 5, 10 or 20 s.",
        "Start: the app says READY once the dog is in the starting posture, then the trainer taps START.",
        "During the attempt the trainer's hands and attention stay on the dog. The phone speaks and vibrates "
        "at the verdict.",
        "After: a result card with SUCCESS, EARLY_BREAK (and the second the dog broke) or UNCERTAIN, the "
        "Model B check and one coaching tip.",
    ], "say": "The trainer never has to look at the screen during the attempt; the phone says the result out loud."},

    # 3. Architecture
    {"kind": "architecture", "title": "Architecture",
     "caption": "Same figure as Figure 1 of the report. Blue: on the phone; green: cloud. Solid arrows are the "
                "per-attempt data flow; the dashed arrow is the optional READY tie-break.",
     "say": "Everything up to the verdict runs on the phone. The cloud calls come after the verdict and can only "
            "annotate it, so the verdict never waits on the network."},

    # 4. Models
    {"kind": "bullets", "title": "Model A: posture on the phone (trained by us)", "size": 17, "bullets": [
        "MobileNetV3Small with ImageNet weights, fine-tuned by us on dataset v4 (four postures).",
        "Held-out test 74.9% (176/235), validation 77.7%. The pretrained model (frozen ImageNet backbone, "
        "new head only) scored 67.7% (159/235), so fine-tuning added 17 test photos.",
        "Runs on the phone with LiteRT (float16 TFLite, 1.95 MB) on the whole frame at 224 x 224, at up to "
        "about 5 fps, and only counts frames where Model C found a dog.",
        "Whole frame beat the detector crop on the 235 test photos: 75.3% vs 68.5%.",
        "Strongest on lying down (F1 0.85). Weakest on standing: 11 of 49 standing test photos read as sitting.",
    ], "say": "Model A is the model we trained ourselves. It runs on the phone on every analysed frame, so it has "
              "to be fast."},
    {"kind": "bullets", "title": "Model B: fine-tuned Gemini (cloud)", "size": 15.5, "bullets": [
        "gemini-3.5-flash, supervised fine-tuning on Vertex AI: image plus a fixed text prompt in, one posture "
        "word out.",
        "Deployed now: v2, job 2177832170381377536, trained on dataset v4, served by the Cloud Run backend "
        "since Nov 30.",
        "v4 test (235 images): tuned 89.4% (210/235) vs base 88.1% (207/235). Most of the gain is fewer non-answers "
        "(2 vs 8), not fewer wrong labels (23 vs 20).",
        "Per class (tuned): lying down 62/62, sitting 62/62, standing 48/49, walking 38/62 (20 walking photos "
        "read as standing).",
        "Role in the app: re-checks the 2-3 decisive frames after each verdict, plus a READY tie-break when "
        "Model A is unsure. Base Gemini writes the coaching tip.",
        "Earlier v1 model (dataset v3), before the Nov 30 swap: 88.4% (38/43) vs base 86.0% (37/43).",
        "v3, Nov 30: tuned on 62 whole attempts (frames plus prompt) from YouTube videos; 13/15 vs base 13/15 on "
        "15 held-out attempts, a tie, so the app keeps v2.",
    ], "say": "Model B is the Gemini model we fine-tuned. It is more accurate than Model A but takes seconds per "
              "call, so it checks the verdict instead of making it."},
    {"kind": "bullets", "title": "Model C: the dog detector", "size": 17, "bullets": [
        "On the phone: EfficientDet-Lite0, COCO-pretrained, int8, run with MediaPipe.",
        "Answers one question: is there a dog, and where? Model A has no \"no dog\" class, so no frame is judged "
        "unless Model C found a dog.",
        "Its box is tracked by overlap (IoU) and gives Model B its crop.",
        "With the app's accept rule it found the dog in 223 of 235 test photos and in 96% of the 111 clip frames "
        "(the rule was tuned on those frames, so that one is not held out).",
        "Earlier offline study: YOLOv8n, 81.7% on 60 photos and 58.6% on 111 video frames, weak on lying, "
        "curled and top-down dogs. It is not the app's detector.",
    ], "say": "Model C only answers whether there is a dog and where. Without it Model A would name a posture "
              "for an empty room."},

    # 5. Data
    {"kind": "bullets", "title": "Data: dataset v4", "size": 16, "bullets": [
        "1,000 images, 250 per class: sitting, standing, lying down, walking.",
        "Licensed stock imagery only: 963 Wikimedia Commons photos plus 37 frames from 6 Commons videos "
        "under open licences such as CC BY, CC BY-SA, CC0 or public domain. Each photo's licence is in "
        "provenance.json and the 6 videos' licences are in real-dataset.md. None are of our own dogs.",
        "Split by uploader, so one photographer's dogs stay in one split: train 626 / validation 139 / test 235.",
        "Models A and B (v2) use the same split, so their 235-image test scores are comparable.",
        "Not perfect: 4 cropped-copy pairs cross splits (the same picture uploaded by two people), 3 of them "
        "touching the test set.",
        "The 6 replay clips are cut from the same 6 videos (all 6 in v3 training, the 3 lying-down ones in v4 "
        "training), so clip results are not held out.",
    ], "say": "All of the data is licensed stock imagery. Splitting by uploader keeps one photographer's dogs in "
              "one split, but it did not catch four cropped copies."},

    # 6. Training / fine-tuning
    {"kind": "training", "title": "Training and fine-tuning",
     "model_a": [
         "Phase 1: backbone frozen, new head (pooling, dropout 0.3, dense 4); Adam 1e-3; 15 epochs (early stop); "
         "flip, rotation, zoom and brightness augmentation.",
         "Phase 2: top 30 backbone layers unfrozen (BatchNorm frozen); Adam 1e-4; 8 epochs.",
         "224 x 224, batch 32, seed 42, CPU. Exported to TFLite and checked against Keras.",
     ],
     "model_b": [
         "Base model: gemini-3.5-flash on Vertex AI.",
         "Job v2: 2177832170381377536, Nov 29, about 40 min.",
         "Data: dataset v4 JSONL, train 626 / validation 139. Each example is one image plus a fixed prompt and "
         "one label. The 235 test images were held out.",
         "Settings: 1 epoch, learning-rate multiplier 1.0, adapter size 4.",
         "Serves only through its deployed endpoint (client location us); the backend calls it at "
         "POST /api/fine-tuned-gemini.",
         "Earlier v1: job A 1708100736908263424 on dataset v3 (171 images, 102 / 26 / 43).",
     ],
     "say": "Model A was trained in two steps, first only the new head and then the top of the backbone. Model B "
            "is one epoch of supervised tuning on the same v4 training images."},

    # 7. Mobile application
    {"kind": "app", "title": "Mobile application",
     "bullets": [
         "One training screen: live preview with the dog's box and posture, command, posture and duration "
         "pickers, START and STOP, status line and result card.",
         "Analyses up to about 5 fps. Models C and A run on the phone, no network needed for the verdict.",
         "READY gate, then a time-based state machine (21 JUnit tests) gives the verdict.",
         "Spoken cue and vibration at the verdict; result card with Model B's check and a base Gemini "
         "coaching tip; CSV and JSON log per attempt.",
         "Model lab screen: one photo through Models C and A, base and tuned Gemini.",
     ],
     "shots": [("02_attempt_running.jpg", "Attempt running: held 0.5 / 5.0 s"),
               ("05_success_card_modelB_coaching.jpg", "SUCCESS card: Model B check and coaching tip")],
     "say": "Screenshots are from the Android emulator in replay mode on Nov 25, with the earlier v1 Model B "
            "endpoint. The fps and milliseconds on the preview are emulator numbers."},

    # 8. Evaluation
    {"kind": "bullets", "title": "Evaluation: how we tested", "size": 17, "bullets": [
        "Each model on held-out data: Models A and B on the same 235 v4 test photos, evaluated once; tuned "
        "Gemini also against its base model on those photos.",
        "Model C: detection rate on the 235 test photos and on the 111 clip frames.",
        "Judging logic: 21 Java and 42 Python unit tests, plus the 6 real clips with human labels.",
        "Offline video pipeline: 6 clips, 111 frames, through Model A and the earlier v1 tuned Gemini (not held "
        "out).",
        "Full system: replayed attempts through the real app on the Android emulator, with the live backend.",
        "Not done yet: a physical phone with a live dog.",
    ], "say": "We tested each model on its own first, then the judging logic, then the whole app. Every "
              "on-device number so far is from the emulator."},

    # 9. Results
    {"kind": "table", "title": "Results", "size": 13.5,
     "headers": ["What", "Test set", "Result"], "colw": [270, 190, 236], "bold_first": False,
     "rows": [
         ["Model A (MobileNetV3Small)", "235 held-out v4 photos", "74.9% (176/235); pretrained 67.7%"],
         ["Model B tuned v2 (deployed)", "same 235 photos", "89.4% (210/235)"],
         ["Model B base gemini-3.5-flash", "same 235 photos", "88.1% (207/235)"],
         ["Earlier v1 Model B (dataset v3)", "43 v3 test photos", "88.4% (38/43) vs base 86.0% (37/43)"],
         ["Model B v3, whole attempts", "15 held-out attempts", "13/15 vs base 13/15 (tie)"],
         ["Model C on the phone (EfficientDet-Lite0)", "111 clip frames (not held out)", "dog found 96%"],
         ["Model C earlier offline study (YOLOv8n)", "60 photos / 111 frames", "81.7% / 58.6%"],
         ["Video pipeline (v1 Model B / Model A)", "6 clips (not held out)", "6/6 and 5/6 verdicts"],
         ["Per-frame time, Model C + A (EMULATOR)", "4 full attempts", "median 94-149 ms, p90 128-335 ms"],
     ],
     "say": "Model B beats its base by three images on the same 235 photos. The clip results are from the "
            "earlier v1 endpoint and the clips are not held out."},
    {"kind": "bullets", "title": "Results: full system on the emulator", "size": 16, "bullets": [
        "Nov 25, Android emulator, replay mode, all three models and the live backend: 4 of 5 attempts gave the "
        "expected verdict (3 SUCCESS, 1 EARLY_BREAK on a constructed splice).",
        "In those 4, the earlier v1 Model B endpoint VERIFIED every verdict.",
        "The Stand attempt never opened READY: Model A reads the standing dog as sitting.",
        "Nov 30 smoke test of the current build with the v2 endpoint (emulator): SUCCESS, Model B VERIFIED 2/2 "
        "at 6.4-6.8 s per checked frame, coaching tip in 3.2 s.",
        "Response time (emulator): Models C + A median 94-149 ms per frame. Cloud calls come after the verdict.",
        "The app samples up to about 5 fps; the emulator's live camera reached only 1.1-1.6 fps. No physical "
        "phone has been measured yet.",
    ], "say": "The whole system works together on the emulator. The one failure is Model A misreading a standing "
              "dog, and we show it."},

    # 10. Failures
    {"kind": "bullets", "title": "Failures and limits", "size": 15.5, "bullets": [
        "Model A misreads some standing dogs as sitting (11 of 49 test photos); in the emulator run the Stand "
        "attempt never started.",
        "Walking is Model B's weak class: 38/62, with 20 walking photos read as standing.",
        "The app's Model B is a single-image (image + text) tune. The attempt-level v3 tune (Nov 30) tied its base "
        "at 13/15, so it is not in the app.",
        "The YOLOv8n study missed lying and curled dogs. The phone detector's accept rule was tuned on the same "
        "clip frames it is scored on.",
        "Data is stock imagery, standing is show-photo heavy, and 4 cropped copies cross the splits.",
        "Every on-device number is from the emulator; a physical phone with a live dog is still to come.",
        "No result is hidden; the misses are in TESTING.md and the report.",
    ], "say": "We are not hiding the misses. Every one of these is in the report with the numbers behind it."},

    # 11. Lessons learned
    {"kind": "bullets", "title": "Lessons learned and next", "size": 17, "bullets": [
        "Judge the attempt, not the photo: a sequence with a timer beats a single frame.",
        "Keep the verdict on the phone. The cloud models only annotate it, so the app still works offline.",
        "Measure before choosing: the whole frame beat the detector crop for Model A (75.3% vs 68.5%).",
        "Outcome over framework: native Android, not Flutter.",
        "Splitting by uploader is not enough; check for copies across splits too.",
        "Next, after Dec 1: our own attempt-level video dataset (100 attempts, 6-8 dogs, dog-separated splits) and "
        "phone testing with real dogs.",
    ], "say": "The lesson is simple: judge the attempt, not the photo. The dataset is the work after this "
              "course ends."},

    # Contributions
    {"kind": "contrib", "title": "Who did what", "size": 13,
     "headers": ["Member", "Main technical contributions"], "colw": [130, 566], "bold_first": True,
     "rows": [
         ["Khagendra Khatri",
          "Proposal; dataset collection and licensing v1-v4 (1,000 images, 250/class, split by uploader); "
          "Model B: Gemini fine-tuning (v1 = Job A on dataset v3, v2 = job 2177832170381377536 on dataset v4, v3 = the attempt-level tune on 62 of 88 YouTube attempts) and their evaluation; Model A "
          "training (MobileNetV3Small, curves, TFLite export); Model C YOLOv8n study; Cloud Run backend and GCP "
          "project, including the Nov 30 swap to the v2 endpoint; first Android app (single-photo comparison, cloud Start Sequence mode, READY gate, JSON "
          "feedback contract); video sequence layer: state machine, 6 real-video sequences, 180-scenario Model B "
          "corpus; METHODOLOGY, TESTING and JOURNEY docs."],
         ["Arnav Verma",
          "On-device three-model app: CameraX pipeline, Model C (EfficientDet-Lite0 via MediaPipe) and Model A "
          "(LiteRT) on the phone, Model B verdict check and base-Gemini coaching; time-based SequenceSession state "
          "machine with 21 JUnit tests; replay mode and the emulator runs; offline detector-recall and "
          "crop-vs-whole-frame checks; Python state-machine port to the app rules (42 tests) and the Nov 25 video "
          "re-run; report generator (docs/build_report.py) and the results report; pretrained-vs-fine-tuned Model A "
          "test comparison; Nov 30 close-out doc fixes."],
     ],
     "note": "Code and report are in the two GitHub repositories: cs663-project-2-app (the app and backend) and "
             "cs663-project-2-vision (models, data and docs). Thank you.",
     "say": "Each of us owned a clear part: Khagendra the data, the tuning and the first app; Arnav the "
            "on-device app and the report."},
]


def build():
    c = canvas.Canvas(str(OUT), pagesize=landscape(letter))
    c.setTitle("CS663 Project 2 Final Presentation, Group 5")
    c.setAuthor("Arnav Verma, Khagendra Khatri")
    total = len(SLIDES)
    for i, s in enumerate(SLIDES, 1):
        KINDS[s["kind"]](c, s, i, total)
        c.showPage()
    c.save()
    print(f"wrote {OUT} ({total} slides)")


if __name__ == "__main__":
    build()
