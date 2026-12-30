# -*- coding: utf-8 -*-
"""Create an editable appendix figure with real clean/corrupted dataset images."""
import json
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

PROC = r"D:\论文\MML2026_Project\data\processed"
RAW = r"D:\论文\MML2026_Project\data\raw"
OUT = r"D:\论文\MML2026_Project\figures\MedQConflict_quality_examples.pptx"

clean = json.load(open(os.path.join(PROC, "diag_quality_clean.json"), encoding="utf-8"))
rec = next(x for x in clean if x["dataset"] == "slake")
kinds = ["clean", "gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]
pretty = ["Clean", "Gaussian noise", "Gaussian blur", "Occlusion", "Low contrast"]
paths = [os.path.join(RAW, "slake", rec["image"])]
for k in kinds[1:]:
    d = json.load(open(os.path.join(PROC, f"diag_quality_{k}.json"), encoding="utf-8"))
    row = next(x for x in d if x["qid"] == rec["qid"] and x["dataset"] == rec["dataset"] and x["question"] == rec["question"])
    paths.append(os.path.join(RAW, "slake", row["image"]))

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(4.8)
slide = prs.slides.add_slide(prs.slide_layouts[6])
t = slide.shapes.add_textbox(Inches(0.4), Inches(0.15), Inches(12.5), Inches(0.45))
r = t.text_frame.paragraphs[0].add_run()
r.text = "SLAKE test image quality perturbations"
r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = RGBColor(30,30,30)

for i, (p, lab) in enumerate(zip(paths, pretty)):
    x = 0.35 + i * 2.58
    slide.shapes.add_picture(p, Inches(x), Inches(0.75), width=Inches(2.35))
    tb = slide.shapes.add_textbox(Inches(x), Inches(3.45), Inches(2.35), Inches(0.45))
    pr = tb.text_frame.paragraphs[0]; pr.alignment = PP_ALIGN.CENTER
    rr = pr.add_run(); rr.text = lab; rr.font.size = Pt(14); rr.font.bold = True
    rr.font.color.rgb = RGBColor(40,40,40)

caption = slide.shapes.add_textbox(Inches(0.35), Inches(4.05), Inches(12.5), Inches(0.55))
rr = caption.text_frame.paragraphs[0].add_run()
rr.text = ("Same question and gold answer, with synthetic image degradations used for the quality diagnostics. "
           "The quality agent is trained only on perturbations of training images. All images are real SLAKE data.")
rr.font.size = Pt(11); rr.font.color.rgb = RGBColor(90,90,90)

prs.save(OUT)
print("saved", OUT)
