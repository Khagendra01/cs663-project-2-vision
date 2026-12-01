#!/usr/bin/env python3
"""Build the Final Presentation as an editable PowerPoint file.

Output: docs/CS663_Project2_Final_Presentation_Group5.pptx (16:9).

The slide text, tables and spoken script come from the SLIDES list in
build_deck.py, so the .pptx and the PDF always say the same thing. Each
slide's script is put in that slide's speaker notes. Style: white slides,
black Times New Roman, no footer or slide numbers. Every element is a
native PowerPoint text box, table or shape, so it can be edited directly.

Run from the docs folder (needs python-pptx, plus what build_deck.py needs):
    python build_deck_pptx.py
"""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

import build_deck as deck  # SLIDES, wrap(), FIG_APP; also registers the TNR fonts

OUT = deck.DOCS / "CS663_Project2_Final_Presentation_Group5.pptx"
FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)

SW, SH = 13.333, 7.5          # slide size, inches
MX = 0.6                      # side margin
CW = SW - 2 * MX              # content width
LABEL_Y, TITLE_Y = 0.42, 0.68
TOP = 1.65                    # first content line
BOTTOM = 7.0                  # lowest content edge
LINE = 1.2                    # rendered line height as a multiple of the font size


# ----------------------------------------------------------------------------- text helpers
def text_lines(text, size, width_in, bold=False, italic=False):
    font = deck.BOLD if bold else deck.ITALIC if italic else deck.ROMAN
    # 6% slack so PowerPoint's own line breaking never needs an extra line.
    return len(deck.wrap(text, font, size, width_in * 72 * 0.94))


def bullets_height(items, size, width_in, after):
    indent = size * 1.3 / 72
    h = sum(text_lines(b, size, width_in - indent) * size * LINE for b in items)
    return (h + after * (len(items) - 1)) / 72


def fit_bullets(items, width_in, height_in, max_size, min_size=14, gap=0.6):
    size = max_size
    while size > min_size and bullets_height(items, size, width_in, size * gap) > height_in:
        size -= 0.5
    return size


def style_run(r, size, bold=False, italic=False, spacing=None):
    f = r.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = BLACK
    if spacing is not None:
        r._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))


def textbox(slide, x, y, w, h, name=None, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def para(tf, text, size, bold=False, italic=False, align=PP_ALIGN.LEFT, first=False, after=0,
         spacing=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = 1.0
    p.space_after = Pt(after)
    r = p.add_run()
    r.text = text
    style_run(r, size, bold, italic, spacing)
    return p


def add_bullets(slide, items, x, y, w, h, size, after, name="Bullets"):
    tf = textbox(slide, x, y, w, h, name)
    indent = Pt(size * 1.3)
    for i, b in enumerate(items):
        p = para(tf, b, size, first=(i == 0), after=after if i < len(items) - 1 else 0)
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(indent)))
        pPr.set("indent", str(-int(indent)))
        bsz = etree.SubElement(pPr, qn("a:buSzPct"))
        bsz.set("val", "60000")
        bf = etree.SubElement(pPr, qn("a:buFont"))
        bf.set("typeface", "Wingdings")
        bf.set("pitchFamily", "2")
        bf.set("charset", "2")
        bc = etree.SubElement(pPr, qn("a:buChar"))
        bc.set("char", "§")  # Wingdings small filled square, PowerPoint's own square bullet
    return tf


def header(slide, s):
    num, name = s["section"]
    tf = textbox(slide, MX, LABEL_Y, CW, 0.3, "Section label")
    para(tf, f"{num:02d}   {name.upper()}", 13, first=True, spacing=2)
    tf = textbox(slide, MX, TITLE_Y, CW, 0.75, "Title", anchor=MSO_ANCHOR.TOP)
    para(tf, s["title"], 38, bold=True, first=True)


def caption(slide, text, x, y, w, size=14, align=PP_ALIGN.LEFT, name="Caption"):
    n = text_lines(text, size, w, italic=True)
    h = n * size * LINE / 72
    tf = textbox(slide, x, y, w, h + 0.05, name)
    para(tf, text, size, italic=True, align=align, first=True)
    return y + h


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = f"{s['say']}\n\n(About {s['time']} seconds.)"


