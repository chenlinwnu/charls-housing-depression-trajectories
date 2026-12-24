# -*- coding: utf-8 -*-
"""Minimal helpers to build Nature-style three-line tables inside python-docx."""
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def _set_borders(tbl, top=True, bottom=True):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, on in (("top", top), ("bottom", bottom), ("left", False), ("right", False),
                     ("insideH", False), ("insideV", False)):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "single" if on else "nil")
        if on:
            el.set(qn("w:sz"), "6")
            el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def _cell_bottom_border(cell, sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    el = OxmlElement("w:bottom")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), sz)
    el.set(qn("w:color"), "000000")
    borders.append(el)
    tcPr.append(borders)


def _shade(cell, color="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def _write(cell, text, bold=False, italic=False, size=8, align="left"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    run = p.add_run(str(text))
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def add_three_line(doc, spec, anchor=None):
    """Insert a three-line table (with title and footnote) into the document."""
    title = spec.get("title")
    note = spec.get("note")
    header = spec.get("header", [])
    rows = spec["rows"]
    widths = spec.get("widths")
    font = spec.get("font", 8)

    # ---- title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(2)
    r = p_title.add_run(title)
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    ncol = len(widths) if widths else max(len(r["cells"]) for r in rows if r["type"] == "row")
    tbl = doc.add_table(rows=0, cols=ncol)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_borders(tbl)

    # ---- header rows
    last_header_cells = []
    for hr in header:
        cells = tbl.add_row().cells
        for i, txt in enumerate(hr):
            _write(cells[i], txt, bold=True, size=font, align="center" if i > 0 else "left")
            _cell_bottom_border(cells[i], sz="6")
        last_header_cells = cells
    if not header:
        # single thin rule above the body
        first = tbl.add_row().cells
        _write(first[0], "", size=font)
        row = tbl.rows[0]
        for c in row.cells:
            _cell_bottom_border(c, sz="4")

    # ---- body rows
    for rw in rows:
        row = tbl.add_row()
        cells = row.cells
        if rw["type"] == "block":
            merged = cells[0].merge(cells[-1])
            _write(merged, rw["text"], bold=True, italic=True, size=font, align="left")
        else:
            for i, txt in enumerate(rw["cells"]):
                bold = rw.get("bold", False)
                align = rw.get("align", "left" if i == 0 else "center")
                _write(cells[i], txt, bold=bold, size=font, align=align)

    if widths:
        for row in tbl.rows:
            for i, w in enumerate(widths):
                if i < len(row.cells):
                    row.cells[i].width = Cm(w / 10.0)

    # keep the whole table on one page and repeat the header row
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if ri < len(tbl.rows) - 1:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = True
    if header:
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
    p_title.paragraph_format.keep_with_next = True

    # remove the default empty paragraph created by add_table spacing is not needed
    created = [p_title._p, tbl._tbl]
    if note:
        p_n = doc.add_paragraph()
        p_n.paragraph_format.space_before = Pt(2)
        p_n.paragraph_format.space_after = Pt(8)
        p_n.paragraph_format.line_spacing = 1.0
        rn = p_n.add_run(note)
        rn.font.size = Pt(7.5)
        rn.font.name = "Times New Roman"
        rn._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        created.append(p_n._p)
    return created
