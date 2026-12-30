# -*- coding: utf-8 -*-
"""Compact dataset overview figure for the A-line report (actual examples)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = r"D:\论文\MML2026_V2\figures\dataset_overview.png"
SLAKE_IMG = r"D:\论文\MML2026_Project\data\raw\slake\imgs\xmlab102\source.jpg"
VQA_IMG = r"D:\论文\MML2026_Project\data\raw\vqa_rad\images_octomed\synpic42202.jpg"

fig = plt.figure(figsize=(8.6, 5.4), dpi=200)
fig.patch.set_facecolor("white")

fig.text(0.5, 0.965, "SLAKE-EN 与 VQA-RAD：数据是什么、长什么样、怎么用",
         ha="center", va="top", fontsize=14.5, fontweight="bold", color="#1f2d3d")
fig.text(0.5, 0.915,
         "医学视觉问答（Med-VQA）：给图像 + 问题，输出短答案；CLOSED=是/否判断，OPEN=开放短答",
         ha="center", va="top", fontsize=8.3, color="#52606d")

def panel(x, y, w, h, color):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
                                      transform=fig.transFigure, facecolor=color,
                                      edgecolor="#b8c2cc", linewidth=0.9, zorder=0))

def image_axis(x, y, w, h, path):
    ax = fig.add_axes([x, y, w, h], zorder=10)
    ax.imshow(Image.open(path).convert("RGB"))
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_edgecolor("#7b8794"); s.set_linewidth(0.8)

# SLAKE
panel(0.025, 0.30, 0.455, 0.585, "#f4f8fd")
fig.text(0.050, 0.845, "SLAKE-EN", fontsize=11.2, fontweight="bold", color="#14508a")
fig.text(0.050, 0.810, "CT / MRI 图像 + 问题；含 2,461 个英文 KG 三元组",
         fontsize=7.0, color="#425466")
image_axis(0.055, 0.455, 0.145, 0.285, SLAKE_IMG)
fig.text(0.220, 0.730,
         "What modality is used to take this image?\n→ CT   [OPEN]",
         fontsize=8.6, color="#1f2d3d", va="top")
fig.text(0.220, 0.625,
         "Does the picture contain lung?\n→ Yes   [CLOSED]",
         fontsize=8.6, color="#1f2d3d", va="top")
fig.text(0.050, 0.395,
         "Train 4,919  /  Val 1,053  /  Test 1,061",
         fontsize=8.8, fontweight="bold", color="#14508a")
fig.text(0.050, 0.350,
         "KG 2,461 triples；test 不参与训练；图片缺失为 0",
         fontsize=7.0, color="#52606d")

# VQA-RAD
panel(0.515, 0.30, 0.455, 0.585, "#fff8ee")
fig.text(0.540, 0.845, "VQA-RAD", fontsize=11.2, fontweight="bold", color="#9b5200")
fig.text(0.540, 0.810, "放射学图像 + 问题；官方 train 3,064，去重后 3,042",
         fontsize=7.0, color="#425466")
image_axis(0.545, 0.455, 0.145, 0.285, VQA_IMG)
fig.text(0.710, 0.730,
         "Is there evidence of an aortic aneurysm?\n→ yes   [CLOSED]",
         fontsize=8.6, color="#1f2d3d", va="top")
fig.text(0.710, 0.625,
         "How is the patient oriented?\n→ Posterior-Anterior   [OPEN]",
         fontsize=8.6, color="#1f2d3d", va="top")
fig.text(0.540, 0.395,
         "Train 3,042  /  Test 451",
         fontsize=8.8, fontweight="bold", color="#9b5200")
fig.text(0.540, 0.350,
         "与测试集精确重叠的 22 条训练行已剔除；test 只用于报告",
         fontsize=7.0, color="#52606d")

# usage boxes
fig.text(0.035, 0.265, "怎么用（训练 / 评测）", fontsize=9.5, fontweight="bold", color="#1f2d3d")
boxes = [
    (0.035, "合并 7,961 QA", "→ 共享 7B SFT 底座", "#e8f1fb"),
    (0.255, "SLAKE train 4,919", "→ SLAKE LoRA 专家", "#e6f4ea"),
    (0.475, "VQA train 3,042", "→ VQA LoRA 专家", "#fff1d6"),
    (0.695, "官方 test 1,061 / 451", "→ 只评测，不训练", "#f2f2f2"),
]
for x, a, b, col in boxes:
    fig.patches.append(FancyBboxPatch((x, 0.110), 0.20, 0.115,
                                      boxstyle="round,pad=0.006,rounding_size=0.012",
                                      transform=fig.transFigure, facecolor=col,
                                      edgecolor="#b8c2cc", linewidth=0.9))
    fig.text(x + 0.10, 0.190, a, ha="center", fontsize=8.3, fontweight="bold", color="#1f2d3d")
    fig.text(x + 0.10, 0.155, b, ha="center", fontsize=7.2, color="#425466")

fig.text(0.035, 0.060,
         "证据门控只使用检索到的 kg_text，不使用 QA gold triple；SLAKE KG 用于 VQA 的 KG+OPEN 二次修复。",
         fontsize=7.0, color="#52606d")
fig.text(0.035, 0.025,
         "SLAKE: 4,919 / 1,053 / 1,061；VQA-RAD: 3,064 / 451，去重后 train 3,042；合并 SFT 7,961。",
         fontsize=7.0, color="#52606d")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved", OUT)
