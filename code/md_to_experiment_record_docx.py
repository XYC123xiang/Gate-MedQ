# -*- coding: utf-8 -*-
"""Convert A1_experiment_record.md to a readable DOCX (plain lab-record style)."""
import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

SRC = r"D:\论文\MML2026_V2\notes\A1_experiment_record.md"
OUT = r"D:\论文\MML2026_V2\report\A1_experiment_record.docx"

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.8); sec.bottom_margin = Inches(0.8)
sec.left_margin = Inches(0.9); sec.right_margin = Inches(0.9)
style = doc.styles["Normal"]
style.font.name = "Times New Roman"; style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
style.paragraph_format.space_after = Pt(4)

def set_run(r, size=10.5, bold=False, italic=False, color=None):
    r.font.name = "Times New Roman"; r.font.size = Pt(size)
    r.font.bold = bold; r.font.italic = italic
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    if color:
        r.font.color.rgb = color

def add_runs(p, text, size=10.5):
    # simple Markdown bold / backtick stripping
    text = text.replace("`", "")
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); set_run(r, size, True)
        else:
            r = p.add_run(part); set_run(r, size)

def add_table(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append(cells)
    if len(rows) < 2:
        return
    header = rows[0]
    data = rows[2:] if len(rows) > 2 else []
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]; c.text = ""
        r = c.paragraphs[0].add_run(h); set_run(r, 8.5, True)
    for row in data:
        cells = t.add_row().cells
        for j, v in enumerate(row[:len(header)]):
            cells[j].text = ""
            r = cells[j].paragraphs[0].add_run(v); set_run(r, 8.5)
    doc.add_paragraph()

lines = open(SRC, encoding="utf-8").read().splitlines()
i = 0
while i < len(lines):
    ln = lines[i].rstrip()
    if not ln.strip():
        i += 1; continue
    if ln.strip() == "---":
        i += 1; continue
    if ln.startswith("!["):
        m = re.search(r"!\[(.*?)\]\((.*?)\)", ln)
        if m:
            alt, rel = m.group(1), m.group(2)
            path = os.path.normpath(os.path.join(os.path.dirname(SRC), rel))
            if os.path.exists(path):
                doc.add_paragraph().alignment = WD_ALIGN_PARAGRAPH.CENTER
                doc.add_picture(path, width=Inches(6.4))
                cap = doc.add_paragraph(alt); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for r in cap.runs: set_run(r, 8.5, italic=True, color=RGBColor(80,80,80))
            else:
                doc.add_paragraph(f"[missing image: {path}]")
        i += 1; continue
    if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i+1]):
        block = [ln]; i += 1
        while i < len(lines) and lines[i].startswith("|"):
            block.append(lines[i]); i += 1
        add_table(block); continue
    if ln.startswith("# "):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(ln[2:]); set_run(r, 18, True)
    elif ln.startswith("## "):
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8)
        r = p.add_run(ln[3:]); set_run(r, 13, True, color=RGBColor(35,65,120))
    elif ln.strip() == ">":
        i += 1; continue
    elif ln.startswith("> "):
        p = doc.add_paragraph()
        r = p.add_run(ln[2:].replace("**", "").replace("`", ""))
        set_run(r, 9.5, italic=True, color=RGBColor(80,80,80))
    elif ln.startswith("**") and "**" in ln[2:]:
        p = doc.add_paragraph(); add_runs(p, ln)
    else:
        p = doc.add_paragraph(); add_runs(p, ln)
    i += 1

doc.save(OUT)
print("saved", OUT)
