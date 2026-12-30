# -*- coding: utf-8 -*-
"""A-line efficiency bubble chart."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = r"D:\论文\MML2026_V2\figures\a_efficiency_bubble.png"
# name, cumulative training GPU hours, avg open recall over SLAKE/VQA, trainable params (M), color
pts = [
    ("3B SFT", 0.988, (79.28 + 41.98) / 2, 37.15, "#4C78A8"),
    ("7B SFT", 0.878, (79.55 + 43.27) / 2, 47.59, "#F58518"),
    ("7B VQA expert", 0.878 + 0.321, (79.93 + 54.81) / 2, 47.59, "#54A24B"),
    ("7B SLAKE expert", 0.878 + 0.517, (80.20 + 41.99) / 2, 47.59, "#B279A2"),
    ("GATE dual experts", 0.878 + 0.321 + 0.517, (80.46 + 55.74) / 2, 95.18, "#E45756"),
]
fig, ax = plt.subplots(figsize=(8.2, 4.6))
for name, x, y, p, c in pts:
    ax.scatter(x, y, s=p * 7, color=c, alpha=0.55, edgecolors=c)
    off = {"3B SFT": (-16, 8), "7B SFT": (4, -16), "7B VQA expert": (8, 4),
           "7B SLAKE expert": (-16, -18), "GATE dual experts": (4, 4)}[name]
    ax.annotate(name, (x, y), xytext=off, textcoords="offset points", fontsize=8)
ax.set_xlabel("Cumulative training GPU hours (shared SFT + domain adapters)")
ax.set_ylabel("Average Open recall (%) over SLAKE-EN and VQA-RAD")
ax.set_xlim(0.65, 1.95)
ax.set_ylim(57, 71)
ax.grid(alpha=0.25)
ax.set_title("Bubble size = trainable parameters (M); GATE dual uses two LoRA adapters")
fig.tight_layout()
fig.savefig(out, dpi=200, bbox_inches="tight")
print("saved", out)