def check(y, title):
    if y > BOTTOM + 0.01:
        raise SystemExit(f"slide '{title}' overflows: content reaches {y:.2f} in, limit {BOTTOM} in")


# ----------------------------------------------------------------------------- shapes
def box(slide, x, y, w, h, title, lines, tsize=19, lsize=15, name=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.name = name or title
    shp.adjustments[0] = 0.06
    shp.fill.background()
    shp.line.color.rgb = BLACK
    shp.line.width = Pt(1.25)
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.12)
    para(tf, title, tsize, bold=True, align=PP_ALIGN.CENTER, first=True, after=4)
    for ln in lines:
        para(tf, ln, lsize, align=PP_ALIGN.CENTER)
    return shp


def lane(slide, x, y, w, h, label):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.name = f"{label.split()[0].title()} lane"
    shp.adjustments[0] = 0.04
    shp.fill.background()
    shp.line.color.rgb = BLACK
    shp.line.width = Pt(1)
    shp.line.dash_style = MSO_LINE.DASH
    shp.shadow.inherit = False
    tf = textbox(slide, x + 0.2, y + 0.12, 6, 0.3, f"{label.split()[0].title()} label")
    para(tf, label, 13, bold=True, first=True, spacing=1.5)


def arrow(slide, pts, dashed=False, name="Arrow"):
    """An open polyline (inches) with an arrowhead at its last point."""
    e = [(int(Inches(x)), int(Inches(y))) for x, y in pts]
    fb = slide.shapes.build_freeform(e[0][0], e[0][1], scale=1.0)
    fb.add_line_segments(e[1:], close=False)
    shp = fb.convert_to_shape()
    shp.name = name
    shp.fill.background()
    shp.line.color.rgb = BLACK
    shp.line.width = Pt(1.75)
    shp.shadow.inherit = False
    if dashed:
        shp.line.dash_style = MSO_LINE.DASH
    ln = shp.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return shp


def label(slide, text_lines_, x, y, w, size=14, align=PP_ALIGN.LEFT, name="Label"):
    tf = textbox(slide, x, y, w, len(text_lines_) * size * LINE / 72 + 0.05, name)
    for i, t in enumerate(text_lines_):
        para(tf, t, size, align=align, first=(i == 0))


# ----------------------------------------------------------------------------- tables
def _border(tcPr, tag, width_pt):
    ln = etree.Element(qn(f"a:{tag}"))
    if width_pt:
        ln.set("w", str(int(Pt(width_pt))))
        fill = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(fill, qn("a:srgbClr")).set("val", "000000")
    else:
        ln.set("w", "0")
        etree.SubElement(ln, qn("a:noFill"))
    return ln


