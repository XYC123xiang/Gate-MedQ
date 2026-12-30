# -*- coding: utf-8 -*-
"""Editable native-shape framework figure for GATE-MedQ (A line)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

OUT = r"D:\论文\MML2026_V2\figures\GATE_MedQ_framework.pptx"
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
    tf = s.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.06); tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04); tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(font); r.font.bold = bold; r.font.color.rgb = color
    return s

def label(x, y, w, h, text, size=12, bold=True, color=RGBColor(40,40,40)):
    t = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = t.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = text; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color

def arrow(x1, y1, x2, y2, color=RGBColor(90,90,90), width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle"}))
    return c

label(0.45, 0.20, 12.5, 0.55, "GATE-MedQ: gated domain-adaptive LoRA experts for medical VQA", 23)
label(0.45, 0.73, 12.5, 0.35,
      "Shared Qwen2.5-VL-7B SFT • domain-specific LoRA experts • evidence gate • NODAL graph/physics tested as ablations", 10.5, False, RGBColor(80,80,80))

box(0.30, 1.15, 3.15, 4.55, "", RGBColor(244,247,252), RGBColor(120,140,180))
label(0.42, 1.22, 2.9, 0.3, "Shared base and data", 12)
box(0.48, 1.62, 2.8, 1.15,
    "Qwen2.5-VL-7B + LoRA r=16\n7,961 QA: SLAKE-EN 4,919 + VQA-RAD 3,042\nSFT: 1 epoch, 3,159 s", RGBColor(225,231,255), RGBColor(90,90,170), 10, True)
box(0.48, 3.00, 2.8, 0.90,
    "SLAKE-EN knowledge graph\n2,461 triples; retrieved evidence only\nno gold triple at inference", RGBColor(220,242,224), RGBColor(70,140,90), 10, True)
box(0.48, 4.10, 2.8, 1.05,
    "Domain data\nSLAKE expert: 4,919 QA, 1,861 s\nVQA expert: 3,042 QA, 1,157 s", RGBColor(255,239,213), RGBColor(190,120,40), 10, True)

box(3.75, 1.15, 4.35, 4.55, "", RGBColor(250,248,244), RGBColor(180,140,90))
label(3.88, 1.22, 4.1, 0.3, "Gated adapter transfer experts", 12)
box(3.95, 1.65, 3.95, 0.95,
    "SLAKE-EN LoRA expert\n81.97 Closed / 80.20 Open", RGBColor(220,242,224), RGBColor(70,140,90), 12, True)
box(3.95, 2.80, 3.95, 0.95,
    "VQA-RAD LoRA expert\n84.93 Closed / 54.81 Open", RGBColor(255,239,213), RGBColor(190,120,40), 12, True)
box(3.95, 4.00, 3.95, 1.10,
    "Domain gate\nselect adapter by domain / input gate\n(shared base in 4-bit; one adapter active)",
    RGBColor(238,238,238), RGBColor(110,110,110), 10.5, True)

box(8.40, 1.15, 4.55, 4.55, "", RGBColor(247,247,252), RGBColor(120,120,170))
label(8.53, 1.22, 4.3, 0.3, "Evidence gate and reported result", 12)
box(8.60, 1.65, 4.1, 0.95,
    "Evidence gate (optional)\nKG evidence repair only for KG+OPEN gated samples\nVQA Open +1.12 with Closed fixed", RGBColor(242,242,242), RGBColor(100,100,100), 10, True)
box(8.60, 2.85, 4.1, 1.05,
    "GATE-MedQ dual experts\nSLAKE 81.73/80.46\nVQA-RAD 84.93/55.74", RGBColor(225,231,255), RGBColor(90,90,170), 12, True)
box(8.60, 4.10, 4.1, 1.15,
    "Negative / ablation findings\n7B gated MedEvo: Open ↓; KG graph/PPR: 0/100 changed\nhard physics constraints: not implemented",
    RGBColor(255,240,240), RGBColor(180,90,90), 9.5, True)

# arrows
arrow(3.25, 1.95, 3.80, 1.95)
arrow(3.25, 2.35, 3.80, 2.30)
arrow(3.25, 3.35, 3.80, 2.60)
arrow(3.25, 4.35, 3.80, 2.95)
arrow(7.95, 2.10, 8.50, 2.10)
arrow(7.95, 3.25, 8.50, 3.35)
arrow(7.95, 4.55, 8.50, 4.30)
arrow(7.95, 2.60, 8.50, 2.80)

label(0.48, 5.90, 12.2, 0.40,
      "Reported at the MMedPO eval_vqa protocol: CLOSED = gt-in-pred yes/no accuracy, OPEN = token recall.", 10, False, RGBColor(80,80,80))
label(0.48, 6.35, 12.2, 0.60,
      "Main gain comes from domain-specific LoRA adaptation; the tested NODAL-style KG graph, learned constraint verifier, MedEvo repair, and hard physics constraints did not provide a reliable additional gain.",
      9.5, False, RGBColor(100,40,40))
label(0.48, 7.00, 12.2, 0.30,
      "Shared base: 8.34B total, 47.59M trainable per LoRA; two adapters: 95.18M trainable (1.14%). 3B SFT: 3.79B/37.15M.", 9, False, RGBColor(90,90,90))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved", OUT)
