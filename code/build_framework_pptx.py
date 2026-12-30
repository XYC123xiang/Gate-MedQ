# -*- coding: utf-8 -*-
"""Build an editable (native PowerPoint shapes) MedQConflict framework figure."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
import os

OUT = r"D:\论文\MML2026_Project\figures\MedQConflict_actual_framework.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])

def box(x, y, w, h, text, fill, line=None, font=11, bold=False, color=RGBColor(25,25,25), shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    s.line.color.rgb = line if line else RGBColor(70,70,70)
    s.line.width = Pt(1)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06); tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04); tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run(); run.text = text
    run.font.size = Pt(font); run.font.bold = bold; run.font.color.rgb = color
    return s

def label(x, y, w, h, text, size=12, bold=True, color=RGBColor(40,40,40), align=PP_ALIGN.LEFT):
    t = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = t.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return t

def arrow(x1, y1, x2, y2, color=RGBColor(90,90,90), width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle"})
    ln.append(tail)
    return c

# Title
label(0.45, 0.20, 12.5, 0.55, "MedQConflict: quality- and conflict-aware multi-agent medical VQA", 24)
label(0.45, 0.73, 12.5, 0.35,
      "Shared Qwen2.5-VL-3B-Instruct backbone · SLAKE KG evidence · quality-weighted preference optimization", 11, False, RGBColor(80,80,80))

# Input panel
box(0.30, 1.15, 2.35, 3.95, "", RGBColor(244,247,252), RGBColor(120,140,180))
label(0.42, 1.22, 2.1, 0.3, "Modalities", 12)
box(0.45, 1.60, 2.05, 0.78, "Medical image\nx_v", RGBColor(219,234,254), RGBColor(70,110,170), 12, True)
box(0.45, 2.50, 2.05, 0.78, "Question / report text\nx_t", RGBColor(238,238,238), RGBColor(120,120,120), 12, True)
box(0.45, 3.40, 2.05, 0.95, "SLAKE KG\nhead–relation–tail\n(retrieved evidence)", RGBColor(220,242,224), RGBColor(70,140,90), 11, True)
label(0.42, 4.44, 2.1, 0.45, "2,461 EN triples\nno gold triple used", 9, False, RGBColor(90,90,90))

# Agents panel
box(2.95, 1.15, 4.45, 3.95, "", RGBColor(250,248,244), RGBColor(180,140,90))
label(3.08, 1.22, 4.2, 0.3, "Shared-backbone agents (role prompts, same VLM)", 12)
box(3.10, 1.60, 4.15, 0.70, "Image agent (A): image + question", RGBColor(219,234,254), RGBColor(80,110,170), 11, True)
box(3.10, 2.42, 4.15, 0.70, "KG agent (B): image + question + retrieved KG", RGBColor(220,242,224), RGBColor(70,140,90), 11, True)
box(3.10, 3.24, 4.15, 0.70, "Text-prior agent (C): question only", RGBColor(238,238,238), RGBColor(120,120,120), 11, True)
box(3.10, 4.06, 4.15, 0.78, "Quality agent (Q): image features + SFT confidence\n8-feature logistic quality model", RGBColor(255,239,213), RGBColor(190,120,40), 10, True)

# Coordinator / student panel
box(7.65, 1.15, 5.25, 3.95, "", RGBColor(247,247,252), RGBColor(120,120,170))
label(7.78, 1.22, 5.0, 0.3, "Conflict coordination and answer generation", 12)
box(7.85, 1.60, 4.85, 1.05, "Conflict coordinator\nkg_conflict = [A != B];  text_conflict = [A != C]\nquality score Q; route KG questions to B; abstain on conflict", RGBColor(255,239,213), RGBColor(190,120,40), 10, True)
box(7.85, 2.85, 4.85, 0.80, "Student VLM: Qwen2.5-VL-3B (4-bit QLoRA)\nanswer + evidence / conflict / quality flags", RGBColor(225,231,255), RGBColor(90,90,170), 11, True)
box(7.85, 3.88, 4.85, 0.78, "Answer + selective abstention\nrisk–coverage / calibration diagnostics", RGBColor(242,242,242), RGBColor(100,100,100), 10, True)
label(7.85, 4.72, 4.85, 0.30, "Shared backbone: 3.79B total, 37.15M LoRA (0.98%)", 9, False, RGBColor(90,90,90))

# Arrows: inputs -> agents; agents -> coordinator; coordinator -> student
arrow(2.50, 1.99, 3.05, 1.95)
arrow(2.50, 2.89, 3.05, 2.77)
arrow(2.50, 3.88, 3.05, 3.59)
arrow(2.50, 2.20, 3.05, 4.45)
arrow(7.25, 1.95, 7.80, 2.12)
arrow(7.25, 2.77, 7.80, 2.12)
arrow(7.25, 3.59, 7.80, 2.12)
arrow(7.25, 4.45, 7.80, 2.12)
arrow(10.25, 2.65, 10.25, 2.90)
arrow(10.25, 3.65, 10.25, 3.88)

# Training / auxiliary modules
box(0.30, 5.35, 12.60, 1.80, "", RGBColor(249,246,252), RGBColor(150,120,180))
label(0.42, 5.42, 12.2, 0.3, "Training and inference-time auxiliary modules", 12)
box(0.45, 5.78, 2.15, 1.00, "SFT baseline\n7,961 QA\nQwen2.5-VL-3B + QLoRA", RGBColor(225,231,255), RGBColor(90,90,170), 10, True)
box(2.80, 5.78, 2.55, 1.00, "Weighted DPO (MMedPO-style)\nclinical relevance weights\nSLAKE 4,919 + VQA-RAD 1,796", RGBColor(220,235,255), RGBColor(80,110,170), 10, True)
box(5.55, 5.78, 2.55, 1.00, "QC-MMedPO (ours)\nquality-weighted DPO\nQ = image + quality agent + SFT confidence", RGBColor(255,239,213), RGBColor(190,120,40), 10, True)
box(8.30, 5.78, 2.05, 1.00, "MedEvo-style repair\nV/R/D/K diagnosis\nlocal re-answer", RGBColor(220,242,224), RGBColor(70,140,90), 10, True)
box(10.55, 5.78, 2.20, 1.00, "MoMKD-style memory\nTF-IDF QA retrieval\n+ EMA answer prototypes", RGBColor(242,220,242), RGBColor(140,80,140), 10, True)
arrow(2.60, 6.28, 2.78, 6.28)
arrow(5.35, 6.28, 5.53, 6.28)

# Footer
label(0.45, 7.18, 12.4, 0.25,
      "All agents share one 4-bit quantized VLM; no external 7B LLM is used at inference. KG evidence is retrieved, not copied from gold QA triples.",
      8, False, RGBColor(100,100,100))

prs.save(OUT)
print("saved", OUT)
