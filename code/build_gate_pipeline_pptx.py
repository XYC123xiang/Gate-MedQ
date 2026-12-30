# -*- coding: utf-8 -*-
"""Simple, intuitive, editable GATE-MedQ training/inference pipeline."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

OUT = r"D:\论文\MML2026_V2\figures\GATE_MedQ_pipeline.pptx"
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.6)
slide = prs.slides.add_slide(prs.slide_layouts[6])

def box(x, y, w, h, text, fill, line, font=11, bold=False):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    s.line.color.rgb = line; s.line.width = Pt(1.0)
    s.shadow.inherit = False
    tf = s.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.05); tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04); tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(font); r.font.bold = bold
    r.font.name = "Microsoft YaHei"; r.font.color.rgb = RGBColor(30, 30, 30)
    return s

def label(x, y, w, h, text, size=12, bold=True, color=RGBColor(40, 40, 40), align=PP_ALIGN.LEFT):
    t = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = t.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.name = "Microsoft YaHei"; r.font.color.rgb = color

def arrow(x1, y1, x2, y2):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor(90, 90, 90); c.line.width = Pt(1.4)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle"}))

label(0.25, 0.15, 9.5, 0.42, "GATE-MedQ：模型怎么训练、怎么回答", 19)
label(0.25, 0.57, 9.5, 0.35,
      "两条领域 LoRA 专家补足 7B 混合 SFT 的领域偏移；VQA 开放题再用检索到的 KG 证据做一次修复",
      9.2, False, RGBColor(80, 80, 80))

# Training row
label(0.25, 0.98, 1.1, 0.28, "训练", 10.5, True, RGBColor(35, 90, 130))
box(0.25, 1.22, 2.75, 0.95,
    "7,961 条 QA\nSLAKE 4,919 + VQA 3,042",
    RGBColor(232, 241, 251), RGBColor(110, 140, 180), 11)
box(3.20, 1.22, 2.55, 0.95,
    "共享 7B SFT\nQwen2.5-VL-7B，4-bit QLoRA\n47.59M 可训练",
    RGBColor(225, 231, 255), RGBColor(90, 90, 170), 10.5)
box(6.05, 1.22, 3.55, 0.95,
    "领域 LoRA 专家\nSLAKE → SLAKE LoRA（4,919）\nVQA-RAD → VQA LoRA（3,042）",
    RGBColor(255, 239, 213), RGBColor(190, 120, 40), 10.5)
arrow(3.00, 1.70, 3.18, 1.70)
arrow(5.75, 1.70, 6.03, 1.70)

# Inference row
label(0.25, 2.42, 1.1, 0.28, "推理", 10.5, True, RGBColor(35, 90, 130))
box(0.25, 2.66, 1.55, 0.95,
    "医学图像\n+ 问题",
    RGBColor(238, 238, 238), RGBColor(110, 110, 110), 10.5)
box(2.05, 2.66, 1.75, 0.95,
    "域门控\n（问题文本）\n→ SLAKE / VQA",
    RGBColor(232, 241, 251), RGBColor(110, 140, 180), 9.5)
box(4.05, 2.66, 1.55, 0.95,
    "领域 LoRA\n专家\nSLAKE / VQA",
    RGBColor(255, 239, 213), RGBColor(190, 120, 40), 10.5)
box(5.85, 2.66, 2.15, 0.95,
    "KG+OPEN evidence gate\n仅 VQA；49 条修复\nClosed 不变，Open +1.12",
    RGBColor(230, 246, 234), RGBColor(70, 140, 90), 9.2)
box(8.25, 2.66, 1.35, 0.95,
    "短答案",
    RGBColor(245, 245, 245), RGBColor(100, 100, 100), 11)
arrow(1.80, 3.14, 2.03, 3.14)
arrow(3.80, 3.14, 4.03, 3.14)
arrow(5.60, 3.14, 5.83, 3.14)
arrow(8.00, 3.14, 8.23, 3.14)

# Result strip
box(0.25, 4.02, 4.4, 0.72,
    "内部同协议结果\nSLAKE 81.73/80.46    VQA 84.93/55.74",
    RGBColor(235, 242, 252), RGBColor(90, 110, 150), 10.5, True)
box(4.85, 4.02, 4.75, 0.72,
    "VQA 相对 7B SFT\nClosed +5.88（p=0.001）  Open +12.47",
    RGBColor(235, 242, 252), RGBColor(90, 110, 150), 10.2, True)

label(0.25, 4.90, 9.5, 0.52,
      "最终主模型没有使用 NODAL 图/物理约束、MedEvo、MMedPO、MoMKD；这些是负结果或前序 3B 消融。"
      "NODAL 的图/物理迁移在当前数据上无效，硬物理约束未实现。",
      8.4, False, RGBColor(100, 60, 60))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved", OUT)
