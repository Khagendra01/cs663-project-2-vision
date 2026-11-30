#!/usr/bin/env python3
"""Build the Final Presentation slide deck for CS663 Project 2 (Group 5).

Output: docs/CS663_Project2_Final_Presentation_Group5.pdf (11 slides,
landscape letter). Plain student voice, no em dashes. Numbers come from
the v4 eval (Nov 30, 2026) and the report (docs/build_report.py).

Run from the repository root:
    .venv-report/bin/python docs/build_deck.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

DOCS = Path(__file__).resolve().parent
OUT = DOCS / "CS663_Project2_Final_Presentation_Group5.pdf"

W, H = landscape(letter)  # 792 x 612 pt
NAVY = colors.HexColor("#1f3864")
LIGHT = colors.HexColor("#eef2f8")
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


def wrap(text, font, size, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if stringWidth(trial, font, size) <= max_width:
            cur = trial
        else:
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
    c.setFont(SAY_FONT, SAY_SIZE)
    c.setFillColor(GRAY)
    lines = wrap("Say: " + text, SAY_FONT, SAY_SIZE, MAXW)
    y = 52
    for line in lines:
        c.drawString(MARGIN, y, line)
        y -= 14


def slide(c, title, bullets, say, n, total):
    c.setFillColor(NAVY)
    c.rect(0, H - 72, W, 72, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(TITLE_FONT, TITLE_SIZE)
    c.drawString(MARGIN, H - 46, title)
    c.setFillColor(DARK)
    y = H - 118
    c.setFont(BODY_FONT, BODY_SIZE)
    for b in bullets:
        lines = wrap(b, BODY_FONT, BODY_SIZE, MAXW - 24)
        c.drawString(MARGIN, y, chr(8226))
        for i, line in enumerate(lines):
            c.drawString(MARGIN + 24, y, line)
            y -= 26
        y -= 8
    if say:
        say_line(c, say)
    footer(c, n, total)
    c.showPage()


def title_slide(c, n, total):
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
    c.setFillColor(colors.HexColor("#c9d4e8"))
    c.drawCentredString(W / 2, 26, "Dog Training Assistant, Group 5, CS663 Project 2")
    c.drawRightString(W - MARGIN, 26, f"{n} / {total}")
    c.showPage()


def table_slide(c, title, rows, say, n, total):
    c.setFillColor(NAVY)
    c.rect(0, H - 72, W, 72, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(TITLE_FONT, TITLE_SIZE)
    c.drawString(MARGIN, H - 46, title)
    x0, y = MARGIN, H - 118
    colw = [150, 300, 246]
    c.setFont(TITLE_FONT, 14)
    c.setFillColor(DARK)
    headers = ["Model", "Test", "Result"]
    x = x0
    for h, w in zip(headers, colw):
        c.drawString(x, y, h)
        x += w
    y -= 8
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.5)
    c.line(x0, y, W - MARGIN, y)
    y -= 26
    c.setFont(BODY_FONT, 15)
    for row in rows:
        x = x0
        max_lines = 1
        cells = [wrap(cell, BODY_FONT, 15, w - 8) for cell, w in zip(row, colw)]
        max_lines = max(len(cell) for cell in cells)
        for li in range(max_lines):
            x = x0
            for ci, cell in enumerate(cells):
                if li < len(cell):
                    c.drawString(x, y, cell[li])
                x += colw[ci]
            y -= 22
        y -= 10
        c.setStrokeColor(LIGHT)
        c.setLineWidth(0.75)
        c.line(x0, y + 4, W - MARGIN, y + 4)
    if say:
        say_line(c, say)
    footer(c, n, total)
    c.showPage()


SLIDES = [
    ("title", None, None, None),
    ("Problem", [
        "Dog owners need to know if the dog actually held the command, not just that it looked right in one photo.",
        "A single photo lies; a sequence with a timer does not.",
        "Real-world use: at-home training sessions.",
    ], "We train dogs at home and we cannot tell from one photo if the dog really held the command, so we built an app that watches the whole attempt."),
    ("Architecture", [
        "Phone app (CameraX, live camera)",
        "Model C finds the dog",
        "Model A classifies posture per frame (1 fps)",
        "State machine decides SUCCESS, EARLY_BREAK, or UNCERTAIN",
        "Model B (tuned Gemini, cloud) checks decisive frames and writes trainer feedback",
        "Backend on Cloud Run",
    ], "The phone does the fast work, detection and posture, and the cloud only checks the frames the verdict rests on."),
    ("Model A: our trained model", [
        "MobileNetV3Small, trained by us on dataset v4",
        "1,000 images, 250 per class; splits 626 / 139 / 235, 0 leaks",
        "Test 74.9% (176/235), val 77.7%",
        "Runs on the phone via TFLite",
        "Strongest on lying down, weakest on standing (sometimes read as sitting)",
    ], "Model A is the model we trained ourselves. It is the one that runs on the phone, so it has to be fast."),
    ("Model B: tuned Gemini", [
        "gemini-3.5-flash fine-tune, supervised, 1 epoch, adapter 4",
        "v4 retrain: job 2177832170381377536, 626 train images, finished Nov 29 in 40 min",
        "v4 test (235 images): tuned 89.4% (210/235) vs base 88.1% (207/235)",
        "v3 was 88.4% vs 86.0% on 43 images",
        "Multimodal v3 is done: tuned 13/15 vs base 13/15, a tie on 15 held-out attempts; the app still runs v2",
        "Serves only through its endpoint",
    ], "Model B is the Gemini model we fine-tuned. The retrain on v4 is new, and the gain over base is three images. The attempt-level v3 tune tied its base, so the app keeps v2."),
    ("Model C: the detector", [
        "YOLOv8n (pretrained COCO), evaluated offline",
        "81.7% on 60 photos, 58.6% on 111 video frames",
        "Weak on lying, curled, and top-down dogs",
        "The phone runs EfficientDet-Lite0 (also pretrained COCO) for the same job",
    ], "Model C only answers one question, is there a dog and where. Without it Model A would name a posture for an empty room."),
    ("The app", [
        "Live camera, single-photo mode (Ask Both Models)",
        "Sequence mode: READY gate, then Start; 1 fps sampling; verdict and feedback on screen",
        "21 state-machine unit tests",
        "Fresh APK Nov 29",
    ], "This is what you see in the demo video: pick a command, wait for READY, run the sequence, read the verdict."),
    ("table", None,
     "These are the headline numbers. Model B beats its base by three images on the same 235 photos."),
    ("Full-system evaluation", [
        "Emulator, Nov 25: all three models end to end",
        "4 of 5 attempts reached a verdict",
        "The Stand attempt never opened READY: Model A reads the standing dog as sitting",
        "Backend /health ok, both endpoints verified live",
    ], "The whole system works together on the emulator. The one failure is Model A misreading a standing dog, which the demo has to show honestly."),
    ("Failures and limits", [
        "Model A misreads some standing dogs as sitting",
        "YOLO misses lying and curled dogs",
        "The multimodal v3 tune tied its base (13/15 each), so the app still runs v2",
        "Dataset is re-hosted stock photos; standing is show-photo heavy",
        "App never ran on a physical phone before the demo",
        "No result is hidden; misses are in TESTING.md",
    ], "We are not hiding the misses. Every one of these is in the report with the numbers behind it."),
    ("Lessons learned and next", [
        "Outcome over framework: Android, not Flutter",
        "A sequence with a timer beats a single photo",
        "Next: the attempt-level video dataset (100 attempts, 6-8 dogs, dog-separated splits) after Dec 1",
        "Thanks. Code and report in the two GitHub repos.",
    ], "The lesson is simple: judge the attempt, not the photo. The dataset is the work after this course ends."),
]

TABLE_ROWS = [
    ["Model A (MobileNetV3)", "235 held-out photos", "74.9% (176/235)"],
    ["Model B tuned Gemini", "235 held-out photos", "89.4% (210/235)"],
    ["Model B base Gemini", "235 held-out photos", "88.1% (207/235)"],
    ["Model C (YOLOv8n)", "60 photos / 111 frames", "81.7% / 58.6%"],
    ["Video eval, tuned Gemini", "6 clips, 111 frames", "6/6 attempts"],
    ["Video eval, Model A", "6 clips, 111 frames", "5/6 attempts"],
    ["Live speed", "per frame", "about 3.5 s"],
]


def build():
    c = canvas.Canvas(str(OUT), pagesize=landscape(letter))
    c.setTitle("CS663 Project 2 Final Presentation, Group 5")
    c.setAuthor("Arnav Verma, Khagendra Khatri")
    total = len(SLIDES)
    for i, (title, bullets, say, *rest) in enumerate(SLIDES, 1):
        if title == "title":
            title_slide(c, i, total)
        elif title == "table":
            table_slide(c, "Evaluation results", TABLE_ROWS, say, i, total)
        else:
            slide(c, title, bullets, say, i, total)
    c.save()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