def table(slide, headers, rows, colw, x, y, size, pad, bold_first=False):
    """Plain table: bold header, thin rules between rows, heavier rule at the end."""
    widths = [w / sum(colw) * CW for w in colw]
    data = [headers] + rows
    heights = []
    for ri, row in enumerate(data):
        n = max(text_lines(cell, size, wi - 0.16, bold=(ri == 0 or (ci == 0 and bold_first)))
                + (1 if ri > 0 and ci == 0 and bold_first and ": " in cell else 0)
                for ci, (cell, wi) in enumerate(zip(row, widths)))
        heights.append(n * size * LINE / 72 + 2 * pad / 72)
    shp = slide.shapes.add_table(len(data), len(headers), Inches(x), Inches(y), Inches(sum(widths)),
                                 Inches(sum(heights)))
    shp.name = "Table"
    tbl = shp.table
    tblPr = tbl._tbl.tblPr
    for attr in ("firstRow", "bandRow"):
        tblPr.set(attr, "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    for ci, wi in enumerate(widths):
        tbl.columns[ci].width = Inches(wi)
    last = len(data) - 1
    for ri, row in enumerate(data):
        tbl.rows[ri].height = Inches(size * 1.05 / 72 + 2 * pad / 72)  # PowerPoint grows rows to fit
        for ci, text in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Pt(pad)
            cell.vertical_anchor = MSO_ANCHOR.TOP
            tf = cell.text_frame
            tf.word_wrap = True
            bold = ri == 0 or (ci == 0 and bold_first)
            if ri > 0 and ci == 0 and bold_first and ": " in text:
                # "Model B: gemini-3.5-flash" reads better as name over model.
                head, rest = text.split(": ", 1)
                para(tf, head, size, bold=True, first=True)
                para(tf, rest, size)
            else:
                para(tf, text, size, bold=bold, first=True)
            cell.fill.background()
            tcPr = cell._tc.get_or_add_tcPr()
            bottom = 1.5 if ri in (0, last) else 0.5
            for k, (tag, wpt) in enumerate((("lnL", 0), ("lnR", 0), ("lnT", 0), ("lnB", bottom))):
                tcPr.insert(k, _border(tcPr, tag, wpt))
    return y + sum(heights)


# ----------------------------------------------------------------------------- slide kinds
def title_slide(slide, s):
    x = 1.1
    tf = textbox(slide, x, 1.85, 10, 0.35, "Course label")
    para(tf, "CS663 COMPUTER VISION   PROJECT 2   GROUP 5", 15, first=True, spacing=3)
    tf = textbox(slide, x, 2.3, 11.5, 1.2, "Title")
    para(tf, "Dog Training Assistant", 60, bold=True, first=True)
    tf = textbox(slide, x, 3.75, 11, 1.0, "Subtitle")
    para(tf, "The app watches a dog through the phone camera and judges whether it holds a commanded posture.",
         26, italic=True, first=True)
    tf = textbox(slide, x, 5.45, 8, 0.9, "Names and date")
    para(tf, "Arnav Verma and Khagendra Khatri", 20, first=True, after=4)
    para(tf, "Final presentation, December 1, 2026", 20)


def bullet_slide(slide, s):
    header(slide, s)
    items = s["bullets"]
    avail = BOTTOM - TOP
    size = fit_bullets(items, CW, avail, 28)
    spare = avail * 72 - bullets_height(items, size, CW, size * 0.6) * 72
    after = size * 0.6 + min(spare / max(1, len(items) - 1), size * 0.8)
    add_bullets(slide, items, MX, TOP, CW, avail, size, after)
    check(TOP + bullets_height(items, size, CW, after), s["title"])


def columns_slide(slide, s):
    header(slide, s)
    gap = 0.6
    colw = (CW - gap) / 2
    head_h = 0.5
    avail = BOTTOM - TOP - head_h
    size = min(fit_bullets(items, colw, avail, 26, gap=0.9) for _, items in s["cols"])
    for k, (head, items) in enumerate(s["cols"]):
        x = MX + k * (colw + gap)
        tf = textbox(slide, x, TOP, colw, head_h, f"{head} heading")
        para(tf, head, 24, bold=True, first=True)
        after = size * 0.9
        add_bullets(slide, items, x, TOP + head_h, colw, avail, size, after, name=f"{head} bullets")
        check(TOP + head_h + bullets_height(items, size, colw, after), f"{s['title']} ({head})")


# Column widths for the 16:9 slide where the PDF's would split a model name.
COLW_PPTX = {"The models": [190, 64, 140, 150, 155], "Evaluation and results": [290, 160, 250]}


def table_slide(slide, s):
    header(slide, s)
    size = s.get("size", 14) + 2  # the 16:9 slide is wider than the PDF page
    pad = min(s.get("pad", 5), 10)
    colw = COLW_PPTX.get(s["title"], s["colw"])
    y = table(slide, s["headers"], s["rows"], colw, MX, TOP, size, pad, s.get("bold_first"))
    if s.get("note"):
        y = caption(slide, s["note"], MX, y + 0.2, CW, size=15)
    if s.get("closing"):
        tf = textbox(slide, MX, BOTTOM - 0.75, CW, 0.75, "Closing")
        para(tf, s["closing"], 40, bold=True, first=True)
        check(y + 0.95, s["title"] + " (table and note above the closing line)")
    check(y, s["title"])


def app_slide(slide, s):
    header(slide, s)
    shots = s["shots"]
    cap_h = 0.6
    img_h = BOTTOM - TOP - cap_h
    img_w = img_h * 720 / 1606
    gap = 0.3
    block_w = len(shots) * img_w + (len(shots) - 1) * gap
    x = SW - MX - block_w
    for fname, cap in shots:
        pic = slide.shapes.add_picture(str(deck.FIG_APP / fname), Inches(x), Inches(TOP), Inches(img_w),
                                       Inches(img_h))
        pic.name = cap
        pic.line.color.rgb = BLACK
        pic.line.width = Pt(0.75)
        caption(slide, cap, x - 0.15, TOP + img_h + 0.08, img_w + 0.3, size=12, align=PP_ALIGN.CENTER,
                name=f"Caption: {cap}")
        x += img_w + gap
    text_w = SW - MX - block_w - MX - 0.5
    note = s.get("note")
    note_h = text_lines(note, 14, text_w, italic=True) * 14 * LINE / 72 + 0.3 if note else 0
    items = s["bullets"]
    avail = BOTTOM - TOP - note_h
    size = fit_bullets(items, text_w, avail, 24, gap=0.8)
    after = size * 0.8
    add_bullets(slide, items, MX, TOP, text_w, avail, size, after)
    y = TOP + bullets_height(items, size, text_w, after)
    if note:
        y = caption(slide, note, MX, BOTTOM - note_h + 0.3, text_w, size=14, name="Emulator note")
    check(y, s["title"])


def architecture_slide(slide, s):
    """Native-shape version of the PDF architecture: fast phone judgment plus
    a separate whole-attempt cloud review, laid out for 16:9."""
    header(slide, s)
    # Phone lane: Camera feeds C and A in parallel; both feed the timing rules.
    lane(slide, MX, 1.5, 9.75, 2.35, "PHONE — IMMEDIATE JUDGMENT (WORKS OFFLINE)")
    box(slide, 0.8, 1.95, 1.55, 1.55, "Camera input", ["CameraX or replay", "upright frames", "+ timestamps"],
        tsize=16, lsize=12)
    box(slide, 2.55, 1.95, 2.3, 0.72, "Model C: find the dog", ["EfficientDet-Lite0", "box + presence gate"],
        tsize=14, lsize=11)
    box(slide, 2.55, 2.78, 2.3, 0.72, "Model A: read posture", ["MobileNetV3Small", "whole frame → posture"],
        tsize=14, lsize=11)
    box(slide, 5.05, 1.95, 2.05, 1.55, "Timing rules",
        ["not a model", "READY gate + timers", "SUCCESS, EARLY_BREAK,", "UNCERTAIN"], tsize=16, lsize=11.5)
    box(slide, 7.3, 1.95, 1.35, 1.55, "Verdict", ["spoken cue", "+ vibration", "shown at once"],
        tsize=15, lsize=12)
    arrow(slide, [(2.35, 2.31), (2.55, 2.31)], name="Camera to Model C")
    arrow(slide, [(2.35, 3.14), (2.55, 3.14)], name="Camera to Model A")
    arrow(slide, [(4.85, 2.31), (5.05, 2.31)], name="Model C to timing rules")
    arrow(slide, [(4.85, 3.14), (5.05, 3.14)], name="Model A to timing rules")
    arrow(slide, [(7.1, 2.72), (7.3, 2.72)], name="Timing rules to verdict")
    # Attempt evidence buffer between the lanes.
    box(slide, 0.8, 3.95, 4.9, 0.34, "Attempt buffer: ordered frames + timestamps (6–15)", [], tsize=12)
    arrow(slide, [(1.5, 3.5), (1.5, 3.95)], name="Camera to attempt buffer")
    arrow(slide, [(5.6, 3.5), (5.6, 3.95)], name="Timing rules to attempt buffer")
    label(slide, ["START / end"], 5.7, 3.58, 1.4, size=11, name="Buffer bounds label")
    # Cloud lane: the v3 review path is the main line; v2 and base support it.
    lane(slide, MX, 4.35, 9.75, 2.45, "CLOUD — WHOLE-ATTEMPT REVIEW")
    box(slide, 0.8, 4.85, 2.2, 1.25, "Cloud Run API", ["validates frames", "calls v3 endpoint"], tsize=15, lsize=12)
    box(slide, 3.2, 4.85, 2.6, 1.25, "Model B v3: review",
        ["Gemini fine-tuned on 62", "hand-curated video attempts", "judgment + coaching note"], tsize=15, lsize=11.5)
    box(slide, 6.0, 4.85, 2.7, 0.58, "Model B v2 (supporting)", ["checks decisive frames"], tsize=12.5, lsize=11)
    box(slide, 6.0, 5.52, 2.7, 0.58, "Base Gemini (supporting)", ["existing coaching tip"], tsize=12.5, lsize=11)
    box(slide, 0.8, 6.35, 8.3, 0.34, "Attempt log: outputs kept separately · version, frame times, latency", [],
        tsize=12)
    arrow(slide, [(1.9, 4.29), (1.9, 4.85)], name="Attempt buffer to API")
    arrow(slide, [(3.0, 5.47), (3.2, 5.47)], name="API to Model B v3")
    arrow(slide, [(5.8, 5.9), (5.85, 5.9), (5.85, 6.2), (10.65, 6.2)], name="Model B v3 review to result card")
    arrow(slide, [(6.6, 3.5), (6.6, 4.85)], name="Decisive frames to Model B v2")
    label(slide, ["decisive frames"], 5.1, 4.42, 1.4, size=11, align=PP_ALIGN.RIGHT, name="Decisive frames label")
    arrow(slide, [(7.9, 3.5), (7.9, 5.52)], name="Verdict facts to base Gemini")
    label(slide, ["verdict facts"], 6.5, 4.42, 1.3, size=11, align=PP_ALIGN.RIGHT, name="Verdict facts label")
    arrow(slide, [(7.0, 4.85), (7.0, 3.5)], dashed=True, name="READY assistance")
    label(slide, ["READY help"], 7.1, 4.05, 1.2, size=11, name="READY help label")
    arrow(slide, [(8.7, 5.14), (10.65, 5.14)], name="Model B v2 check to result card")
    arrow(slide, [(8.7, 5.81), (10.65, 5.81)], name="Coaching tip to result card")
    arrow(slide, [(4.5, 6.1), (4.5, 6.35)], name="Model B v3 to attempt log")
    # Result card spanning both lanes.
    card_x = 10.65
    box(slide, card_x, 1.5, SW - MX - card_x, 5.3, "Result card",
        ["", "phone verdict", "+ timing", "", "v3 attempt review:", "agrees / differs /", "inconclusive", "",
         "v3 coaching note", "", "v2 frame check:", "VERIFIED /", "DISPUTED /", "PARTLY /", "NOT CHECKED", "",
         "CSV + JSON log"], tsize=18, lsize=13)
    arrow(slide, [(8.65, 2.4), (card_x, 2.4)], name="Verdict to result card")
    caption(slide, s["caption"], MX, 6.92, CW, size=13, align=PP_ALIGN.CENTER)


KINDS = {"title": title_slide, "bullets": bullet_slide, "columns": columns_slide, "table": table_slide,
         "contrib": table_slide, "app": app_slide, "architecture": architecture_slide}


def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    prs.core_properties.title = "CS663 Project 2 Final Presentation, Group 5"
    prs.core_properties.author = "Arnav Verma, Khagendra Khatri"
    blank = prs.slide_layouts[6]
    for s in deck.SLIDES:
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
        KINDS[s["kind"]](slide, s)
        notes(slide, s)
    prs.save(str(OUT))
    print(f"wrote {OUT} ({len(deck.SLIDES)} slides)")


if __name__ == "__main__":
    build()
