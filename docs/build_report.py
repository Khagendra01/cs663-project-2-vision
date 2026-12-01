#!/usr/bin/env python3
"""Build the Documentation Report PDF for CS663 Project 2 (Dog Training Assistant, Group 5).

Output: docs/CS663_Project2_Results_Report_Group5.pdf (overwritten on every run).

How to run (from the root of the cs663-project-2-vision repository):

    python -m venv .venv-report
    .venv-report/bin/pip install reportlab pillow
    .venv-report/bin/python docs/build_report.py

The app repository (cs663-project-2-app) is expected next to this one
(../cs663-project-2-app); set APP_REPO=/path/to/cs663-project-2-app to point
elsewhere. It is only used for an optional consistency check; the report
builds without it.

Where the numbers come from. Numbers that live in machine-readable files in
this repository are read from those files at build time (Model A metrics and
history, dataset provenance and splits, the Nov 11 and Nov 25 video
evaluation JSON). Numbers that exist only in Markdown result files are typed
in below, each next to a comment naming the file it comes from. Nothing in
the report is estimated. On-device timing numbers come from the Android
emulator only; the report says so wherever they appear.

Fonts: Bitstream Vera (ships inside ReportLab), plus the standard Symbol font
for arrows, so the build needs no system fonts.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import reportlab
from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, XPreformatted)
from reportlab.platypus.tableofcontents import TableOfContents

# ----------------------------------------------------------------------------- paths
DOCS = Path(__file__).resolve().parent
VISION = DOCS.parent
APP = Path(os.environ.get("APP_REPO", VISION.parent / "cs663-project-2-app"))
OUT = DOCS / "CS663_Project2_Results_Report_Group5.pdf"

GF = VISION / "gemini-finetune"
MA = VISION / "model-a"
MC = VISION / "model-c"
VSL = VISION / "video-sequence-layer"
FIG_APP = DOCS / "figures" / "app"

VISION_URL = "https://github.com/Khagendra01/cs663-project-2-vision"
APP_URL = "https://github.com/Khagendra01/cs663-project-2-app"
BACKEND_URL = "https://cs663-gemini-service-917815040923.us-central1.run.app"
DEMO_URL = "https://youtu.be/-kCnFCE31_k"

# Model A test result for the pretrained model (ImageNet MobileNetV3-Small backbone frozen, only the
# new 4-class head trained, i.e. phase 1 of train_model_a.py re-run on its own and scored at its best
# epoch), on the same 235 v4 test photos. Read from model-a/pretrained_baseline.json, written by
# model-a/eval_pretrained_baseline.py. If that file is missing the report shows "-" in the Test cell
# of the phase-1 row and says the number is still to be added.
def _load_pretrained():
    p = Path(__file__).resolve().parent.parent / "model-a" / "pretrained_baseline.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    r = d["pretrained_phase1_rerun"]
    return {"correct": r["test"]["correct"], "total": r["test"]["total"], "macro_f1": r["test"]["macro_f1"],
            "per_class": r["test"]["per_class"], "best_epoch": r["best_epoch"],
            "val_best": r["val_accuracy_best_epoch"], "val_last": r["val_accuracy_last_epoch"],
            "fine_tuned": d["fine_tuned"], "source": "model-a/pretrained_baseline.md"}


MODEL_A_PRETRAINED = _load_pretrained()

# Model B tuning jobs and endpoints (gemini-finetune/results/v4-eval-2026-11-30/README.md and
# results/cloud-shell-export-2026-11-26/README.md).
B_V2_JOB = "2177832170381377536"
B_V2_ENDPOINT = "projects/917815040923/locations/us/endpoints/3106533764839243776"
B_V1_JOB = "1708100736908263424"
B_V1_ENDPOINT_ID = "514008491845746688"
V1_TAG = "earlier v1 endpoint, Job A, before the Nov 30 swap"   # label for every result measured with v1

# Cropped copies across v4 splits. The splits are by uploader, and on Commons a "(cropped)" version
# of a photo is often uploaded by a different person, so these pairs passed the source check. They
# were found by title in provenance.json and confirmed by locating each crop inside its original
# (normalised cross-correlation 0.95-0.99). (cropped image, its original)
CROP_PAIRS_V4 = [("ph_cheep_sitting_001.jpg", "ph_alexaner_patrikeev_sitting_001.jpg"),
                 ("ph_justlettersandnumbers_standing_001.jpg", "ph_antoniok_standing_002.jpg"),
                 ("ph_justlettersandnumbers_standing_002.jpg", "ph_matthallett_commonswiki_standing_001.jpg"),
                 ("ph_frei_sein_sitting_002.jpg", "ph_edumegina_sitting_001.jpg")]


def load(p):
    with open(p) as f:
        return json.load(f)


# ----------------------------------------------------------------------------- data read from files
METRICS = load(MA / "metrics.json")
HIST = load(MA / "history.json")
TEST_PRED = load(MA / "test_predictions.json")
PROV3 = load(GF / "real-data-v3" / "provenance.json")
PROV4 = load(GF / "real-data-v4" / "provenance.json")
VID_A = load(VSL / "results" / "video_predictions_model_a.json")
VID_T = load(VSL / "results" / "video_predictions_tuned.json")
NOV25 = load(VSL / "results" / "video_evaluation_nov25.json")
MANIFEST = load(VSL / "video-sequences" / "manifest.json")

N_TEST_CORRECT = sum(1 for r in TEST_PRED if r["true"] == r["pred"])
assert len(TEST_PRED) == METRICS["counts"]["test"] == 235
assert abs(N_TEST_CORRECT / len(TEST_PRED) - METRICS["test_accuracy"]) < 1e-3
PC = METRICS["per_class"]
MACRO_F1 = sum(PC[c]["f1"] for c in METRICS["class_order"]) / 4.0
CM = METRICS["confusion_matrix"]["rows_true_cols_pred"]


def split_stats(prov):
    by = Counter((r["split"], r["behaviour"]) for r in prov)
    src = defaultdict(set)
    for r in prov:
        src[r["source"]].add(r["split"])
    leaks = sum(1 for s in src.values() if len(s) > 1)
    src_per_split = Counter(next(iter(v)) for v in src.values() if len(v) == 1)
    kinds = Counter((r["kind"], r["split"]) for r in prov)
    return by, src, leaks, src_per_split, kinds


BY3, SRC3, LEAK3, SPS3, KIND3 = split_stats(PROV3)
BY4, SRC4, LEAK4, SPS4, KIND4 = split_stats(PROV4)
LIC4 = Counter(r["license"] for r in PROV4)
# LEAK3 / LEAK4 count sources (uploader or video) found in more than one split. A source count of 0
# does not mean the splits share no image content: see CROP_PAIRS_V4 above.
assert len(PROV4) == 1000 and len(PROV3) == 171 and LEAK3 == 0
PROV3_BY_FILE = {Path(r["dest"]).name: r for r in PROV3}
PROV4_BY_FILE = {Path(r["dest"]).name: r for r in PROV4}


def crop_pairs_by_title(prov):
    """Pairs of images in different splits whose Commons titles differ only by "crop"/"(cropped)"."""
    groups = defaultdict(list)
    for r in prov:
        t = re.sub(r"\.(jpe?g|png)$", "", r["title"].lower())
        t = re.sub(r"[\s_]*\(?\bcrop(ped)?\b\)?", "", t).strip(" _-")
        groups[t].append(r)
    out = set()
    for rs in groups.values():
        if any("crop" in r["title"].lower() for r in rs):
            for i, x in enumerate(rs):
                for y in rs[i + 1:]:
                    if x["split"] != y["split"]:
                        out.add(frozenset((Path(x["dest"]).name, Path(y["dest"]).name)))
    return out


CROP_SPLITS = [(PROV4_BY_FILE[c]["split"], PROV4_BY_FILE[o]["split"]) for c, o in CROP_PAIRS_V4]
assert crop_pairs_by_title(PROV4) == {frozenset(p) for p in CROP_PAIRS_V4}
assert all(a != b for a, b in CROP_SPLITS)
CROP_TEST = [c if PROV4_BY_FILE[c]["split"] == "test" else o for c, o in CROP_PAIRS_V4
             if "test" in (PROV4_BY_FILE[c]["split"], PROV4_BY_FILE[o]["split"])]
_tp = {r["file"]: r for r in TEST_PRED}
A_CLEAN_N = len(TEST_PRED) - len(CROP_TEST)
A_CLEAN_OK = N_TEST_CORRECT - sum(1 for f in CROP_TEST if _tp[f]["true"] == _tp[f]["pred"])

CLIP_VIDEO = {  # sequence id -> source id in provenance (same six Commons videos)
    "seq01_stand_africanis": "vid_africanis", "seq02_down_batumi": "vid_batumi",
    "seq03_walk_mission": "vid_mission", "seq04_down_snoring": "vid_snoring",
    "seq05_down_panting": "vid_panting", "seq06_stand_wagging_short": "vid_wagging",
}

CLASSES = ["sitting", "standing", "lying_down", "walking"]
NICE = {"sitting": "sitting", "standing": "standing", "lying_down": "lying down", "walking": "walking"}

# ----------------------------------------------------------------------------- fonts and styles
# Times New Roman (macOS system copy; Liberation Serif fallback on Linux).
FD = Path("/System/Library/Fonts/Supplemental")
if (FD / "Times New Roman.ttf").exists():
    _faces = {"TNR": "Times New Roman.ttf", "TNR-B": "Times New Roman Bold.ttf",
              "TNR-I": "Times New Roman Italic.ttf", "TNR-BI": "Times New Roman Bold Italic.ttf"}
else:
    FD = Path("/usr/share/fonts/truetype/liberation")
    _faces = {"TNR": "LiberationSerif-Regular.ttf", "TNR-B": "LiberationSerif-Bold.ttf",
              "TNR-I": "LiberationSerif-Italic.ttf", "TNR-BI": "LiberationSerif-BoldItalic.ttf"}
for _name, _file in _faces.items():
    pdfmetrics.registerFont(TTFont(_name, str(FD / _file)))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

# Black text and rules on white; no other colours.
INK = colors.black
MUTED = colors.black
ACCENT = colors.black
ACCENT_L = colors.white
RULE = colors.black
ZEBRA = colors.white
NOTE_BG = colors.white
NOTE_BD = colors.black
PHONE_C = colors.white
PHONE_B = colors.black
CLOUD_C = colors.white
CLOUD_B = colors.black

# Body text is 11 pt Times New Roman at 1.5 line spacing (leading = 1.5 x font size).
BODY = ParagraphStyle("body", fontName="TNR", fontSize=11, leading=16.5, textColor=INK,
                      spaceAfter=8, alignment=TA_JUSTIFY)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=10, leading=15, spaceAfter=6)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=16, bulletIndent=4, spaceAfter=4)
CAP = ParagraphStyle("cap", parent=BODY, fontSize=10, leading=15, textColor=MUTED,
                     spaceBefore=4, spaceAfter=12, alignment=TA_LEFT)
H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=16, leading=24, textColor=ACCENT,
                    spaceBefore=6, spaceAfter=8, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12.5, leading=18.75, textColor=INK,
                    spaceBefore=10, spaceAfter=4, keepWithNext=1)
# Tables stay a little tighter (1.25) so wide tables remain readable.
TC = ParagraphStyle("tc", fontName="TNR", fontSize=9.5, leading=11.9, textColor=INK)
TH = ParagraphStyle("th", parent=TC, fontName="TNR-B", textColor=INK)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=8.5, leading=12.75, textColor=INK)

MARGIN = 1.0 * inch
TEXT_W = letter[0] - 2 * MARGIN


def sym(s):
    """Render arrows with the Symbol font (Vera has no arrow glyphs)."""
    return s.replace("→", '<font name="Symbol">→</font>').replace("←", '<font name="Symbol">←</font>')


def P(text, style=BODY):
    return Paragraph(sym(text), style)


def B(text):
    return Paragraph(sym(text), BUL, bulletText="•")


def bullets(items):
    return [B(t) for t in items]


FIG_N = [0]
TAB_N = [0]
REFS = {}        # label -> number, filled while the story is built
REFS_PREV = {}   # labels from the previous build of the story (for forward references)


def ref(label):
    return str(REFS_PREV.get(label, REFS.get(label, "?")))


def fig_caption(text, label=None):
    FIG_N[0] += 1
    if label:
        REFS[label] = FIG_N[0]
    return P(f"<b>Figure {FIG_N[0]}.</b> {text}", CAP)


def tab_caption(text, label=None):
    TAB_N[0] += 1
    if label:
        REFS[label] = TAB_N[0]
    return P(f"<b>Table {TAB_N[0]}.</b> {text}", CAP)


def table(rows, widths, caption=None, header=True, font=None, zebra=True, raw=False, total_w=None,
          label=None):
    """rows: list of lists of str (str may contain markup). widths in inches (scaled to fit)."""
    tot = sum(widths)
    w = [x / tot * (total_w or TEXT_W) for x in widths]
    st_c = TC if font is None else ParagraphStyle("tcx", parent=TC, fontSize=font, leading=font * 1.25)
    st_h = TH if font is None else ParagraphStyle("thx", parent=TH, fontSize=font, leading=font * 1.25)
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(sym(str(c)), st_h if (header and i == 0) else st_c) for c in r])
    def styled(part, first):
        # part: rows data[first:first+len(part)]; styling uses the row's index in the full table
        tt = Table(part, colWidths=w, repeatRows=1 if (header and first == 0) else 0)
        cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                ("BOX", (0, 0), (-1, -1), 0.6, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
        if header and first == 0:
            cmds += [("LINEBELOW", (0, 0), (-1, 0), 1.0, INK)]
        if False and zebra:  # no shaded rows: black on white only
            for k in range(len(part)):
                i = first + k
                if (header and i == 0):
                    continue
                if (i % 2 == 0) == header:
                    cmds.append(("BACKGROUND", (0, k), (-1, k), ZEBRA))
        tt.setStyle(TableStyle(cmds))
        return tt

    if raw:
        return styled(data, 0)
    cap = tab_caption(caption, label) if caption else Spacer(1, 6)
    if len(rows) > 9:
        # Long tables may split across pages (the header row repeats). The last two rows go in a
        # separate table kept together with the caption, so a caption never starts a page alone.
        cut = len(data) - 2
        return [styled(data[:cut], 0), KeepTogether([styled(data[cut:], cut), cap])]
    return KeepTogether([styled(data, 0), cap])


def note(text):
    t = Table([[P(text, ParagraphStyle("n", parent=BODY, fontSize=10.5, leading=15.75, spaceAfter=0))]],
              colWidths=[TEXT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NOTE_BG),
                           ("BOX", (0, 0), (-1, -1), 0.6, NOTE_BD),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return [t, Spacer(1, 10)]


def code(text):
    # Courier is 0.6 em per character. Shrink the font for a block whose
    # longest line would otherwise run past the box's right edge.
    longest = max(len(line.rstrip()) for line in text.splitlines())
    size = min(CODE.fontSize, (TEXT_W - 14) / (0.6 * longest))
    style = ParagraphStyle("code_fit", parent=CODE, fontSize=size, leading=size * 1.5)
    t = Table([[XPreformatted(text, style)]], colWidths=[TEXT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.white),
                           ("BOX", (0, 0), (-1, -1), 0.4, RULE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return [t, Spacer(1, 6)]


def img(path, width=None, height=None, crop=None):
    """Image scaled to width (inches) or height (inches); optional crop box (l, t, r, b) in pixels."""
    path = Path(path)
    if crop:
        tmp = DOCS / "figures" / ".build_tmp"
        tmp.mkdir(parents=True, exist_ok=True)
        cp = tmp / (path.stem + "_crop_%d_%d_%d_%d.jpg" % crop)
        if not cp.exists():
            PILImage.open(path).convert("RGB").crop(crop).save(cp, quality=90)
        path = cp
    w, h = PILImage.open(path).size
    if width is not None:
        W = min(width * inch, TEXT_W)
        H = W * h / w
    else:
        H = height * inch
        W = H * w / h
    return Image(str(path), width=W, height=H)


def stacked(path, bands, total_h=None, gap=10):
    """Full-width horizontal bands (top, bottom) of a screenshot stacked into one image, with a
    thin rule between bands; white padding at the bottom up to total_h pixels. Returns the path."""
    path = Path(path)
    tmp = DOCS / "figures" / ".build_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    key = "_".join("%d-%d" % b for b in bands) + ("_h%d" % total_h if total_h else "")
    out = tmp / f"{path.stem}_stack_{key}.jpg"
    if not out.exists():
        src = PILImage.open(path).convert("RGB")
        parts = [src.crop((0, t, src.width, b)) for t, b in bands]
        h = sum(p.height for p in parts) + gap * (len(parts) - 1)
        H = max(h, total_h or 0)
        im = PILImage.new("RGB", (src.width, H), (255, 255, 255))
        y = 0
        for i, p in enumerate(parts):
            if i:
                im.paste((0, 0, 0), (0, y + gap // 2 - 1, src.width, y + gap // 2 + 1))
                y += gap
            im.paste(p, (0, y))
            y += p.height
        im.save(out, quality=90)
    return out


def fig(path, width, caption, crop=None, label=None):
    return KeepTogether([img(path, width=width, crop=crop), fig_caption(caption, label)])


def image_row(cells, caption, col_w=None, sub_style=None, label=None, valign="BOTTOM"):
    """cells: list of (flowable_image, subcaption). One row, subcaptions under each image."""
    n = len(cells)
    cw = col_w or [TEXT_W / n] * n
    ss = sub_style or ParagraphStyle("sub", parent=CAP, spaceBefore=1, spaceAfter=0, alignment=TA_CENTER)
    t = Table([[c[0] for c in cells], [Paragraph(sym(c[1]), ss) for c in cells]], colWidths=cw)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, 0), valign),
                           ("VALIGN", (0, 1), (-1, 1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
    return KeepTogether([t, fig_caption(caption, label)])


def credit(fname, version=4):
    r = (PROV4_BY_FILE if version == 4 else PROV3_BY_FILE)[fname]
    a = " ".join(r.get("artist", "").split())
    m = re.search(r"flickr\.com/people/([^/]+)/?", a)
    if m:
        a = m.group(1) + " (Flickr)"
    a = re.sub(r"^Original photo:\s*", "", a)
    a = a.split(" Modified by")[0].strip()
    a = re.sub(r",?\s*\d{4}-\d{4},?\s*photographer", "", a)
    if len(a) > 48:
        a = a[:46].rstrip() + "..."
    return f"{a or r.get('uploader', '')}, {r['license']}, Wikimedia Commons"


# ----------------------------------------------------------------------------- doc template
class ReportDoc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=letter, leftMargin=MARGIN, rightMargin=MARGIN,
                         topMargin=MARGIN, bottomMargin=MARGIN,
                         title="CS663 Project 2 - Dog Training Assistant - Documentation Report (Group 5)",
                         author="Group 5: Arnav Verma, Khagendra Khatri", **kw)
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("title", [fr], onPage=lambda c, d: None),
                               PageTemplate("body", [fr], onPage=lambda c, d: None)])
        self._bm = 0

    def beforeDocument(self):
        self._bm = 0

    def _decor(self, c, d):
        c.saveState()
        c.setFont("TNR", 7)
        c.setFillColor(MUTED)
        y = letter[1] - 0.55 * inch
        c.drawString(self.leftMargin, y, "CS663 Project 2 · Dog Training Assistant · Group 5")
        c.drawRightString(letter[0] - self.rightMargin, y, "Documentation Report · November 2026")
        c.setStrokeColor(RULE)
        c.setLineWidth(0.5)
        c.line(self.leftMargin, y - 4, letter[0] - self.rightMargin, y - 4)
        c.restoreState()

    def afterFlowable(self, f):
        lvl = getattr(f, "_toc_level", None)
        if lvl is None:
            return
        text = f._toc_text
        key = "bm%d" % self._bm
        self._bm += 1
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text, key, level=lvl, closed=False)
        self.notify("TOCEntry", (lvl, text, self.page, key))


class NumberedCanvas(rl_canvas.Canvas):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        n = len(self._saved)
        for st in self._saved:
            self.__dict__.update(st)
            if False:  # no footer or page numbers
                self.setFont("TNR", 7.5)
                self.setFillColor(MUTED)
                self.drawCentredString(letter[0] / 2, 0.45 * inch, "Page %d of %d" % (self._pageNumber, n))
            super().showPage()
        super().save()


def H(num, text, level=0, cond=None):
    full = f"{num}  {text}" if num else text
    p = Paragraph(full, H1 if level == 0 else H2)
    p._toc_level = level
    p._toc_text = f"{num}  {text}" if num else text
    if cond is None:
        cond = 1.6 if level == 0 else 1.1
    return [CondPageBreak(cond * inch), p]


# ----------------------------------------------------------------------------- architecture diagram
def arch_diagram():
    W, Hh = TEXT_W, 300
    d = Drawing(W, Hh)
    sx = W / 489.6

    def X(v):
        return v * sx

    def box(x, y, w, h, fill, stroke, title, lines, tsize=7.6, lsize=6.4):
        d.add(Rect(X(x), y, X(w), h, rx=4, ry=4, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
        cy = y + h - 12
        d.add(String(X(x + w / 2), cy, title, fontName="TNR-B", fontSize=tsize, textAnchor="middle",
                     fillColor=INK))
        for i, ln in enumerate(lines):
            d.add(String(X(x + w / 2), cy - 11 - i * 8.6, ln, fontName="TNR", fontSize=lsize,
                         textAnchor="middle", fillColor=INK))

    def arrow(pts, dashed=False, color=INK):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            ln = Line(X(x1), y1, X(x2), y2, strokeColor=color, strokeWidth=0.9)
            if dashed:
                ln.strokeDashArray = [2.5, 2]
            d.add(ln)
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        import math
        a = math.atan2(y2 - y1, X(x2) - X(x1))
        L, Wd = 5.5, 2.6
        tip = (X(x2), y2)
        b1 = (tip[0] - L * math.cos(a) + Wd * math.sin(a), tip[1] - L * math.sin(a) - Wd * math.cos(a))
        b2 = (tip[0] - L * math.cos(a) - Wd * math.sin(a), tip[1] - L * math.sin(a) + Wd * math.cos(a))
        d.add(Polygon([tip[0], tip[1], b1[0], b1[1], b2[0], b2[1]], fillColor=color, strokeColor=color,
                      strokeWidth=0.3))

    def label(x, y, text, anchor="start", size=6.1, color=MUTED, bold=False):
        d.add(String(X(x), y, text, fontName="TNR-B" if bold else "TNR", fontSize=size,
                     textAnchor=anchor, fillColor=color))

    # lanes
    d.add(Rect(X(4), 150, X(395), 146, rx=6, ry=6, fillColor=colors.white,
               strokeColor=PHONE_B, strokeWidth=0.7, strokeDashArray=[3, 2]))
    label(10, 286, "PHONE  (on device, works offline)", bold=True, color=PHONE_B, size=6.8)
    d.add(Rect(X(4), 6, X(395), 128, rx=6, ry=6, fillColor=colors.white,
               strokeColor=CLOUD_B, strokeWidth=0.7, strokeDashArray=[3, 2]))
    label(10, 124, "CLOUD", bold=True, color=CLOUD_B, size=6.8)
    for i, ln in enumerate(["Cloud Run service", "cs663-gemini-service", "(Node, us-central1);", "models on Vertex AI"]):
        label(10, 113 - i * 7.6, ln, size=5.6, color=CLOUD_B)

    # phone boxes
    bw, by, bh = 86, 170, 104
    xs = [9, 107, 205, 303]
    box(xs[0], by, bw, bh, PHONE_C, PHONE_B, "Camera / input",
        ["CameraX preview +", "ImageAnalysis", "frames made upright", "640 x 480", "capped at ~5 fps",
         "(debug: replay frames)"])
    box(xs[1], by, bw, bh, PHONE_C, PHONE_B, "Model C",
        ["EfficientDet-Lite0", "COCO, int8, MediaPipe", "is there a dog? where?", "box + score,",
         "tracked by IoU", "no dog: frame unclear"])
    box(xs[2], by, bw, bh, PHONE_C, PHONE_B, "Model A",
        ["MobileNetV3-Small", "fine-tuned by us, LiteRT", "whole frame 224 x 224", "posture + softmax",
         "counted only when", "Model C found a dog"])
    box(xs[3], by, bw, bh, PHONE_C, PHONE_B, "State machine",
        ["SequenceSession (Java)", "READY gate, majority", "of 5, 0.65 gate, timing", "break and lost rules",
         "SUCCESS / EARLY_BREAK", "/ UNCERTAIN"])
    for i in range(3):
        arrow([(xs[i] + bw, by + bh / 2), (xs[i + 1], by + bh / 2)])
    # result card (phone UI) spanning both lanes on the right
    box(406, 6, 80, 290, PHONE_C, PHONE_B, "Result card", [], tsize=7.6)
    for i, ln in enumerate(["(phone UI)", "", "verdict + time", "spoken cue +", "vibration", "",
                            "Model B status", "VERIFIED /", "DISPUTED /", "PARTLY /", "NOT CHECKED", "",
                            "coaching tip", "(or built-in tip)", "", "per-attempt log", "CSV + JSON"]):
        d.add(String(X(446), 270 - i * 9.2, ln, fontName="TNR", fontSize=6.4, textAnchor="middle",
                     fillColor=INK))
    arrow([(xs[3] + bw, by + bh / 2 + 18), (406, by + bh / 2 + 18)])

    # cloud boxes
    cy, ch = 22, 82
    box(150, cy, 118, ch, CLOUD_C, CLOUD_B, "Model B",
        ["fine-tuned gemini-3.5-flash", "Vertex endpoint (us)", "POST /api/fine-tuned-gemini",
         "JPEG crop + dataset prompt", "→ one posture word".replace("→", "returns")])
    box(278, cy, 118, ch, CLOUD_C, CLOUD_B, "Base Gemini",
        ["gemini-3-flash-preview", "Vertex (global)", "POST /api/gemini", "verdict facts + frame",
         "returns JSON coaching"])
    # state machine -> Model B (decisive frames)
    arrow([(318, by), (318, 146), (230, 146), (230, cy + ch)])
    label(234, 138, "2-3 decisive frames after the verdict", size=5.6)
    # state machine -> base Gemini
    arrow([(372, by), (372, cy + ch)])
    label(368, 112, "verdict, timeline", anchor="end", size=5.6)
    # Model B -> base Gemini (its check goes into the coaching prompt)
    arrow([(268, cy + ch / 2), (278, cy + ch / 2)])
    # Model B -> card (below cloud boxes)
    arrow([(190, cy), (190, 13), (406, 13)], color=CLOUD_B)
    # base Gemini -> card
    arrow([(396, cy + ch / 2 - 14), (406, cy + ch / 2 - 14)], color=CLOUD_B)
    # READY tie-break: Model C crop -> Model B (dashed)
    arrow([(122, by), (122, cy + 18), (150, cy + 18)], dashed=True)
    for i, ln in enumerate(["dashed: READY tie-break,", "one crop when Model A", "is unsure for 2 s"]):
        label(10, 76 - i * 7.6, ln, size=5.6)
    for i, ln in enumerate(["Cloud steps never", "change the verdict;", "offline: NOT CHECKED"]):
        label(10, 46 - i * 7.6, ln, size=5.6, color=INK)
    return d


# ----------------------------------------------------------------------------- content helpers
def pct(a, b):
    return f"{a}/{b} = {100.0 * a / b:.1f}%"


def seq_rows_nov11():
    a = {s["id"]: s for s in VID_A["sequences"]}
    t = {s["id"]: s for s in VID_T["sequences"]}
    rows = [["Sequence (frames)", "Expected", "Model A verdict (frames right)", "Tuned Gemini v1 verdict (frames right)"]]
    for m in MANIFEST:
        sid = m["id"]
        sa, st = a[sid], t[sid]
        na = sum(1 for f in sa["frames"] if f["correct"])
        nt = sum(1 for f in st["frames"] if f["correct"])
        def v(s):
            r = s["verdict"]
            if r == "SUCCESS":
                return f"SUCCESS, held {s['held_s']:.1f} s"
            if "never established" in s["reason"]:
                return "<b>UNCERTAIN</b>, target never established"
            return f"UNCERTAIN, held {s['held_s']:.1f} s of {m['target_duration_s']} s"
        rows.append([f"{sid.replace('_', ' ', 1).split(' ')[0]} {m['behaviour_throughout'].replace('_', ' ')} ({m['n_frames']})",
                     m["expected_verdict"], f"{v(sa)} ({na}/{len(sa['frames'])})",
                     f"{v(st)} ({nt}/{len(st['frames'])})"])
    return rows


def seq_rows_nov25():
    rows = [["Clip", "App command shape", "Model A", "Tuned Gemini (v1)", "Human labels", "All as holds (A / tuned / labels)"]]
    for s in NOV25["sequences"]:
        src = s["sources"]
        shape = ("Down: reach in 3 s, hold 0.6 s" if s["command"] == "down"
                 else f"{s['command'].capitalize()}: hold {s['target_duration_s']} s")
        def v(k):
            app = src[k]["app"]
            r = app["verdict"]
            if r == "SUCCESS":
                return "SUCCESS" + ("" if s["command"] == "down" else f", held {app['held_s']:.1f} s")
            if "never established" in app["reason"]:
                return "UNCERTAIN (never established)"
            return f"UNCERTAIN (held {app['held_s']:.1f} s)"
        hold = " / ".join(src[k]["steps"]["app_numbers_hold_clip_time"]["verdict"].replace("UNCERTAIN", "UNC.")
                          .replace("SUCCESS", "SUCC.") for k in ("model_a", "tuned", "ground_truth"))
        rows.append([s["id"].split("_")[0], shape, v("model_a"), v("tuned"), v("ground_truth"), hold])
    return rows


# ----------------------------------------------------------------------------- story
def build():
    S = []

    # ---------------- title page
    S.append(Spacer(1, 1.3 * inch))
    S.append(P("CS663 Computer Vision · Project 2", ParagraphStyle("k", parent=BODY, fontSize=10,
                                                                  textColor=MUTED, alignment=TA_CENTER)))
    S.append(Spacer(1, 6))
    S.append(P("Dog Training Assistant", ParagraphStyle("t", fontName="TNR-B", fontSize=28, leading=34,
                                                        textColor=ACCENT, alignment=TA_CENTER)))
    S.append(P("Documentation Report", ParagraphStyle("t2", fontName="TNR", fontSize=15, leading=20,
                                                      textColor=INK, alignment=TA_CENTER, spaceAfter=4)))
    S.append(P("Data documentation · Model results · System documentation",
               ParagraphStyle("t3", parent=BODY, fontSize=11, leading=16.5, textColor=MUTED, alignment=TA_CENTER)))
    S.append(Spacer(1, 0.45 * inch))
    tp = [["Group", "Group 5"],
          ["Members", "Arnav Verma, Khagendra Khatri"],
          ["Course", "CS663 Computer Vision, Fall 2026, California State University, East Bay (Prof. Lynne Grewe)"],
          ["Date", "November 2026"],
          ["Repository 1: mobile app + backend", f'<link href="{APP_URL}" color="#000000">{APP_URL}</link>'],
          ["Repository 2: models, data, evaluation", f'<link href="{VISION_URL}" color="#000000">{VISION_URL}</link>'],
          ["Live backend (Cloud Run)", BACKEND_URL],
          ["Demonstration video", f'<link href="{DEMO_URL}" color="#000000">{DEMO_URL}</link> (Section 13)']]
    t = Table([[P(f"<b>{a}</b>", TC), P(b, TC)] for a, b in tp], colWidths=[1.95 * inch, TEXT_W - 1.95 * inch])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                           ("BACKGROUND", (0, 0), (0, -1), ACCENT_L)]))
    S.append(t)
    S.append(Spacer(1, 0.35 * inch))
    S.append(P("The two repositories call themselves GitHub B (app) and GitHub A (vision) in their own "
               "README files; this report uses the course's numbering above. Kokila Ganesan, a co-author of the "
               "proposal, was a member of Group 5 until Nov 19, 2026.",
               ParagraphStyle("tn", parent=SMALL, textColor=MUTED, alignment=TA_CENTER)))
    S.append(Spacer(1, 0.25 * inch))
    S.append(P("Where results were measured: model accuracy on held-out image test splits; the integrated "
               "app on the <b>Android emulator only</b> (Apple-silicon Mac, Pixel 10 Pro system image), replaying "
               "the project's video clips. The app has not yet been run on a physical phone, so every on-device "
               "timing or frame-rate number in this report is an emulator number.",
               ParagraphStyle("tn2", parent=SMALL, alignment=TA_CENTER)))
    S.append(NextPageTemplate("body"))
    S.append(PageBreak())

    # ---------------- TOC
    S.append(P("Contents", H1))
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("toc0", fontName="TNR-B", fontSize=11, leading=16.5, leftIndent=0,
                                      firstLineIndent=0, spaceBefore=2.2),
                       ParagraphStyle("toc1", fontName="TNR", fontSize=10.5, leading=15.75, leftIndent=16,
                                      firstLineIndent=0, textColor=MUTED)]
    toc.dotsMinLevel = 0
    toc.tableStyle = TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                 ("RIGHTPADDING", (0, 0), (-1, -1), 0)])
    S.append(P("Where the course's required items are: <b>Data documentation</b>: Section 4. "
               "<b>Model results</b> (training, validation and test results, metrics, graphs, successful and "
               "failure examples): Sections 5-7 and 10. <b>Base vs fine-tuned Gemini</b>: Sections 6.3-6.4. "
               "<b>System documentation</b>: Sections 1-13, in the order the course lists them.", SMALL))
    S.append(Spacer(1, 6))
    S.append(toc)
    S.append(PageBreak())

    # ================================================================ 1 overview
    S += H("1", "Project Overview")
    S.append(P("<b>Problem.</b> Amateur dog trainers and pet owners struggle to time rewards and to notice the "
               "moment a dog breaks a sustained command such as Sit, Down or Stay. A reward that comes late, or "
               "after the dog has already moved, sends the dog a confusing signal. "
               "<b>Users:</b> dog owners and amateur trainers working with one dog at home or outdoors. "
               "<b>Why computer vision:</b> whether a dog held a posture is a visual question asked over time; the "
               "camera lets the trainer keep both hands and their attention on the dog."))
    S.append(P("<b>What the system does.</b> The owner props the phone up facing the dog, picks a command (Sit, "
               "Down, Stand, Stay or Walk; for Stay also the posture; for Stand, Stay and Walk a duration of 5, 10 "
               "or 20 s) and taps START once the app "
               "says READY. The app watches the attempt and answers <b>SUCCESS</b>, <b>EARLY_BREAK</b> (with the "
               "second the dog broke) or <b>UNCERTAIN</b> (it could not see well enough to judge, which is never "
               "reported as a success or a failure). It speaks and vibrates at the verdict, has the fine-tuned "
               "Gemini model re-check the frames the verdict rests on, and shows one coaching tip."))
    S.append(P("<b>The three models</b>, each with a job the others cannot do:"))
    S += bullets([
        "<b>Model C</b> (pretrained EfficientDet-Lite0, on the phone) answers <i>is there a dog, and where?</i> "
        "Model A has no \"no dog\" class and would name a posture even for an empty room, so no frame is judged "
        "unless Model C found a dog.",
        "<b>Model A</b> (MobileNetV3-Small fine-tuned by us, on the phone) gives the posture of every frame fast "
        "enough to time a 0.6 s hold.",
        "<b>Model B</b> (gemini-3.5-flash with a multimodal image + text supervised fine-tune by us on Vertex AI, "
        "in the cloud; deployed version v2, trained on dataset v4) scored higher on its own "
        "held-out image test (89.4% vs Model A's 74.9% on the same 235 v4 photos) "
        "but takes seconds per call, so it checks the verdict's decisive frames after the attempt "
        "instead of producing the verdict. Base Gemini (gemini-3-flash-preview) writes the coaching text.",
    ])
    S.append(P("A temporal state machine on the phone turns the per-frame labels into one verdict. It is the part "
               "that makes this more than recognition: it smooths labels, gates on confidence, applies the response "
               "window and hold timers, and decides between a real break and a dog that was simply not visible."))
    glance = [["Component", "Test", "Result", "Where measured"],
              ["Model A (MobileNetV3-Small, dataset v4)", "235 held-out photos",
               f"{pct(N_TEST_CORRECT, 235)}, macro-F1 {MACRO_F1:.3f}; val {METRICS['val_accuracy']:.1%}"
               + (f"; pretrained (frozen backbone) {pct(MODEL_A_PRETRAINED['correct'], MODEL_A_PRETRAINED['total'])}"
                  if MODEL_A_PRETRAINED else ""),
               "offline, CPU"],
              ["Model B vs base gemini-3.5-flash (dataset v4)", "235 held-out photos",
               "tuned 210/235 = 89.4% vs base 207/235 = 88.1%", "Vertex AI, Nov 30"],
              ["Model B v3, multimodal attempts", "15 held-out attempts (unseen videos)",
               "tuned 13/15 = 86.7% vs base 13/15 = 86.7% (a tie)", "Vertex AI, Nov 30"],
              ["Model C offline (YOLOv8n)", "60 held-out photos / 111 clip frames",
               "dog found 81.7% / 58.6%", "offline, CPU"],
              ["Model C in the app (EfficientDet-Lite0)", "111 clip frames (rule tuned on them; not held out, "
               "Section 4.3)", "dog found 96% (dog/cat only: 61%)", "offline, app's model file"],
              ["State machine", "21 Java + 42 Python unit tests", "all pass", "JVM / Python"],
              ["Offline video pipeline", "6 real clips (not held out, Section 4.3)",
               f"Model A 5/6 verdicts; tuned Gemini 6/6 ({V1_TAG})", "Python, Nov 11 and Nov 25"],
              ["Full system (all three models)", "5 replayed attempts, Nov 25",
               f"4/5 expected verdicts; Model B VERIFIED on all 4 verdicts ({V1_TAG})", "<b>Android emulator only</b>"],
              ["Full system, deployed Model B v2", "1 replayed attempt (seq05, Stay lying 5 s), Nov 30",
               "SUCCESS, held 5.0 s; Model B v2 VERIFIED 2/2", "<b>Android emulator only</b>"],
              ["On-device time per frame (C + A + crop)", "4 full attempts",
               "median 94-149 ms, p90 128-335 ms", "<b>Android emulator only</b>"]]
    S.append(table(glance, [1.9, 1.45, 2.25, 1.2], "Results at a glance. Sources are given in the sections below."))
    S += note("<b>Status, stated plainly.</b> The app is built (repository 1, main branch) and runs end to end on the "
              "Android emulator with all three models and the live backend. It has <b>not yet run on a physical "
              "phone or with a live dog</b>. The demonstration video (Section 13) shows the app on the emulator judging "
              "recorded training attempts in replay mode. All "
              "imagery in datasets v1-v4 is openly licensed stock, not the group's own dogs.")

    S += H("1.1", "Team contributions", 1)
    contrib = [["Member", "Main technical contributions", "Commits on main (app / vision), Nov 30"],
               ["Arnav Verma",
                "Repository 1: the on-device three-model app (CameraX frame loop, Model C EfficientDet-Lite0 gate and "
                "IoU tracker, Model A on LiteRT, the SequenceSession state machine with 21 JUnit tests, Model B "
                "decisive-frame check on the result card), the Gradle wrapper build, the app README and the offline "
                "Model C / Model A checks in eval/. Repository 2: the Python port of the app's rules (42 tests), the "
                "Nov 25 video re-evaluation, the pretrained-vs-fine-tuned Model A test comparison, this report's build "
                "script and the Nov 30 close-out doc fixes.",
                "5 / 3"],
               ["Khagendra Khatri",
                "The proposal; datasets v1-v4 (collection scripts, contact-sheet checks, provenance, Vertex JSONL); Model B tuning "
                "(v1 = Job A on dataset v3, v2 on dataset v4, v3 = the attempt-level tune on 62 of 88 YouTube attempts) and the base vs tuned evaluations; the Nov 30 backend swap to v2; Model A "
                "training on v4; the YOLOv8n study for Model C; the Cloud Run backend; the first Android app and the "
                "Nov 11 Python state machine and video sequence layer; the scenario corpus; TESTING.md, METHODOLOGY.md "
                "and JOURNEY.md.",
                "7 / 31"],
               ["Kokila Ganesan (member until Nov 19)", "Co-author of the proposal.", "-"]]
    S.append(table(contrib, [1.3, 4.4, 1.1], "Contributions by member, from the commit history of both repositories."))

    # ================================================================ 2 architecture
    S += H("2", "System Architecture")
    S.append(P("Figure 1 shows the integrated system. Attempt scoring runs on the phone. The cloud is used for optional "
               "READY assistance (tie-break calls, at most one every 6 s, while Model A is unsure) and for post-verdict "
               "checks (Model B on the 2-3 decisive frames, then one coaching call); cloud results annotate the verdict "
               "but never change it. The verdict therefore never waits on the network."))
    S.append(KeepTogether([arch_diagram(), fig_caption(label="f_arch", text=
        "System architecture. Top box: on the phone; bottom box: cloud. Solid arrows are the per-attempt data flow; the dashed "
        "arrow is the optional READY tie-break. Model B's check is also passed to base Gemini so the coaching text "
        "can mention it.")]))
    S += H("2.1", "Processing steps and information passed between components", 1)
    S += bullets([
        "<b>Preprocessing.</b> CameraX frames are rotated upright (also when the phone is held in landscape) and "
        "analysed at most every 180 ms (a cap of about 5 fps). Model A gets the whole frame resized to 224×224; "
        "Model B gets a crop around Model C's box padded by 15% and encoded as JPEG (quality 85, longest side 640).",
        "<b>Tracking.</b> The tracked dog is the box that overlaps the previous one (IoU ≥ 0.2) or, failing that, "
        "the one whose centre is close. If the detector misses, the box is held for up to 1 s for display only; "
        "those frames count as unclear, never as judged.",
        "<b>Why Model A reads the whole frame and not Model C's crop.</b> Measured with the app's own model files: "
        "on Model A's 235 held-out test images the whole image scored 75.3% and the padded crop 68.5% (walking "
        "43/62 vs 17/62); on the 111 clip frames 73.9% vs 62.2% (Table " + ref("t_crop") + "). Model A was trained on whole photos.",
        "<b>After the verdict</b>, the phone sends Model B the decisive frames (target reached, first wrong posture, "
        "last frame) and sends base Gemini the verdict, held time, break time, a thinned posture timeline, Model B's "
        "status and the decisive frame.",
    ])
    S += H("2.2", "Per-model specification", 1)
    spec = [["Model", "Purpose", "Input", "Output", "Where it runs", "Customization", "Next step"],
            ["<b>C</b>: EfficientDet-Lite0 (COCO, int8), MediaPipe Tasks",
             "Is a dog in view, and where? Without a dog no frame is judged, so an empty room cannot open READY or "
             "\"hold\" a Stay", "One upright camera frame (640×480)", "Boxes + score + COCO label",
             "Phone, every analysed frame", "Pretrained, not fine-tuned. Accept rule chosen on our clips: \"dog\" "
             "≥ 0.25, or cat/horse/sheep/cow/bear ≥ 0.30",
             "Dog found → Model A's reading counts; box → overlay, tracking, and the crop Model B checks"],
            ["<b>A</b>: MobileNetV3-<br/>Small (ImageNet backbone), LiteRT",
             "Posture of the dog on every frame, fast enough for timing", "Whole frame resized to 224×224 RGB, "
             "0-255", "sitting / standing / lying_down / walking + softmax confidence", "Phone, every analysed frame",
             "Fine-tuned by us on dataset v4 (626 training images)", "State machine (confidence < 0.65 → unclear frame)"],
            ["<b>B</b>: gemini-3.5-<br/>flash, multimodal (image + text) supervised fine-tune (Vertex AI), v2",
             "(1) Re-check the 2-3 decisive frames of the verdict; (2) READY tie-break when Model A is unsure 2 s",
             "One JPEG crop + the dataset prompt", "One posture word", "Cloud: Vertex endpoint via Cloud Run",
             "Fine-tuned by us on dataset v4 (626 training images)",
             "VERIFIED / DISPUTED / PARTLY CHECKED / NOT CHECKED on the card; also given to base Gemini"],
            ["(base) gemini-3-<br/>flash-preview", "Coaching text only; told the verdict and told not to re-judge it",
             "Verdict facts, timeline, Model B status, decisive frame", "JSON: evidence_summary, coaching_tip, caution",
             "Cloud: Vertex (global) via Cloud Run", "None (prompted)", "Coaching card; built-in tip on error"]]
    S.append(table(spec, [0.95, 1.25, 0.95, 1.2, 0.8, 1.15, 1.1],
                   "Model specification table in the course's format (sources: repository 1 README and the Java sources "
                   "<i>DogDetector</i>, <i>PostureClassifier</i>, <i>VisionPipeline</i>, <i>SequenceActivity</i>, "
                   "<i>GeminiClient</i>).", font=6.9))
    S += H("2.3", "Application logic: the temporal state machine", 1)
    S.append(P("<i>SequenceSession.java</i> (repository 1) is the state machine the app runs; "
               "<i>video-sequence-layer/state_machine.py</i> (repository 2) was brought to the same rules on Nov 25 "
               "(branch report-and-python-port) and is used for offline evaluation. Times are in seconds, so the rules hold at any frame rate."))
    rules = [["Rule", "Value", "Effect"],
             ["READY gate", "starting posture stable 0.6 s on ≥ 3 detected frames",
              "START is refused until then (\"START (waiting)\"); a long press overrides it and is logged"],
             ["Starting posture", "Sit: standing · Down: sitting · Stand: standing · Stay: the chosen posture · Walk: none",
              "Matches the proposal's command set"],
             ["Command shape: Sit, Down", "reach target within 3.0 s, then hold 0.6 s",
              "Dog clearly in another posture at the deadline → EARLY_BREAK (failed command); unclear at the deadline → UNCERTAIN"],
             ["Command shape: Stand, Stay, Walk", "reach within 2.0 s settle grace, then hold the target duration",
              "Durations 5 / 10 / 20 s (picker)"],
             ["Smoothing", "majority of the last 5 confident labels", "One wrong frame cannot flip the judged posture"],
             ["Confidence gate", "Model A softmax < 0.65 → unclear frame", "Plays the proposal's \"Undefined\" role"],
             ["Break", "a smoothed non-target run must last 0.6 s",
              "Break time = first frame after the last raw target frame, not the lagged smoothed flip"],
             ["Lost / unclear", "no dog or no confident label for 1.5 s → UNCERTAIN",
              "Unless ≥ 2 consecutive wrong raw frames came first: then EARLY_BREAK at the first wrong frame"],
             ["Unclear share", "> 40% unclear frames → UNCERTAIN", "Checked when the attempt ends"],
             ["Reach time", "first raw target frame of the confirmed run", "Removes the smoother's lag from the timer"]]
    S.append(table(rules, [1.25, 2.4, 3.15], "State machine rules as implemented (SequenceSession.java; same values in "
                                            "state_machine.py and in video_evaluation_nov25.json)."))

    # ================================================================ 3 installation
    S += H("3", "Installation / Setup")
    S += H("3.1", "Using the app", 1)
    S += bullets([
        "Android 7.0 (API 24) or newer, 64-bit or 32-bit ARM CPU (arm64-v8a, armeabi-v7a; MediaPipe ships no x86 "
        "build), a camera, and internet for the two Gemini steps. Models C and A run offline.",
        "No accounts or keys: the backend is deployed and its URL is prefilled (editable) in the app.",
        "The APK is a debug build made from source (Section 3.2). The file <i>DogBackendLab.apk</i> in the root of "
        "repository 1 is the old v1 build and does not contain this version.",
        "Point the phone at the dog side-on with the whole dog in frame, pick the command, wait for READY, tap START, "
        "then give the command. <i>Share log</i> exports the attempt's per-frame CSV and JSON summary; "
        "<i>Model lab</i> runs one photo through C and A on the phone and puts tuned Model B next to the Gemini 3 "
        "Flash model used for coaching (gemini-3-flash-preview). That model is not Model B's tuning base "
        "(gemini-3.5-flash), so Model lab is a side-by-side view, not the base vs tuned test of Section 6.3.",
    ])
    S += H("3.2", "Building the app", 1)
    S += code("cd cs663-project-2-app/android-app\n"
              "export JAVA_HOME=\"/Applications/Android Studio.app/Contents/jbr/Contents/Home\"   # any JDK 17-21\n"
              "export ANDROID_HOME=\"$HOME/Library/Android/sdk\"   # your Android SDK; needs SDK Platform 35\n"
              "./gradlew assembleDebug testDebugUnitTest\n"
              "# -> app/build/outputs/apk/debug/app-debug.apk ; 21 SequenceSession unit tests")
    S.append(P("<i>local.properties</i> (which holds <i>sdk.dir</i>) is not in the repository, so a terminal build from a "
               "fresh clone stops with \"SDK location not found\" unless ANDROID_HOME is set as above or the project has "
               "been opened once in Android Studio, which writes that file. Install Android SDK Platform 35 with the "
               "Android Studio SDK Manager first."))
    S.append(P("Gradle 8.7, Android Gradle Plugin 8.5.2, compileSdk 35, minSdk 24, targetSdk 34, Java 17. Both "
               "<i>.tflite</i> files ship uncompressed in <i>app/src/main/assets/</i> "
               "(<i>efficientdet_lite0.tflite</i>, 4.6 MB; <i>model_a_posture.tflite</i>, 1.95 MB, byte-identical to "
               "<i>model-a/model_a.tflite</i> in repository 2)."))
    S += H("3.3", "Backend", 1)
    S.append(P("Nothing to run: Cloud Run service <i>cs663-gemini-service</i> is live at " + BACKEND_URL +
               ". To run it locally or redeploy it (needs Vertex AI access to the Google Cloud project):"))
    S += code("cd cs663-project-2-app/cloud-run-backend\n"
              "npm install\n"
              "MOCK_MODE=true npm start        # local stub replies, flagged mock:true; port 8080\n"
              "./deploy.sh                     # gcloud run deploy --source . (project, region, endpoint as defaults)")
    S += H("3.4", "Python environments for training and evaluation (repository 2)", 1)
    env = [["Task", "Needs"],
           ["State machine tests, offline re-run, scenario checks", "Python 3 standard library only"],
           ["Model A training and the Model A video driver", "TensorFlow / Keras (CPU is enough; training took about 7 min)"],
           ["Model C offline evaluation", "ultralytics 8.4.210, torch 2.15.0, yolov8n.pt (COCO)"],
           ["App-side offline checks (repository 1, eval/)", "mediapipe, ai-edge-litert, pillow, numpy"],
           ["Gemini evaluation and the live video driver", "google-genai and access to the Google Cloud project; the live driver calls the backend"],
           ["This report", "reportlab, pillow"]]
    S.append(table(env, [3.0, 3.8], "Software needed per task."))

    # ================================================================ 4 data
    S += H("4", "Data")
    S.append(P("All imagery in datasets v1-v4 is openly licensed stock from Wikimedia Commons (CC0, CC BY, CC BY-SA, public domain), "
               "credited per image in <i>provenance.json</i>. None of it shows the group's own dogs. Every candidate "
               "was looked at on a contact sheet before it got a label; titles and search results were not trusted. "
               "There are four posture classes: sitting, standing, lying down, walking."))
    ver = [["Version", "Images", "Built", "Used for", "Location (repository 2)"],
           ["v1", "37 video frames, 3 classes", "Oct 26-27", "pilot only", "gemini-finetune/real-data/"],
           ["v2", "110 (73 photos, 37 video frames)", "Oct 27", "superseded", "gemini-finetune/real-data-v2/"],
           ["<b>v3</b>", "<b>171</b> (134 photos, 37 video frames)", "Oct 27", "<b>Earlier Model B</b> (v1, Job A, Oct 29-30) fine-tune and its base vs tuned test",
            "gemini-finetune/real-data-v3/, real-jsonl-v3/"],
           ["<b>v4</b>", "<b>1,000</b> (963 photos, 37 video frames), 250 per class", "Nov 10",
            "<b>Model A</b> and the deployed <b>Model B</b> (v2, job Nov 29): training, validation, test; Model C photo "
            "sample", "gemini-finetune/real-data-v4/, real-jsonl-v4/"],
           ["Video clips", "6 clips, 111 frames at 2 fps", "Nov 10", "Sequence evaluation, emulator replay, Model C recall",
            "video-sequence-layer/video-sequences/"],
           ["Scenario corpus", "180 synthetic label streams + advice", "Nov 10", "Model B feedback corpus (not used by the deployed tune)",
            "gemini-finetune/model-b-scenarios/"]]
    S.append(table(ver, [0.75, 1.6, 0.68, 1.8, 2.17], "Datasets in the project (gemini-finetune/real-dataset.md, provenance files)."))

    S += H("4.1", "Collection, labelling and format", 1)
    S += bullets([
        "<b>Collection.</b> Scripts query Commons categories and searches (<i>download_candidates.py</i>, "
        "<i>download_round3.py</i>, <i>download_sitting2.py</i> for v1-v3; <i>collect_v4*.py</i> for v4). The v4 "
        "collector keeps only CC / public-domain JPEGs of at least 500×320 and drops duplicates by title and "
        "perceptual hash, also against v3. Video frames come from six Commons videos via <i>extract_frames.py</i>.",
        "<b>Verification.</b> v4 started from 2,880 raw candidates (sitting 520, standing 520, lying down 520, walking "
        "1,320). Each was viewed on a 30-image contact sheet (<i>make_sheets_v4.py</i>) and dropped unless it showed "
        "one clear dog plainly in the labelled posture (dropped: running, statues and paintings, other animals, "
        "packs, tiny dogs). Verified keeps: sitting 284, standing 424, lying down 219, walking 235. "
        "<i>assemble_v4.py</i> took 250 per class round-robin across uploaders; no unverified image pads a class.",
        "<b>Format.</b> JPEG, 640 px wide, stored as <i>real-data-vN/&lt;source&gt;/&lt;class&gt;/&lt;file&gt;.jpg</i>. "
        "Labels are the folder name and the provenance record (title, URL, licence, artist, uploader, split). For "
        "Gemini tuning, each image is one Vertex AI JSONL record: the image (Cloud Storage URI) and the fixed prompt "
        "<i>\"Look at the image of the dog. What is the dog doing? Answer with exactly one of: sitting, standing, "
        "lying down, walking.\"</i>, with the label as the model's answer.",
        "<b>Preprocessing</b> is model-specific: Model A resizes to 224×224 and augments in training only (horizontal "
        "flip, rotation 0.08, zoom 0.10, brightness 0.15); Gemini receives the stored JPEG.",
    ])
    S += H("4.2", "Splits and leak checks", 1)
    S.append(P("Splits are made <b>by source</b> (photo uploader or video), never by shuffling images, so no source "
               "appears in two splits. The counts below are recomputed from the provenance files when this report is "
               "built, including the source check."))
    pair_txt = "; ".join(f"{c.rsplit('.', 1)[0]} ({PROV4_BY_FILE[c]['split']}) is a crop of {o.rsplit('.', 1)[0]} "
                         f"({PROV4_BY_FILE[o]['split']})" for c, o in CROP_PAIRS_V4)
    S.append(P(f"<b>Cropped copies across splits.</b> Splitting by uploader does not catch a photo that a second "
               f"person re-uploaded as a crop, and v4 has {len(CROP_PAIRS_V4)} such pairs: {pair_txt}. They were found "
               "by title in <i>provenance.json</i> and confirmed by locating each crop inside its original image. "
               f"{len(CROP_TEST)} of the 235 test images are affected, and in two of those pairs the other copy is in "
               "validation, which Model A used only for early stopping and best-weight selection and Model B only as the tuning job's validation "
               f"set. Without those {len(CROP_TEST)} test images Model A scores {pct(A_CLEAN_OK, A_CLEAN_N)} "
               f"(vs {pct(N_TEST_CORRECT, 235)} on all 235). Model B's per-image results are not in the repository, so "
               "its score without them is not given. A re-split that removes these pairs is left for after Dec 1."))
    rows = [["Split", "sitting", "standing", "lying down", "walking", "Total", "Sources", "Photos / video frames"]]
    for sp in ("train", "validation", "test"):
        n = [BY4[(sp, c)] for c in CLASSES]
        rows.append([sp, *map(str, n), str(sum(n)), str(SPS4[sp]), f"{KIND4[('photo', sp)]} / {KIND4[('video', sp)]}"])
    rows.append(["<b>v4 total</b>", *[f"<b>{sum(BY4[(s, c)] for s in ('train', 'validation', 'test'))}</b>" for c in CLASSES],
                 f"<b>{len(PROV4)}</b>", f"<b>{len(SRC4)}</b>", f"{sum(v for (k, _), v in KIND4.items() if k == 'photo')} / "
                 f"{sum(v for (k, _), v in KIND4.items() if k == 'video')}"])
    S.append(table(rows, [1.0, 0.7, 0.7, 0.8, 0.7, 0.6, 0.7, 1.4],
                   f"Dataset v4 (Models A and B). Sources in more than one split: <b>{LEAK4}</b> of {len(SRC4)}; "
                   f"image content shared across splits: <b>{len(CROP_PAIRS_V4)}</b> cropped-copy pairs (see text)."))
    rows = [["Split", "sitting", "standing", "lying down", "walking", "Total", "Sources"]]
    for sp in ("train", "validation", "test"):
        n = [BY3[(sp, c)] for c in CLASSES]
        rows.append([sp, *map(str, n), str(sum(n)), str(SPS3[sp])])
    rows.append(["<b>v3 total</b>", *[f"<b>{sum(BY3[(s, c)] for s in ('train', 'validation', 'test'))}</b>" for c in CLASSES],
                 f"<b>{len(PROV3)}</b>", f"<b>{len(SRC3)}</b>"])
    S.append(table(rows, [1.0, 0.75, 0.75, 0.85, 0.75, 0.7, 0.75],
                   f"Dataset v3 (earlier Model B, Job A). Sources in more than one split: <b>{LEAK3}</b>. All 37 video "
                   "frames are in train; the 43 test images are all photos."))
    lic_photo = [(k, v) for k, v in LIC4.most_common() if not k.startswith("see ")]
    n_vid_lic = sum(v for k, v in LIC4.items() if k.startswith("see "))
    top_lic = ", ".join(f"{k} {v}" for k, v in lic_photo[:6])
    rest = lic_photo[6:]
    rest_txt = ", ".join(f"{k} {v}" for k, v in rest[:3])
    assert sum(v for _, v in lic_photo) + n_vid_lic == len(PROV4)
    S.append(P(f"<b>Licences (v4).</b> {top_lic}; {sum(v for _, v in rest)} more images under {len(rest)} other CC / "
               f"public-domain variants ({rest_txt}, and {len(rest) - 3} with 1-3 images each); the {n_vid_lic} v1 video "
               "frames carry the licences of their source videos (listed in real-dataset.md). Full credit for every image is in <i>real-data-v4/provenance.json</i>; "
               "images reproduced in this report are credited in their captions."))

    S += H("4.3", "Video clips used for sequence testing", 1)
    vrows = [["Clip", "Source video (Commons), licence", "Frames", "Behaviour", "Command, target",
              "Source video's split"]]
    v4split = {s: next(iter(v)) for s, v in SRC4.items()}
    for m in MANIFEST:
        vid = CLIP_VIDEO[m["id"]]
        in3 = "v3 " + next(iter(SRC3[vid]))
        in4 = "v4 " + v4split[vid]
        vrows.append([m["id"].split("_")[0], f"{m['source_video'].rsplit('.', 1)[0]}, {m['license']}",
                      str(m["n_frames"]), m["behaviour_throughout"].replace("_", " "),
                      f"{m['command']}, {m['target_duration_s']} s", f"{in3}; {in4}"])
    S.append(table(vrows, [0.47, 3.1, 0.52, 0.76, 0.85, 1.1],
                   "The six clips (2 fps; 10-12 s, seq06 3.6 s) and the dataset split of each source video "
                   "(provenance files)."))
    S += note("<b>Overlap with training data.</b> The clips were cut from the same six Commons videos that supplied "
              "the 37 video frames of v1-v4. The earlier v1 Model B (Job A) was trained on v3, where all six videos are "
              "in the <b>training</b> split, so every clip result measured with the v1 endpoint (Nov 11 and Nov 25) is "
              "on videos it had seen. The deployed v2 Model B and Model A are both trained on v4, where the three "
              "lying-down videos (Batumi, Snoring, Panting) are in training and the other three (Africanis, Mission, "
              "Wagging) are in the test split. Results on the clips are therefore not held-out results for any of "
              "these models, and the accept rule of Model C was also chosen on these clips. "
              "The held-out numbers are the image test splits in Sections 5-7.")
    S += H("4.4", "Limitations and potential biases", 1)
    S += bullets([
        "Open stock imagery, not the group's dogs and not real training sessions; no clip contains a genuine break.",
        "Standing is show-photo heavy (stacked show dogs were the cleanest standing source); walking includes two "
        "historical gait-study frame sets (about 50 near-duplicate frames of two dogs), kept within one split.",
        "Split by source is not split by dog identity: open-data dog identity cannot be verified, so the test sets "
        "contain unseen sources, not proven unseen dogs.",
        "Four classes only: no Jump images were found, and \"Undefined\" is handled by the confidence gate.",
        "Breed, viewpoint and lighting were not balanced; dogs that are lying flat, curled up or seen from above "
        "are rarer in photos than in phone video, which shows in Model C's results (Section 7).",
    ])
    # ================================================================ 5 Model A
    S += H("5", "Model A Specs: student fine-tuned MobileNetV3-Small")
    p1, p2 = METRICS["phase1"], METRICS["phase2"]
    spec = [["Item", "Value"],
            ["Architecture", "Keras MobileNetV3Small, ImageNet weights, include_top=False → global average pooling → "
                             f"dropout {METRICS['dropout']} → dense 4 (softmax). The backbone contains its own rescaling "
                             "layer, so the model takes raw 0-255 pixels."],
            ["Input / output", "224×224×3 float32, 0-255 / probabilities for sitting, standing, lying_down, walking"],
            ["Data", f"Dataset v4 as split in provenance.json: train {METRICS['counts']['train']}, validation "
                     f"{METRICS['counts']['validation']}, test {METRICS['counts']['test']} (test evaluated once, at the end)"],
            ["Phase 1", f"backbone frozen, Adam lr {p1['lr']}, up to {p1['max_epochs']} epochs, early stopping on val "
                        f"accuracy (patience 4, best weights restored); ran {p1['epochs_run']}"],
            ["Phase 2", f"top {p2['unfrozen_top_layers']} backbone layers unfrozen (BatchNorm frozen), Adam lr {p2['lr']}, "
                        f"up to {p2['max_epochs']} epochs (patience 3); ran {p2['epochs_run']}"],
            ["Other", f"batch {METRICS['batch_size']}, seed {METRICS['seed']}, sparse categorical cross-entropy, augmentation "
                      "flip / rotation 0.08 / zoom 0.10 / brightness 0.15, CPU only"],
            ["Export", "model_a.keras (4.3 MB) and model_a.tflite (float16, 1.95 MB); the TFLite file was checked to "
                       "load and to agree with Keras on a held-out image (tflite_check.json). The app runs this exact file."],
            ["Code", "model-a/train_model_a.py (produces every file in model-a/)"]]
    S.append(table(spec, [1.1, 5.7], "Model A specification (model-a/metrics.json, train_model_a.py)."))
    S += H("5.1", "Training, validation and test results", 1)
    a, va, l, vl = HIST["accuracy"], HIST["val_accuracy"], HIST["loss"], HIST["val_loss"]
    e1 = HIST["epochs_phase1"]
    mp = MODEL_A_PRETRAINED
    p1_test = (f"{mp['correct'] / mp['total']:.3f} ({mp['correct']}/{mp['total']}), best epoch {mp['best_epoch']}"
               if mp else "-")
    res = [["Point", "Train accuracy", "Train loss", "Validation accuracy", "Validation loss", "Test accuracy"],
           [f"End of phase 1 (epoch {e1}): pretrained backbone frozen", f"{a[e1-1]:.3f}", f"{l[e1-1]:.3f}",
            f"{va[e1-1]:.3f}", f"{vl[e1-1]:.3f}", p1_test],
           [f"End of phase 2 (epoch {len(a)})", f"{a[-1]:.3f}", f"{l[-1]:.3f}", f"{va[-1]:.3f}", f"{vl[-1]:.3f}",
            f"<b>{METRICS['test_accuracy']:.3f}</b> ({N_TEST_CORRECT}/235)"]]
    S.append(table(res, [1.6, 0.9, 0.8, 1.1, 1.0, 1.4], label="t_ares", caption=
                   "Model A results (history.json, metrics.json"
                   + (f", {mp['source']}" if mp else "") + "). Training numbers are Keras running averages with "
                   "augmentation and dropout active. The phase-1 row is the pretrained backbone with only the new "
                   "head trained" + (f". Its train and validation numbers are from the last phase-1 epoch ({e1}); its "
                                     f"test score is from the best phase-1 epoch ({mp['best_epoch']}, validation "
                                     f"{mp['val_best']:.3f}), whose weights early stopping restored and phase 2 started "
                                     "from, scored by a re-run of phase 1 that reproduced the original log."
                                     if mp else "; its test score is to be added.")))
    S.append(fig(MA / "curves.png", 5.1, label="f_curves", caption="Model A accuracy (left) and loss (right), train vs validation, over all 23 epochs; "
                                          "the dashed line marks the start of fine-tuning (model-a/curves.png)."))
    S.append(P(f"The gap between train ({a[-1]:.3f}) and validation ({va[-1]:.3f}) accuracy at the end, with validation "
               "loss between 0.69 and 0.79 through phase 2, shows the model starting to overfit 626 images; early stopping "
               "kept the best validation weights."))
    S += H("5.2", "Metrics on the held-out test split", 1)
    pcr = [["Class", "Precision", "Recall", "F1", "Support"]]
    for c in CLASSES:
        pcr.append([NICE[c], f"{PC[c]['precision']:.3f}", f"{PC[c]['recall']:.3f}", f"{PC[c]['f1']:.3f}", str(PC[c]["support"])])
    pcr.append(["<b>macro average</b>", f"{sum(PC[c]['precision'] for c in CLASSES)/4:.3f}",
                f"{sum(PC[c]['recall'] for c in CLASSES)/4:.3f}", f"<b>{MACRO_F1:.3f}</b>", "235"])
    cmrows = [["true \\ predicted", *[NICE[c] for c in CLASSES]]]
    for i, c in enumerate(CLASSES):
        cmrows.append([NICE[c], *[(f"<b>{v}</b>" if i == j else str(v)) for j, v in enumerate(CM[i])]])
    t1 = Table([[table(pcr, [1.1, 0.7, 0.6, 0.6, 0.6], raw=True, total_w=TEXT_W * 0.53),
                 img(MA / "confusion.png", width=2.75)]], colWidths=[TEXT_W * 0.56, TEXT_W * 0.44])
    t1.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    REFS["t_perclass"] = TAB_N[0] + 1
    REFS["f_cm"] = FIG_N[0] + 1
    S.append(KeepTogether([t1, P(f"<b>Table {TAB_N[0]+1}</b> (left). Per-class metrics, test split. "
                                 f"<b>Figure {FIG_N[0]+1}</b> (right). Confusion matrix, rows true, columns predicted "
                                 "(model-a/confusion.png).", CAP)]))
    TAB_N[0] += 1
    FIG_N[0] += 1
    S.append(P(f"Lying down is the most reliable class (F1 {PC['lying_down']['f1']:.3f}). The errors are the postures "
               f"that look alike in one frame: standing called sitting ({CM[1][0]}) or walking ({CM[1][3]}); walking called "
               f"sitting ({CM[3][0]}) or standing ({CM[3][1]}). Sitting has high recall but low precision because other "
               f"postures fall into it. The proposal's target of macro-F1 ≥ 0.80 was <b>missed</b> ({MACRO_F1:.3f})."))
    n_major = max(PC[c]["support"] for c in CLASSES)
    if mp:
        f1_txt = f", macro-F1 {mp['macro_f1']:.3f}" if mp.get("macro_f1") is not None else ""
        ft = mp["fine_tuned"]
        assert ft["correct"] == N_TEST_CORRECT and abs(ft["macro_f1"] - MACRO_F1) < 5e-4
        S.append(P(f"<b>Pretrained vs fine-tuned.</b> The ImageNet model on its own predicts 1,000 object classes and "
                   "has no posture classes, so the smallest model that can be scored on this task is the ImageNet "
                   "MobileNetV3-Small backbone, frozen, with only the new 4-class head trained (phase 1). We re-ran "
                   "phase 1 on its own with the same seed, split, augmentation and callbacks; its log matched the "
                   "original phase-1 log for all 15 epochs, and early stopping again restored epoch "
                   f"{mp['best_epoch']}. That pretrained model scored {pct(mp['correct'], mp['total'])}{f1_txt} on the "
                   f"same 235 test images ({mp['source']}). After fine-tuning the top backbone layers, Model A scored "
                   f"{pct(N_TEST_CORRECT, 235)}, macro-F1 {MACRO_F1:.3f}: {N_TEST_CORRECT - mp['correct']} more test "
                   f"photos right. Always answering the largest class would score {pct(n_major, 235)}."))
        cmp_rows = [["Class (test support)", "Pretrained recall", "Fine-tuned recall", "Pretrained F1", "Fine-tuned F1"]]
        for c in CLASSES:
            a_, b_ = mp["per_class"][c], ft["per_class"][c]
            cmp_rows.append([f"{NICE[c]} ({a_['support']})", f"{a_['recall']:.3f} ({a_['correct']}/{a_['support']})",
                             f"{b_['recall']:.3f} ({b_['correct']}/{b_['support']})", f"{a_['f1']:.3f}", f"{b_['f1']:.3f}"])
        cmp_rows.append(["<b>All 235</b>", f"<b>{mp['correct'] / mp['total']:.3f}</b> ({mp['correct']}/{mp['total']})",
                         f"<b>{N_TEST_CORRECT / 235:.3f}</b> ({N_TEST_CORRECT}/235)",
                         f"{mp['macro_f1']:.3f} (macro)", f"{MACRO_F1:.3f} (macro)"])
        S.append(table(cmp_rows, [1.5, 1.3, 1.3, 1.0, 1.0], label="t_apre", caption=
                       "Model A, pretrained (frozen ImageNet backbone, new head only) vs fine-tuned, on the 235 v4 test "
                       "photos (model-a/pretrained_baseline.md, pretrained_baseline.json). Of the 17 extra correct "
                       "photos, 9 are sitting and 5 walking; standing gains 2 and lying down 1."))
    else:
        S.append(P("<b>Pretrained vs fine-tuned.</b> The test score of the pretrained model (ImageNet backbone frozen, "
                   "only the new head trained, end of phase 1) is to be added; Table " + ref("t_ares") + " shows its "
                   f"validation accuracy. For scale, always answering the largest class would score {pct(n_major, 235)}."))
    S += H("5.3", "Successful examples", 1)
    succ = [("ph_presto808_sitting_001.jpg", "sitting", 0.999), ("ph_adventurous36_standing_002.jpg", "standing", 0.999),
            ("ph_nicole_qowens_lying_down_001.jpg", "lying_down", 1.000), ("ph_chyah_walking_002.jpg", "walking", 1.000)]
    cells = []
    for f, c, conf in succ:
        r = PROV4_BY_FILE[f]
        cells.append((img(GF / r["dest"], height=1.15),
                      f"true {NICE[c]} → <b>{NICE[c]}</b> {conf:.3f}<br/>{credit(f)}"))
    S.append(image_row(cells, label="f_asucc", caption="Model A successes on held-out v4 test photos (model-a/sample_predictions.md #1, #4, #7, #8)."))
    S += H("5.4", "Failure examples and why they happen", 1)
    fail = [("ph_jason_nlw_sitting_001.jpg", "sitting", "walking", 0.991),
            ("ph_basile_morin_standing_001.jpg", "standing", "lying_down", 0.968),
            ("ph_wolfmann_walking_001.jpg", "walking", "sitting", 0.983)]
    cells = []
    for f, c, pr, conf in fail:
        r = PROV4_BY_FILE[f]
        cells.append((img(GF / r["dest"], height=1.15),
                      f"true {NICE[c]} → <b>{NICE[pr]}</b> {conf:.3f}<br/>{credit(f)}"))
    S.append(image_row(cells, label="f_afail", caption="Model A failures on held-out v4 test photos, kept on purpose (sample_predictions.md #3, #5, "
                              "#10). All three are confident, which the 0.65 gate cannot catch."))
    S.append(P("Why: a single frame of a dog mid-stride, standing still, or sitting upright can share almost the same "
               "silhouette; the training set has only 150-176 images per class with uneven viewpoints, and standing is "
               "dominated by show-ring photos. The same weakness appears on video: all 20 frames of the standing "
               "Africanis dog (seq01) were called sitting with confidence 0.77-0.95, and all 7 frames of the wagging "
               "dog (seq06) walking (Section 10.2, and the app screenshot in Figure " + ref("f_guifail") + ")."))
    S += H("5.5", "Model A input on the phone: whole frame vs Model C crop", 1)
    crop = [["Model A input", "Test photos (235)", "Confident ≥ 0.65", "Acc. when confident", "walking (62)",
             "Clip frames (111)", "standing clip frames (27)"],
            ["<b>whole image</b>", "<b>75.3%</b>", "85%", "80.5%", "43/62", "<b>73.9%</b>", "0/27"],
            ["Model C crop, pad 0.15", "68.5%", "80%", "75.4%", "17/62", "62.2%", "4/27"],
            ["Model C crop, pad 0.35", "70.2%", "83%", "76.3%", "26/62", "65.8%", "1/27"],
            ["Model C crop, pad 0.6", "73.2%", "86%", "78.7%", "36/62", "71.2%", "0/27"],
            ["mean of whole + crop 0.15", "74.9%", "75%", "81.2%", "36/62", "71.2%", "0/27"]]
    S.append(table(crop, [1.6, 0.95, 0.9, 0.95, 0.8, 0.9, 1.1], label="t_crop", caption=
                   "Whole frame vs crop, with the app's detector, accept rule, crop maths and Model A file "
                   "(repository 1, eval/model_a_crop_vs_full.md). Model C found the dog in 223/235 images and 107/111 "
                   "frames; images with no dog use the whole-frame answer in every row. 75.3% here vs the stored 74.9% "
                   "is the same model with a different resize library (PIL bilinear vs TensorFlow); both are as measured."))

    # ================================================================ 6 Model B
    S += H("6", "Model B Gemini Fine-Tuning Specs")
    # values typed from gemini-finetune/results/tuned-results.md, base-results.md, submission-attempt2-draft.md
    spec = [["Item", "Value"],
            ["Base model", "gemini-3.5-flash"],
            ["Method / platform", "Multimodal (image + text) supervised fine-tuning on Vertex AI, Google Cloud project "
                                  "cs663-dog-training, region us-central1"],
            ["Tuning job", "Job v2, 2177832170381377536: created Nov 29, 2026 9:31 AM PT, finished Nov 29 10:10 AM PT (about 40 min). Earlier model: Job A, 1708100736908263424 (v3, Oct 29-30, about 17 h)"],
            ["Hyperparameters", "1 epoch, learning-rate multiplier 1.0, adapter size 4"],
            ["Training data", "Dataset v4 JSONL: train 626, validation 139 (single image + fixed prompt → one label); test 235 held out"],
            ["Tuned model", "projects/917815040923/locations/us/models/1267270713895550976@1"],
            ["Serving", "Only through its deployed endpoint projects/917815040923/locations/us/endpoints/3106533764839243776 "
                        "with client location us; the model resource name returns 404 (checked in us-central1, global, us)"],
            ["Called by", "POST /api/fine-tuned-gemini on the Cloud Run backend; body {prompt, imageBase64, mimeType} → {text}"],
            ["Role in the app", "Re-checks the 2-3 decisive frames of each verdict; READY tie-break when Model A is unsure for 2 s "
                                "(at most once every 6 s)"],
            ["Code", "gemini-finetune/: build_jsonl.py, assemble_v4.py, upload_to_gcs.sh; the v4 evaluation script "
                     "results/cloud-shell-export-2026-11-26/tuned_eval_us.py (used for both base and tuned); results in "
                     "gemini-finetune/results/v4-eval-2026-11-30/"]]
    S.append(table(spec, [1.2, 5.6], "Model B specification (gemini-finetune/results/v4-eval-2026-11-30/, "
                                     "cloud-run-backend/index.js)."))
    S.append(P("<b>Note:</b> the Cloud Run backend now serves the v2 endpoint (revision cs663-gemini-service-00003-rms); "
               "TUNED_ENDPOINT is projects/917815040923/locations/us/endpoints/3106533764839243776, swapped Nov 30, 2026 "
               "at 01:08 AM PT after v2 won the v4 comparison, 210/235 = 89.36% against v1's 208/235 = 88.51%. "
               "That v1 score is not a held-out score: 38 of the 235 v4 test photos (32 from v3 train, 6 from v3 "
               "validation) are byte-identical to images v1 was tuned on, so the v2 vs v1 comparison favours v1. The "
               "base vs v2 comparison of Section 6.3 is clean: no v4 test image is byte-identical to a v4 training or "
               "validation image (the cropped copies of Section 4.2 are a separate, smaller issue)."))
    S.append(P("<b>What was tuned.</b> Model B is a multimodal (image + text) supervised fine-tune of gemini-3.5-flash on "
               "the 626 v4 training images: each record is one photo plus the fixed text prompt, with the posture word "
               "as the answer. It is not the attempt-level tune the proposal planned (command, posture timeline, 3-5 "
               "crops and a JSON verdict per training attempt), because only 6 licensed clips exist, far too few "
               "attempts to tune on. The tune was redone on Nov 29 (job v2 on dataset v4, replacing Job A on v3), again "
               "in single-image form. The attempt-format tune was run separately on Nov 30 as v3 (Section 6.4), on "
               "62 training attempts from a set of 88 cut from public YouTube videos; it tied its base model on 15 held-out attempts and is not "
               "the model in the app. The sequence "
               "reasoning in the app comes from the state machine, and the JSON contract exists only in the runtime "
               "coaching step."))
    S += H("6.1", "Training and validation", 1)
    S.append(P("The tuning job ran one epoch over the 626 training records, with the 139 validation records as its "
               "validation set. Job v2's training and validation loss values are not stored in either repository yet, so "
               "no tuning curves are shown for it; the evaluation of Model B is the held-out test comparison below. For "
               "the earlier v1 model (Job A on v3) the values read off the Vertex console are in "
               f"<i>results/cloud-shell-export-2026-11-26/tuning_curves_{B_V1_JOB}.txt</i> (at the end of its one "
               "epoch: train loss 0.263, validation loss 0.347, train accuracy 0.949, validation accuracy 0.966)."))
    S += H("6.2", "Test results", 1)
    S.append(P("235 held-out v4 photos (sitting 62, standing 49, walking 62, lying down 62), the exact training prompt, strict "
               "exact-match scoring (the reply must be exactly one label; a sentence counts as invalid). Measured Nov 30, "
               "2026."))
    S += H("6.3", "Base vs fine-tuned Gemini", 1)
    bt = [["Model", "Strict accuracy", "Invalid / error", "sitting (62)", "standing (49)", "walking (62)", "lying down (62)"],
          ["Base gemini-3.5-flash", "207/235 = 88.1%", "8", "60/62", "48/49", "37/62", "62/62"],
          ["<b>Fine-tuned (Model B, v2)</b>", "<b>210/235 = 89.4%</b>", "2*", "62/62", "48/49", "38/62", "62/62"]]
    S.append(table(bt, [1.75, 1.1, 0.85, 0.7, 0.8, 0.75, 0.95],
                   "Base vs fine-tuned Gemini on the same 235 v4 images (gemini-finetune/results/v4-eval-2026-11-30/). "
                   "*The tuned model's 2 non-answers are 1 invalid reply and 1 API error (429 RESOURCE_EXHAUSTED on a "
                   "standing image, counted incorrect, not retried)."))
    cm = [["true \\ predicted", "sitting", "standing", "walking", "lying down", "invalid"],
          ["sitting", "60 / 62", "0 / 0", "0 / 0", "0 / 0", "2 / 0"],
          ["standing", "0 / 0", "48 / 48", "0 / 0", "0 / 0", "1 / 1"],
          ["walking", "1 / 2", "18 / 20", "37 / 38", "1 / 1", "5 / 1"],
          ["lying down", "0 / 0", "0 / 0", "0 / 0", "62 / 62", "0 / 0"]]
    S.append(table(cm, [1.3, 0.9, 0.9, 0.9, 0.9, 0.9], "Confusion matrices, base / tuned (rows true)."))
    S.append(P("The gain is three images: sitting +2 (60/62 to 62/62) and walking +1 (37/62 to 38/62); standing is tied "
               "at 48/49 and lying down at 62/62. The gain is in output format, not in recognition: the base model gave "
               "8 non-answers (replies that were not exactly one label) and 20 wrong labels, the tuned model 2 "
               "non-answers (1 invalid reply, 1 API error) and 23 wrong labels. Both models miss the same standing/walking "
               "pair: the tuned model reads walking as standing 20 times, the base 18 times. The tuned model's standing "
               "non-answer is a 429 rate-limit error on one image, counted incorrect and not retried. The tuned model also outscores Model A "
               "on images (89.4% vs 74.9%) on the same 235-image test set. The earlier v1 model (Job A, dataset v3), "
               "before the Nov 30 swap, scored 38/43 = 88.4% vs base gemini-3.5-flash 37/43 = 86.0% on the 43-image v3 "
               "test split (gemini-finetune/results/tuned-results.md, base-results.md). For reference, base "
               "gemini-3-flash-preview scored 40/43 = 93.0% on that same earlier v3 test; it was not re-measured on v4 "
               "and is a different base model, not the tuning base."))
    S += H("6.4", "Multimodal fine-tune v3: whole attempts", 1)
    S.append(P("On Nov 30 we also ran the tune the proposal actually describes: whole attempts, not single images. "
               "The data is 88 labelled attempts from 21 public YouTube dog-training videos (22 source IDs; sit01 and stay01 are the same video) (DOWN 49, SIT 10, "
               "STAY 29; verdicts SUCCESS 50, EARLY_BREAK 29, UNCERTAIN 9; 1,079 frames at 1 fps, 25 of them unclear). "
               "The split is by source video, so the 15 test attempts come from videos the model never saw in training: "
               "train 62, validation 11, test 15. The job (4661016509550690304, display name dog-training-gemini-v3) ran "
               "1 epoch, adapter size 4, learning-rate multiplier 1.0, on 62 training examples, and finished in about "
               "20 minutes (created 12:35 PM PT, succeeded 12:55 PM PT) for 897,573 billable tokens, about $9. "
               "The tuned model is projects/917815040923/locations/us/models/5626755153190191104@1, served at endpoint "
               "projects/917815040923/locations/us/endpoints/4234122521542131712. v3 is the third Model B tune, "
               "after v1 (Job A, dataset v3) and v2 (dataset v4); it is not trained on dataset v3."))
    v3t = [["Model", "Held-out attempts", "Correct"],
           ["Base gemini-3.5-flash", "15 (9 SUCCESS, 6 EARLY_BREAK)", "13/15 = 86.7%"],
           ["<b>Fine-tuned v3 (attempts)</b>", "15 (9 SUCCESS, 6 EARLY_BREAK)", "<b>13/15 = 86.7%</b>"]]
    S.append(table(v3t, [2.0, 2.6, 1.4],
                   "Base vs fine-tuned v3 on the same 15 held-out attempts (gemini-finetune/attempts-youtube/datasets/; "
                   "per-attempt JSONs in gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/)."))
    S.append(P("It is a tie. The tuned model missed down06_attempt05 and down06_attempt06, both times calling an "
               "EARLY_BREAK a SUCCESS; the base model missed down06_attempt03 and down06_attempt06. Both were wrong "
               "on down06_attempt06, and the tuned model fixed the base model's down06_attempt03 error while the base "
               "model got down06_attempt05 right. There were no errors and no retries in the eval. The app still runs "
               "v2, not v3: v3 takes a whole attempt (many frames plus the attempt prompt) while the app's live mode "
               "sends single frames, and a tie is no reason to risk the live demo for a swap. The honest limit is the "
               "size of the test: 15 attempts is small, and one attempt either way is noise. SIT is thin at 10 attempts "
               "in the whole set, and 25 of the 1,079 frames are unclear."))
    S += H("6.5", "Successful and failure examples", 1)
    ex = [("ph_doggiebreath_lying_down_001.jpg", "true lying down → <b>\"lying down\"</b> (correct)"),
          ("ph_acabashi_standing_001.jpg", "true standing → <b>\"walking\"</b> (wrong; base also wrong)"),
          ("ph_sardaka_walking_002.jpg", "true walking → <b>\"standing\"</b> (wrong)"),
          ("ph_f_standing_002.jpg", "true standing → <b>\"Based on the image, the dog is **standing**.\"</b> (invalid format)")]
    cells = [(img(GF / PROV3_BY_FILE[f]["dest"], height=1.15), f"{t}<br/>{credit(f, 3)}") for f, t in ex]
    S.append(image_row(cells, label="f_bex", caption="Earlier v1 model (Job A, dataset v3) on held-out v3 test photos, "
                              "Oct 30: one success and three failures (tuned-results.md spot checks). The per-image files of "
                              "the v4 run are not in the repository; its confusion matrix shows the same main failure "
                              "(walking read as standing)."))
    S.append(P("Why: the two wrong labels are the standing/walking pair, where one frame cannot show motion; the format "
               "failures are the base model's habit of answering in a sentence, which one epoch of tuning did not "
               f"fully overwrite. On the video clips the tuned model ({V1_TAG}) read 110 of 111 frames correctly, "
               "including both standing clips that defeat Model A, but its training set contains frames of all six "
               "source videos (Section 4.3), so that number does not show generalisation. The clips have not been "
               "re-run frame by frame with the v2 endpoint."))
    S += H("6.6", "Model B at runtime", 1)
    S.append(P(f"In the four Nov 25 emulator attempts that reached a verdict (Section 10.3; {V1_TAG}), Model B answered "
               "every key frame and supported every verdict: VERIFIED 2/2, 2/2, 2/2 and 3/3, at 2.7-4.8 s per call. In "
               "the separate Nov 25 replay session shown in Figure " + ref("f_guicards") + " (also the emulator and the "
               "v1 endpoint), its five calls took 3.1-8.3 s and again agreed with both verdicts. In the constructed break "
               "(Nov 25, v1 endpoint) it said <i>standing</i> on the two break frames where Model A said <i>sitting</i>: "
               "right where Model A was wrong. The verdict was still correct (the dog left lying down either way), so the "
               "check agreed with the verdict while exposing the wrong Model A label in the log. With the deployed v2 "
               "endpoint, the Nov 30 emulator smoke test of the main build (Stay lying 5 s on seq05) gave SUCCESS, held "
               "5.0 s, Model B VERIFIED 2/2 at 6.4-6.8 s per frame, and a coaching tip in 3.2 s. Model B never changes a "
               "verdict; a contradiction is shown as DISPUTED."))

    # ================================================================ 7 Model C
    S += H("7", "Additional Models Specs (Model C)")
    S.append(P("Model C is a pretrained COCO object detector, used without fine-tuning, as the course allows. Two detectors "
               "were used for two purposes: <b>YOLOv8n</b> was the proposal's choice and was evaluated offline in "
               "repository 2; <b>EfficientDet-Lite0</b> is the one in the app, because MediaPipe Tasks ships it ready for "
               "Android (int8, 4.6 MB)."))
    cs = [["Item", "YOLOv8n (offline evaluation)", "EfficientDet-Lite0 (in the app)"],
          ["Weights", "yolov8n.pt, COCO (ultralytics release)", "efficientdet_lite0.tflite, COCO, int8"],
          ["Runtime", "ultralytics 8.4.210, torch 2.15.0, CPU", "MediaPipe Tasks ObjectDetector 0.10.26.1, on the phone"],
          ["Dog rule", "COCO class 16 (dog), confidence ≥ 0.25",
           "\"dog\" ≥ 0.25, or cat/horse/sheep/cow/bear ≥ 0.30 (EfficientDet often labels real dogs as other four-legged animals)"],
          ["Output used", "boxes and crops (model-c/outputs/)", "gate (dog present?), tracked box for the overlay, crop for Model B"],
          ["Code", "model-c/detect_dogs.py, results.md", "DogDetector.java; eval/model_c_recall.py (repository 1)"]]
    S.append(table(cs, [1.0, 2.6, 3.2], "Model C specification."))
    S += H("7.1", "YOLOv8n offline results", 1)
    yo = [["Set", "Images", "With ≥ 1 dog", "Detection rate", "Mean confidence"],
          ["v4 test sample (seed 42, from the 235 test photos)", "60", "49", "<b>81.7%</b>", "0.759"],
          ["Video clip frames", "111", "65", "<b>58.6%</b>", "0.667"]]
    S.append(table(yo, [2.9, 0.8, 1.0, 1.0, 1.1], "YOLOv8n detection (model-c/results.md)."))
    S.append(P("Failure modes, from looking at every missed frame: top-down or rotated views (seq02, a portrait video of a "
               "dog flat on dark pavement, 17/20 missed); curled dogs seen from behind (seq04 frames 10-20); extreme "
               "close-ups; dogs cut off by the frame edge; small distant dogs; and plain flicker (seq01 frame 7 found at "
               "0.94, the near-identical frame 16 missed). 12 images held two dogs, so a consumer must track one box, "
               "which the app's tracker does. Gating the app on a dog-only rule (YOLOv8n 58.6%, EfficientDet dog/cat "
               "61%) would miss many frames. The app uses EfficientDet-Lite0 because MediaPipe ships it for Android, "
               "and widens the accept rule (96% on the same clips, which were also used to choose it)."))
    S += H("7.2", "EfficientDet-Lite0 (the app's detector): accept-rule recall, offline", 1)
    rec = [["Clip", "Frames", "Dog / cat only", "Widened rule (four-legged)"],
           ["seq01 standing, Africanis", "20", "15%", "95%"], ["seq02 lying, Batumi", "20", "85%", "95%"],
           ["seq03 walking, Mission", "24", "67%", "96%"], ["seq04 lying, Snoring", "20", "60%", "95%"],
           ["seq05 lying, Panting", "20", "70%", "100%"], ["seq06 standing, Wagging", "7", "86%", "100%"],
           ["<b>All</b>", "<b>111</b>", "<b>61%</b>", "<b>96%</b>"]]
    S.append(table(rec, [2.4, 0.8, 1.3, 2.3], "Share of frames in which the app's detector found the dog; every frame contains "
                                              "a dog (repository 1, eval/model_c_recall_results.md). The rule was chosen on "
                                              "these same frames, so this is a tuning result, not a held-out one."))
    S.append(P("The cost of the widened rule: a real cat or other four-legged pet in view could be taken as \"the dog\"; the "
               "tracker keeps following the first animal it locked onto."))

    # ================================================================ 8 GUI
    S += H("8", "Mobile Application GUI + Specs")
    S.append(P("One training screen (<i>SequenceActivity</i>) carries the whole flow: live preview with the tracked box and "
               "posture label, command / posture / duration pickers, START and STOP, a status line and progress bar, and the "
               "result card. A second screen (<i>Model lab</i>) runs a single photo through C and A and puts tuned "
               "Model B next to the Gemini 3 Flash model used for coaching. The course asks that the user can start the task, see that processing is happening, receive "
               "the result and recover when the system cannot decide; Figures " + ref("f_guiflow") + "-" + ref("f_guifail")
               + " show each of these."))
    # status text under each panel is transcribed from the same screenshot
    shots = [("01_waiting_for_ready.jpg", "1. START (waiting): needs the starting posture<br/><i>\"Waiting for the "
              "starting posture: lying down (now: lying down).\"</i>"),
             ("02_attempt_running.jpg", "2. Attempt running: held 0.5 / 5.0 s<br/><i>\"Holding lying down · "
              "t = 1.0 s · 2 frames judged on the phone\"</i>"),
             ("03_holding_3s.jpg", "3. Holding: 3.0 / 5.0 s, progress bar<br/><i>\"Holding lying down · t = 3.5 s · "
              "7 frames judged on the phone\"</i>"),
             ("04_success_banner.jpg", "4. SUCCESS banner at the verdict<br/><i>\"Attempt finished: SUCCESS. Get "
              "the dog back into the starting posture to go again.\"</i>")]
    # preview (rows 88-878) + status block below the buttons; pickers and buttons left out
    status_end = {"01_waiting_for_ready.jpg": 1244, "02_attempt_running.jpg": 1215,
                  "03_holding_3s.jpg": 1215, "04_success_banner.jpg": 1244}
    flow = [(img(stacked(FIG_APP / f, [(88, 878), (1100, status_end[f])], total_h=944), width=1.62), t)
            for f, t in shots]
    S.append(image_row(flow, label="f_guiflow", caption=
                       "Attempt flow, Stay: lying down for 5 s, on the seq02 (Batumi) clip. Each panel is the camera "
                       "preview and, below the rule, the status line under the START button (pickers and buttons cut "
                       "out); the label under each panel repeats its status text. Android emulator, debug replay mode feeding the stored project frames; the fps and "
                       "per-model ms shown on the preview are emulator numbers. Box colour: green = Model A confident "
                       "(orange = unsure, yellow = detector briefly lost the dog)."))
    S.append(image_row(
        [(img(stacked(FIG_APP / "05_success_card_modelB_coaching.jpg", [(936, 1528)], total_h=675), width=3.15),
          "SUCCESS card: timing, frames judged, Model B VERIFIED 2/2, coaching tip"),
         (img(stacked(FIG_APP / "07_early_break_card_modelB.jpg", [(878, 1553)], total_h=675), width=3.15),
          "EARLY_BREAK card: first wrong posture at 1.5 s, Model B VERIFIED 3/3")],
        "Result cards (lower part of the screen; emulator). The left card is the seq02 attempt of Figure "
        + ref("f_guiflow") + "; its closing coaching note runs under the phone's navigation bar and is left out. The right "
        "card is the constructed break clip (seq05 lying frames followed by seq01 standing frames, not a real break): "
        "Model B sees <i>standing</i> on the break frames where Model A says <i>sitting</i>. These two attempts come "
        "from a separate replay session on Nov 25 (" + V1_TAG + "), so their on-device latencies and Model B "
        "call times (3.1-8.3 s) differ from Table " + ref("t_fullsys") + ".", label="f_guicards", valign="TOP"))
    S.append(KeepTogether([Table([[img(FIG_APP / "06_break_model_a_misreads_standing.jpg", height=2.45),
                                   [P("<b>Recovering when the system is unsure or wrong.</b>", BODY)] + bullets([
                                       "Unclear frames (no dog, low confidence) are shown as such and lead to UNCERTAIN, "
                                       "with a re-run tip (\"move the phone so the whole dog is in frame...\"), never a "
                                       "fake success or failure.",
                                       "If the backend is unreachable the verdict still shows, marked NOT CHECKED, with a "
                                       "built-in coaching tip.",
                                       "If Model B contradicts the verdict on a decisive frame, the card says DISPUTED.",
                                       "A long press on START overrides the READY gate (logged), for a dog the gate cannot "
                                       "confirm.",
                                       "The screenshot shows the limit of this: Model A reads the standing Africanis dog as "
                                       "<i>sitting 96%</i>. A confident wrong label passes the 0.65 gate, so a Stand "
                                       "attempt with this dog never reaches READY (Section 10.3)."])]],
                                 colWidths=[1.7 * inch, TEXT_W - 1.7 * inch],
                                 style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
                           fig_caption("Failure on screen (emulator, break clip): Model A labels a standing dog sitting.",
                                       "f_guifail")]))
    S += H("8.1", "App specifications and code structure", 1)
    app = [["Item", "Value"],
           ["Platform", "Native Android, Java 17; package com.cs663.dogbackend, version 2.0 (versionCode 2); debug build"],
           ["Android", "minSdk 24, targetSdk 34, compileSdk 35; ABIs arm64-v8a, armeabi-v7a; 16 KB page-size aligned"],
           ["Libraries", "CameraX 1.4.2, MediaPipe tasks-vision 0.10.26.1, LiteRT 1.4.0, AndroidX; JUnit 4.13.2"],
           ["Frame loop", "one analysis thread owns all model state; ≥ 180 ms between analysed frames (≤ ~5 fps); 640×480 upright frames"],
           ["Cues", "text-to-speech and vibration at READY, GO, target reached and verdict"],
           ["Logging", "per-attempt CSV (box, both Model A readings, state machine input, per-stage latency) + JSON summary"],
           ["Network", "HTTP to the backend, 10 s connect / 25 s read timeout; each cloud reply is tagged with the attempt's "
                       "generation number so a late reply cannot land on a newer attempt's card"]]
    S.append(table(app, [1.1, 5.7], "App specification (android-app/app/build.gradle and Java sources, repository 1)."))
    code_t = [["Class", "Responsibility"],
              ["SequenceActivity", "Training screen: camera, analysis thread, READY gate, attempt life cycle, cloud checks, result card, replay mode"],
              ["VisionPipeline", "Per frame: Model C → track one dog → padded crop for Model B → Model A on the whole frame"],
              ["DogDetector / PostureClassifier", "Model C (MediaPipe, accept rule) / Model A (LiteRT, 224×224 RGB 0-255)"],
              ["SequenceSession", "Time-based state machine (Section 2.3); 21 JUnit tests in SequenceSessionTest"],
              ["GeminiClient", "Both Gemini endpoints: timeouts, error classes, mock detection, label parsing"],
              ["OverlayView, Cues, FrameLog", "Box and label overlay; speech and vibration; CSV / JSON attempt logs"],
              ["MainActivity", "Model lab: one photo through C + A on the phone, tuned Model B next to the Gemini 3 Flash used for coaching"]]
    S.append(table(code_t, [1.7, 5.1], "Main classes (android-app/app/src/main/java/com/cs663/dogbackend/)."))

    # ================================================================ 9 backend
    S += H("9", "Cloud / Backend Specs")
    be = [["Item", "Value"],
          ["Service", "Cloud Run service cs663-gemini-service, region us-central1, " + BACKEND_URL],
          ["Stack", "Node.js, Express 4, @google/genai; JSON body limit 12 MB; listens on $PORT (8080 by default)"],
          ["Authentication to Gemini", "Vertex AI with Application Default Credentials of a dedicated service account "
                                       "(cs663-gemini-runtime, role aiplatform.user); no API key in the app"],
          ["Base model", "gemini-3-flash-preview via Vertex location global (it answers only there in this project)"],
          ["Tuned model", "Model B v2: Vertex endpoint .../locations/us/endpoints/3106533764839243776 via location us "
                          "(TUNED_ENDPOINT on revision cs663-gemini-service-00003-rms, since Nov 30; the earlier v1 endpoint "
                          "was .../endpoints/" + B_V1_ENDPOINT_ID + ")"],
          ["Access", "--allow-unauthenticated, the group's lab choice so the app and the browser test page need no sign-in; "
                     "the Gemini credentials stay server side"],
          ["Mock mode", "MOCK_MODE=true returns stubs flagged mock:true; the app detects them and says so instead of "
                        "treating them as Gemini answers"]]
    S.append(table(be, [1.4, 5.4], "Backend specification (cloud-run-backend/index.js and deploy.sh, repository 1)."))
    ep = [["Endpoint", "Request", "Response", "Used by"],
          ["GET /health", "-", "{status, mockMode, baseModel, baseVia, tunedConfigured, tunedLocation, ...}", "checks, app"],
          ["POST /api/fine-tuned-gemini", "{prompt, imageBase64, mimeType: jpeg/png/webp}", "{text}", "Model B check, READY tie-break, Model lab"],
          ["POST /api/gemini (alias /api/base-gemini)", "same", "{text}", "Coaching, Model lab"],
          ["GET /", "-", "browser test page", "manual comparison"]]
    S.append(table(ep, [1.8, 1.9, 1.9, 1.2], "Backend endpoints. Errors return HTTP 400 with {error}; a missing tuned endpoint returns 503."))
    S.append(P("Measured from the app on the emulator (Nov 25, " + V1_TAG + "): Model B calls 2.7-4.8 s and coaching "
               "calls 3.1-8.4 s in the four attempts of Table " + ref("t_fullsys") + "; Model B calls 3.1-8.3 s in the "
               "separate session of Figure " + ref("f_guicards") + ". With the v2 endpoint (emulator smoke test, Nov 30): "
               "Model B 6.4-6.8 s per frame, coaching 3.2 s, one attempt. Coaching JSON was valid in every logged attempt. "
               "In the Nov 11 offline run (v1 endpoint), 111 tuned calls took 384.5 s (about 3.5 s each) with 0 failed calls after retries and 0 unparseable replies. "
               "These cloud times come from the emulator and a development machine, not a phone."))

    # ================================================================ 10 testing
    S += H("10", "Testing / Evaluation")
    S.append(P("Testing runs at four levels: single models on held-out image splits (Sections 5-7), the state machine on "
               "its own, the offline video pipeline (real frames → classifier → state machine), and the full app on the "
               "emulator. Table " + ref("t_testsum") + " summarises the evidence; the subsections give the system-level results."))
    tests = [["Level", "Test", "Result", "Evidence"],
             ["Model A", "235 held-out v4 photos", f"{METRICS['test_accuracy']:.1%}, macro-F1 {MACRO_F1:.3f}"
              + (f" (pretrained, frozen backbone: {MODEL_A_PRETRAINED['correct'] / MODEL_A_PRETRAINED['total']:.1%})"
                 if MODEL_A_PRETRAINED else ""),
              "model-a/metrics.json" + (", pretrained_baseline.json" if MODEL_A_PRETRAINED else "")],
             ["Model B (v2)", "235 held-out v4 photos", "89.4% vs base 88.1%", "gemini-finetune/results/v4-eval-2026-11-30/"],
             ["Model B v3 (whole attempts)", "15 held-out attempts (unseen videos)", "86.7% vs base 86.7% (tie)", "gemini-finetune/results/v3-attempt-eval-2026-11-30/"],
             ["Model C", "60 photos / 111 frames (YOLOv8n); 111 frames (EfficientDet)", "81.7% / 58.6%; 96%", "model-c/results.md; eval/"],
             ["State machine (Java)", "21 JUnit tests", "21/21 pass", "SequenceSessionTest (repository 1)"],
             ["State machine (Python)", "42 unit tests: original 17, the 21 Java tests ported, 4 config tests", "42/42 pass",
              "video-sequence-layer/<br/>test_state_machine.py"],
             ["Judging logic", "6 real clips with human labels", "6/6 expected verdicts (Nov 11 and app rules)", "verification_run.txt, Nov 25 JSON"],
             ["Judging logic", "6 synthetic scenarios", "6/6 under Nov 11 rules; 4/6 agree under app rules", "scenarios.json"],
             ["Video pipeline", "6 clips, 111 frames, Model A / tuned Gemini (v1 endpoint)", "5/6 / 6/6 verdicts", "results/video_evaluation.md"],
             ["Full system", "5 replayed attempts, emulator, Nov 25 (Model B v1 endpoint)", "4/5 expected; seq01 Stand never started", "repository 1 README §3"],
             ["Full system", "1 replayed attempt, emulator, Nov 30 (Model B v2)", "SUCCESS; Model B VERIFIED 2/2", "TESTING.md (repository 2)"],
             ["Latency", "4 full attempts, emulator", "on-device median 94-149 ms/frame", "repository 1 README §3"]]
    S.append(table(tests, [1.05, 2.2, 1.75, 1.8], "Testing summary.", label="t_testsum"))
    S += H("10.1", "State machine: unit tests and labels mode", 1)
    S.append(P("The Java <i>SequenceSession</i> has 21 JUnit tests (smoothing, confidence gate, settle grace, response window, "
               "hold, break timing on raw frames, lost-dog and EARLY_BREAK-before-loss paths). On Nov 25 the Python reference "
               "was brought to the same rules and the 21 tests were ported one to one; with the original 17 (one expectation "
               "updated: reach time is now the first raw frame, 1.5 s instead of 2.0 s) and 4 configuration tests, 42/42 "
               "pass. Fed the human labels of the six clips, the machine gives the expected verdict on 6/6 under both the "
               "Nov 11 rules and the app's rules. The Nov 11 rules are kept frozen in <i>state_machine_nov11.py</i>; with "
               "<i>--rules nov11</i> the harness reproduces the stored Nov 11 verdict lines exactly."))
    S += H("10.2", "Offline video pipeline (Nov 11 run, re-judged Nov 25)", 1)
    S.append(P("<b>Nov 11 run.</b> The 111 stored clip frames went through Model A (the Keras model, locally) and through the live tuned "
               "endpoint (" + V1_TAG + "), and the label streams were judged by the Nov 11 state machine (smoothing 3, break confirm 1 s, "
               "lost after 3 s, confidence 0.6). This run fed frames at t = frame index, i.e. one stored 2 fps frame per "
               "machine-second, the 1 fps rate the v1 app used; a 10 s clip therefore looked like 20 s, which makes "
               "SUCCESS easier than in real time. Both classifiers saw identical streams, so they are comparable."))
    S.append(table(seq_rows_nov11(), [1.3, 0.75, 2.6, 2.15],
                   "Nov 11 verdicts per clip (read from video_predictions_model_a.json and video_predictions_tuned.json)."))
    acc = [["Classifier", "Attempt-level (Nov 11)", "Attempt-level (Nov 25, app rules)", "Frame-level"],
           ["Model A (Keras model, run locally on CPU)",f"{VID_A['summary']['correct_verdicts']}",
            f"{NOV25['sequences_summary']['model_a']['app_matches_expected']}/6", f"{VID_A['summary']['correct_frames']} = 73.9%"],
           ["Tuned Gemini (v1 endpoint, Job A)", f"{VID_T['summary']['correct_verdicts']}",
            f"{NOV25['sequences_summary']['tuned']['app_matches_expected']}/6", f"{VID_T['summary']['correct_frames']} = 99.1%"],
           ["Human labels (logic check)", "6/6", f"{NOV25['sequences_summary']['ground_truth']['app_matches_expected']}/6", "n/a"]]
    S.append(table(acc, [2.2, 1.4, 1.8, 1.4], "Attempt-level and frame-level accuracy on the six clips. Model A's seq06 verdict "
                                               "is right for the wrong reason (it never recognised standing), so its clean "
                                               "count is 4 + 1. These clips are not held out (Section 4.3)."))
    S.append(P("<b>Nov 25 re-run.</b> The stored Nov 11 predictions were re-judged offline with the app's rules at real clip "
               "time (t = frame index / 2); no classifier was run and no network call was made. <b>No verdict changed.</b> "
               "The Down clips are now judged as Down (reach within 3 s, hold 0.6 s) and are decided at 1.0 s; judged as an "
               "8 s hold instead, they are SUCCESS for all three label sources. seq06's tuned hold became 3.0 s (was 6.0 s "
               "at frame-index time). Raising the confidence gate from 0.6 to 0.65 affected no frame: none of Model A's 111 "
               "confidences lies between them. No EARLY_BREAK occurred on any real clip."))
    S.append(table(seq_rows_nov25(), [0.6, 1.3, 1.2, 1.32, 1.32, 1.18],
                   "Nov 25 verdicts with the app's rules (read from video_evaluation_nov25.json). Last column: every command "
                   "judged as a hold of the manifest duration."))
    S += H("10.3", "Full system on the Android emulator", 1)
    S.append(P("All three models, the live backend and the real UI, on the Android emulator (Apple-silicon Mac, Pixel 10 Pro "
               "system image, arm64, Android 37, 16 KB pages), with the debug replay mode feeding the project frames at "
               "their stored 2 fps. Timing rules run on clip time, so emulator slowness does not change a verdict. The five "
               "Nov 25 attempts below used the " + V1_TAG + ". With the deployed v2 endpoint, one Nov 30 smoke test "
               "of the main build (seq05, Stay lying 5 s) gave SUCCESS, held 5.0 s, Model B VERIFIED 2/2."))
    fs = [["Clip", "Command", "Verdict", "Timing", "Model B check (v1 endpoint)", "On-device ms/frame, median / p90 (emulator)"],
          ["seq02 (lying, holds)", "Stay: lying down 5 s", "<b>SUCCESS</b>", "reached 0.5 s, held 5.0 s", "VERIFIED 2/2", "94 / 166"],
          ["seq05 (lying, panting)", "Stay: lying down 5 s", "<b>SUCCESS</b>", "reached 0.5 s, held 5.0 s", "VERIFIED 2/2", "114 / 128"],
          ["seq03 (walking)", "Walk 5 s", "<b>SUCCESS</b>", "held 6.5 s", "VERIFIED 2/2", "102 / 138"],
          ["splice: seq05 lying → seq01 standing (constructed)", "Stay: lying down 5 s", "<b>EARLY_BREAK</b> at 1.5 s",
           "held 1.0 s", "VERIFIED 3/3", "149 / 335"],
          ["seq01 (standing)", "Stand", "<b>never started</b>", "READY never opened", "-", "-"]]
    S.append(table(fs, [1.6, 1.0, 1.0, 1.1, 0.85, 1.25], label="t_fullsys", caption=
                   "Full-system replay, one attempt per row, Nov 25 (repository 1 README §3; TESTING.md TC-11 to TC-15). "
                   "Model B is the " + V1_TAG + ". The splice joins frames of two real clips and is not a real break."))
    S += H("10.4", "Response time", 1)
    lat = [["Measurement", "Value", "Where"],
           ["On-device time per frame (Model C + Model A + crop)", "median 94, 102, 114, 149 ms; p90 128-335 ms (4 attempts)",
            "<b>Android emulator only</b>"],
           ["Analysed frame rate, replay", "2 fps (the clips' stored rate)", "<b>Android emulator only</b>"],
           ["Analysed frame rate, live emulator camera", "about 1.1-1.6 fps (emulator CPU load)", "<b>Android emulator only</b>"],
           ["Model B check, per call (v1 endpoint, Nov 25)", "2.7-4.8 s in the 4 attempts of Table " + ref("t_fullsys") +
            "; 3.1-8.3 s in the Figure " + ref("f_guicards") + " session (after the verdict)", "emulator → Cloud Run"],
           ["Model B check, per call (v2 endpoint, Nov 30)", "6.4-6.8 s in 1 attempt (after the verdict)",
            "emulator → Cloud Run"],
           ["Coaching, per call", "3.1-8.4 s on Nov 25; 3.2 s on Nov 30 (after the verdict)", "emulator → Cloud Run"],
           ["v1 design for comparison: tuned Gemini (v1 endpoint) per frame", "about 3.5 s per frame (111 calls in 384.5 s)",
            "development machine → Cloud Run, Nov 11"]]
    S.append(table(lat, [2.4, 2.8, 1.6], "Response times. Per-frame on-device model time (C + A + crop) medians were "
                                         "94-149 ms (all under 300 ms; one p90 was 335 ms) on the Android emulator in 2 fps replay. The proposal's 5 fps "
                                         "rate and the live-loop latency have not been measured; the emulator's live camera "
                                         "reached only 1.1-1.6 fps, and no physical phone has been measured."))
    S += H("10.5", "Test cases", 1)
    tc = [["#", "Case", "Expected", "Actual"],
          ["TC-01", "Model A, sitting photo", "sitting", "sitting 0.999"],
          ["TC-02", "Model A, lying down photo", "lying down", "lying down 1.000"],
          ["TC-03", "Model A, walking mid-stride", "walking", "walking 1.000"],
          ["TC-04", "Model A, ambiguous sitting photo", "sitting", "<b>walking 0.991 (miss)</b>"],
          ["TC-05", "Model A, standing photo", "standing", "<b>lying down 0.968 (miss)</b>"],
          ["TC-06", "Tuned vs base Gemini, same 235 photos", "tuned ≥ base", "89.4% vs 88.1%"],
          ["TC-07", "YOLOv8n on 60 test photos", "dog found in most", "49/60 = 81.7%"],
          ["TC-08", "YOLOv8n, lying dog seen from above (seq02)", "dog found", "<b>3/20 frames (miss)</b>"],
          ["TC-09", "Labels mode, seq02 lying 10 s vs 8 s target (Nov 11 rules)", "SUCCESS", "SUCCESS, held 8 s"],
          ["TC-10", "Live tuned endpoint (v1), seq06 (3.6 s) vs 8 s target", "UNCERTAIN", "UNCERTAIN, clip ended"],
          ["TC-11", "Emulator, Stay lying 5 s, seq02", "SUCCESS", "SUCCESS, VERIFIED 2/2 (v1 endpoint)"],
          ["TC-12", "Emulator, Stay lying 5 s, seq05", "SUCCESS", "SUCCESS, VERIFIED 2/2 (v1 endpoint)"],
          ["TC-13", "Emulator, Walk 5 s, seq03", "SUCCESS", "SUCCESS, VERIFIED 2/2 (v1 endpoint)"],
          ["TC-14", "Emulator, constructed break (seq05 → seq01)", "EARLY_BREAK", "EARLY_BREAK at 1.5 s, VERIFIED 3/3 (v1 endpoint)"],
          ["TC-15", "Emulator, Stand, seq01", "READY opens", "<b>never opened (miss)</b>"],
          ["TC-16", "EfficientDet accept rule, seq01", "dog found in most", "15% → 95% of frames"]]
    S.append(table(tc, [0.55, 2.9, 1.25, 2.1], "Unique test cases (TESTING.md, repository 2). TC-11 to TC-15 ran on the Android "
                                               "emulator, not a phone."))

    # ================================================================ 11 discussion
    S += H("11", "Results Discussion: Outcomes, Failures and Limitations")
    S += H("11.1", "Outcomes", 1)
    S += bullets([
        "<b>The integrated system works end to end</b> on the emulator: camera frames (replayed) → Model C → Model A → "
        "state machine → verdict, then Model B's check and base Gemini's coaching, in 4 of 5 attempts with the expected "
        "verdict, and Model B supported all 4 verdicts (Nov 25, " + V1_TAG + "). The deployed v2 endpoint verified "
        "its one Nov 30 smoke-test attempt (VERIFIED 2/2).",
        "<b>Per-frame inference moved onto the phone.</b> v1 sent every frame to the cloud (about 3.5 s each, 1 fps); "
        "the current app runs Models C and A on the device at a median of 94-149 ms per frame <b>on the emulator</b>, "
        "which let the timing rules follow the proposal (0.6 s holds, 3 s response window).",
        "<b>The fine-tuned Gemini scored 3 photos more than its base</b> (210/235 = 89.4% vs 207/235 = 88.1% on held-out "
        "v4 photos). The gain is mostly output format: the tuned model gave fewer non-answers (2 vs 8) but slightly "
        "more wrong labels (23 vs 20), so tuning taught the answer format more than it improved recognition.",
        "<b>The multimodal attempt tune was run and tied its base:</b> v3, tuned on 62 whole attempts (from an 88-attempt YouTube set split by video), scored 13/15 = 86.7% "
        "on 15 held-out attempts from unseen videos, the same as base Gemini. It is not in the app, which still runs the v2 single-image model.",
        "<b>The state machine refuses to guess:</b> when Model A never sees the target, the result is UNCERTAIN, not a "
        "false success or a false break.",
    ])
    S += H("11.2", "Where errors come from and how they propagate", 1)
    S += bullets([
        "<b>Model A causes the most failures.</b> Its 29 wrong frames on the clips are all on standing (20 in seq01, 7 in "
        "seq06) or walking (2 in seq03). A confident wrong label passes the 0.65 gate and the smoother, because there is no "
        "correct vote in the window; the result is a READY gate that never opens (TC-15) or a verdict for the wrong reason.",
        "<b>Model C misses become unclear frames</b>, not wrong labels. Short gaps are absorbed; a gap over 1.5 s ends the "
        "attempt as UNCERTAIN. The widened accept rule cut these misses from 39% to 4% of clip frames.",
        "<b>Model B can expose but not fix an error.</b> It is advisory by design; when it contradicts a decisive frame the "
        "card says DISPUTED, but the verdict stays Model A's.",
        "<b>The cloud steps cannot break the verdict.</b> Without a network the card says NOT CHECKED and shows a built-in tip.",
    ])
    S += H("11.3", "Failures and limitations", 1)
    S += bullets([
        "<b>No physical phone yet.</b> Every on-device timing and frame-rate number is from the Android emulator; real fps, "
        "lighting, camera and a live dog remain untested (the demonstration also uses the emulator). The emulator's live camera was checked only "
        "against its virtual scene with no dog.",
        "<b>Model A reads some standing dogs as sitting</b> (91-99% on the Africanis clip in the app), so a Stand attempt with "
        f"that dog cannot start. Its macro-F1 ({MACRO_F1:.3f}) misses the proposal's 0.80.",
        "<b>The app's Model B is a single-image tune.</b> It is a multimodal (image + text) supervised fine-tune of gemini-3.5-flash on "
        "626 v4 images (1 epoch), not the attempt-level tune of the proposal, because only 6 licensed clips exist. The "
        "attempt-level tune was run separately as v3 on Nov 30 (62 YouTube training attempts) and tied its base (13/15 each), so it "
        "is not in the app, and 15 attempts is too few to call a winner.",
        "<b>Open data only:</b> stock images and clips (and, for the v3 tune only, public YouTube clips), not the group's dogs; split by source, not verified dog identity. "
        "The six clips share source videos with the training data, so clip results are not held out.",
        "<b>Four classes, no Jump;</b> \"Undefined\" is the confidence gate, not a class.",
        "<b>A genuine break of a held posture has only been shown on a constructed splice</b> and on synthetic scenarios and "
        "unit tests: no licensed real clip contains one. The demonstration (Section 13) shows a three-second timeout on a "
        "real recorded Sit attempt, which is a late response, not a break of a held posture.",
        "<b>Model C may accept a cat or other pet</b> as the dog because of the widened rule.",
        "<b>Debug build only</b>, not signed for release; the cloud steps need internet.",
    ])
    # ================================================================ 12 reproduce
    S += H("12", "Instructions for Reproducing the System")
    S.append(P("<b>Demonstrated build.</b> The demonstration (Section 13) and the Nov 30 smoke test ran the app at "
               "commit 59795f8 of repository 1 (main) against backend revision cs663-gemini-service-00003-rms, which "
               "serves Model B v2 (endpoint projects/917815040923/locations/us/endpoints/3106533764839243776). The "
               "demonstrated APK, DogBackendLab-Sequence.apk, is attached to repository 1's GitHub release "
               "v1.0-results; the older DogBackendLab.apk at the repository root is the superseded v1 build and does "
               "not reproduce the demonstration."))
    S.append(P("<b>Evaluation outputs.</b> Per-image v2/base/v1 outputs are in "
               "gs://cs663-dog-training-dog-data/results/v4-eval-2026-11-30/ (summaries and scoring notes in "
               "gemini-finetune/results/v4-eval-2026-11-30/); per-attempt v3/base outputs are in "
               "gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/ (summaries in "
               "gemini-finetune/results/v3-attempt-eval-2026-11-30/)."))
    S.append(P("Clone both repositories side by side (the app's evaluation scripts read the vision repository at "
               "<i>../cs663-project-2-vision</i>)."))
    S += code(f"git clone {APP_URL}\ngit clone {VISION_URL}")
    S += H("12.1", "Data and models (repository 2)", 1)
    S.append(P("The datasets are committed as built (<i>real-data-v3/</i>, <i>real-data-v4/</i> with "
               "<i>provenance.json</i>, and the JSONL splits). <i>assemble_v3.py</i> and <i>assemble_v4.py</i> are the "
               "scripts that built them; they re-split from the staging folders and overwrite their outputs, so they are "
               "not needed to reproduce the results."))
    S.append(P("Model B (v2) is reproduced from dataset v4. <i>real-jsonl-v4/</i> holds the 626 / 139 / 235 records "
               "with the placeholder bucket gs://YOUR_BUCKET; put your bucket name in before uploading "
               "(<i>real-jsonl-v4-ready/</i> has the group's own bucket). The evaluation script has the project ID "
               f"cs663-dog-training written in. The command that created tuning job {B_V2_JOB} is not stored in either "
               "repository; its exact settings are in that job's Vertex AI record (values in Section 6)."))
    S += code("cd cs663-project-2-vision/gemini-finetune\n"
              "BUCKET=your-bucket\n"
              "mkdir -p jsonl-mine && for f in train validation test; do\n"
              "  sed \"s#gs://YOUR_BUCKET/#gs://$BUCKET/#\" real-jsonl-v4/$f.jsonl > jsonl-mine/$f.jsonl; done\n"
              "bash upload_to_gcs.sh $BUCKET real-data-v4 jsonl-mine     # images + JSONL to Cloud Storage\n"
              "#   then create the supervised tuning job in Vertex AI: base gemini-3.5-flash, training\n"
              "#   gs://$BUCKET/datasets/train.jsonl, validation gs://$BUCKET/datasets/validation.jsonl,\n"
              "#   1 epoch, learning-rate multiplier 1.0, adapter size 4; note the tuned model's endpoint\n"
              "E=results/cloud-shell-export-2026-11-26/tuned_eval_us.py   # args: model, test JSONL, output file\n"
              "python3 $E projects/PROJECT_NUMBER/locations/us/endpoints/ENDPOINT_ID \\\n"
              "    jsonl-mine/test.jsonl v4_tuned_eval_us.json\n"
              "python3 $E gemini-3.5-flash jsonl-mine/test.jsonl v4_base_eval_us.json\n"
              "#   each prints a metrics block like results/v4-eval-2026-11-30/v4_*_eval_summary.json\n"
              "\n"
              "cd ../model-a && python train_model_a.py       # TensorFlow; ~7 min CPU; writes every model-a/ file\n"
              "python eval_pretrained_baseline.py              # phase 1 alone, scored on test -> pretrained_baseline.*\n"
              "cd ../model-c && python detect_dogs.py --set frames111=../video-sequence-layer/video-sequences \\\n"
              "    --set v4test60=sample-v4-test60 --out outputs --weights yolov8n.pt")
    S += H("12.2", "State machine and video evaluation (repository 2, standard library only unless noted)", 1)
    S += code("cd cs663-project-2-vision/video-sequence-layer\n"
              "python3 -m unittest test_state_machine                       # 42 tests\n"
              "python3 sequence_evaluate.py --all-sequences                 # labels mode, app rules: 6/6\n"
              "python3 sequence_evaluate.py --all-sequences --rules nov11   # verdicts as in results/verification_run.txt\n"
              "python3 rerun_nov25.py                                       # -> results/video_evaluation_nov25.json\n"
              "python evaluate_model_a_video.py [--rules nov11]             # needs TensorFlow\n"
              "python3 run_live_tuned_video.py [--rules nov11]              # calls the live backend, 111 calls\n"
              "cd ../gemini-finetune/model-b-scenarios && python3 build_scenarios.py   # scenario corpus, seed 20261110")
    S += H("12.3", "App, backend and app-side checks (repository 1)", 1)
    S += code("cd cs663-project-2-app/android-app && ./gradlew assembleDebug testDebugUnitTest\n"
              "adb install -r app/build/outputs/apk/debug/app-debug.apk\n"
              "\n"
              "# replay a project clip without a dog (debug builds only)\n"
              "adb push ../../cs663-project-2-vision/video-sequence-layer/video-sequences/seq02_down_batumi_frames \\\n"
              "    /data/local/tmp/dogreplay/seq02_down_batumi\n"
              "adb shell run-as com.cs663.dogbackend sh -c \\\n"
              "    \"mkdir -p files/replay && cp -r /data/local/tmp/dogreplay/seq02_down_batumi files/replay/\"\n"
              "adb shell am start -S -n com.cs663.dogbackend/.SequenceActivity --es replay seq02_down_batumi \\\n"
              "    --ei cmd 3 --ei stay 1 --ef fps 2 --ef clipFps 2 --ez autostart true\n"
              "#   cmd: 0 Sit, 1 Down, 2 Stand, 3 Stay, 4 Walk; stay: 0 sitting, 1 lying down, 2 standing\n"
              "\n"
              "cd .. && python -m venv venv && venv/bin/pip install mediapipe ai-edge-litert pillow numpy\n"
              "venv/bin/python eval/model_c_recall.py android-app/app/src/main/assets/efficientdet_lite0.tflite \\\n"
              "    ../cs663-project-2-vision/video-sequence-layer/video-sequences\n"
              "venv/bin/python eval/model_a_crop_vs_full.py android-app/app/src/main/assets/efficientdet_lite0.tflite \\\n"
              "    android-app/app/src/main/assets/model_a_posture.tflite ../cs663-project-2-vision\n"
              "\n"
              "cd cloud-run-backend && npm install && ./deploy.sh            # redeploy the backend (needs GCP access)")
    S.append(P("This report is rebuilt with <i>python docs/build_report.py</i> in repository 2 (ReportLab and Pillow). It "
               "reads the JSON result files (Model A metrics and history, provenance, Nov 11 / Nov 25 video JSON); "
               "numbers kept only in Markdown are copied in with their source named."))

    # ================================================================ 13 demo
    S += H("13", "Demonstration Video")
    S += note(f'<b>YouTube:</b> <link href="{DEMO_URL}" color="#000000">{DEMO_URL}</link> (narrated, 4 min 34 s).')
    S.append(P("<b>What it shows.</b> The real app (main build) on the Android emulator, with the live Cloud Run backend "
               "for Model B and the coaching tips. The dog is Nicky, from the public training video \u201cHow to Teach "
               "Your Dog SIT and STAY\u201d by Diamond Dog Training; we cut it into attempts, cropped around the dog and "
               "fed the frames to the app's replay mode at 5 fps. None of the models in the app was trained on this "
               "video (it is in the training split of the separate v3 attempt tune, which the app does not use)."))
    demo = [["Time", "What happens", "Outcome"],
            ["0:21", "Model lab: one photo through every model", "Model C finds the dog (83%); Model A, base "
             "Gemini and Model B all say sitting"],
            ["0:52", "Sit, clip starting at the trainer's cue", "SUCCESS; Model B VERIFIED the deciding frames"],
            ["1:30", "Sit, clip starting about 5 s before the sit", "<b>EARLY_BREAK (three-second timeout)</b>: the 3 s "
             "response window closed before this slow, lured sit; Model B also saw standing at 3 s. The timeout "
             "exposes a mismatch with a slower training interaction"],
            ["2:12", "Stay, sitting, 5 s", "SUCCESS, held 5.4 s; READY opened by the Model B tie-break; "
             "Model B VERIFIED"],
            ["3:10", "Stay, lying down, 5 s", "SUCCESS; Model B VERIFIED; about 100 ms per frame for C + A"]]
    S.append(table(demo, [0.6, 2.6, 3.6], "Demonstration video contents. Three SUCCESS outcomes and one three-second timeout."))
    S.append(P("It does not show a physical phone or the live camera, so it gives no physical-phone frame rate or "
               "latency; every on-device number in this report is from the emulator."))
    return S


def main():
    build()                      # first pass only collects figure / table numbers
    REFS_PREV.update(REFS)
    REFS.clear()
    FIG_N[0] = TAB_N[0] = 0
    def flat(items):
        for it in items:
            if isinstance(it, (list, tuple)):
                yield from flat(it)
            else:
                yield it

    def glue_headings(items):
        # A heading is kept on the same page as the flowable after it. (ReportLab's keepWithNext
        # does not group a paragraph with a following KeepTogether, so it is done here.)
        out, i = [], 0
        while i < len(items):
            if getattr(items[i], "_toc_level", None) is not None:
                j = i
                while j < len(items) and getattr(items[j], "_toc_level", None) is not None:
                    j += 1
                group = []
                for f in items[i:j + 1]:
                    group += list(f._content) if isinstance(f, KeepTogether) else [f]
                out.append(KeepTogether(group))
                i = j + 1
            else:
                out.append(items[i])
                i += 1
        return out

    doc = ReportDoc(str(OUT))
    doc.multiBuild(glue_headings(list(flat(build()))), canvasmaker=NumberedCanvas)
    tmp = DOCS / "figures" / ".build_tmp"
    if tmp.exists():
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    sys.exit(main())
