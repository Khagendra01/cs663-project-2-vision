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
    """Native-shape version of the PDF's simplified Figure 1, laid out for 16:9."""
    header(slide, s)
    # Phone lane with its four boxes.
    lane(slide, MX, 1.5, 9.75, 2.35, "PHONE   (ON DEVICE, WORKS OFFLINE)")
    bw, bh, by = 2.15, 1.6, 1.95
    xs = [0.8, 3.22, 5.64, 8.06]
    phone = [("Camera", ["CameraX frames", "made upright", "up to ~5 fps"]),
             ("Model C", ["EfficientDet-Lite0", "is there a dog,", "and where?"]),
             ("Model A", ["MobileNetV3Small", "trained by us", "posture per frame"]),
             ("State machine", ["READY gate + timer", "gives the verdict", "on the phone"])]
    for x, (t, ls) in zip(xs, phone):
        box(slide, x, by, bw, bh, t, ls)
    mid = by + bh / 2
    for i in range(3):
        arrow(slide, [(xs[i] + bw, mid), (xs[i + 1], mid)], name=f"{phone[i][0]} to {phone[i + 1][0]}")
    # Result card spanning both lanes.
    card_x = 10.65
    box(slide, card_x, 1.5, SW - MX - card_x, 5.3, "Result card",
        ["", "verdict + time", "spoken cue", "+ vibration", "", "Model B check:", "VERIFIED /", "DISPUTED /",
         "PARTLY /", "NOT CHECKED", "", "coaching tip", "", "CSV + JSON log"], tsize=18, lsize=14)
    arrow(slide, [(xs[3] + bw, by + 0.45), (card_x, by + 0.45)], name="Verdict to result card")
    # Cloud lane with its two boxes.
    lane(slide, MX, 4.15, 9.75, 2.65, "CLOUD")
    mb_x, mb_w, gb_x, gb_w, cb_y, cb_h = 3.95, 2.6, 7.15, 3.0, 4.95, 1.6
    box(slide, mb_x, cb_y, mb_w, cb_h, "Model B", ["fine-tuned", "gemini-3.5-flash", "checks the verdict"])
    box(slide, gb_x, cb_y, gb_w, cb_h, "Base Gemini", ["gemini-3-flash-preview", "writes a coaching tip"])
    sm_low = by + bh
    mb_mid = mb_x + mb_w / 2
    arrow(slide, [(8.6, sm_low), (8.6, 4.0), (mb_mid, 4.0), (mb_mid, cb_y)], name="Decisive frames to Model B")
    label(slide, ["2-3 decisive frames after the verdict"], mb_mid + 0.12, 4.42, 3.3, name="Frames label")
    gx = 9.75
    arrow(slide, [(gx, sm_low), (gx, cb_y)], name="Verdict to base Gemini")
    label(slide, ["verdict +", "timeline"], gx - 1.25, 4.42, 1.15, align=PP_ALIGN.RIGHT, name="Timeline label")
    arrow(slide, [(mb_x + mb_w, cb_y + 0.8), (gb_x, cb_y + 0.8)], name="Model B to base Gemini")
    arrow(slide, [(gb_x + gb_w, cb_y + 0.5), (card_x, cb_y + 0.5)], name="Coaching tip to result card")
    arrow(slide, [(mb_mid, cb_y + cb_h), (mb_mid, 6.65), (card_x, 6.65)], name="Model B check to result card")
    # READY tie-break: one Model C crop to Model B while Model A is unsure.
    dx = 3.55
    arrow(slide, [(dx, sm_low), (dx, cb_y + 1.15), (mb_x, cb_y + 1.15)], dashed=True, name="READY tie-break")
    label(slide, ["Cloud Run service;", "models on Vertex AI.", "", "Dashed: READY tie-break,",
                  "one crop when Model A", "is unsure for 2 s.", "", "Cloud never changes the",
                  "verdict; offline it says", "NOT CHECKED."], 0.8, 4.55, 2.6, size=13, name="Cloud notes")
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
