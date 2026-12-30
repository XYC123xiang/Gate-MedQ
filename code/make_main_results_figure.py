# -*- coding: utf-8 -*-
"""Main result bar chart for the A-line report (internal comparison)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = r"D:\论文\MML2026_V2\figures\results_main.png"

slake = {
    "Closed": [81.73, 82.21, 81.97, 81.73],
    "Open":   [79.28, 79.55, 80.20, 80.46],
}
vqa = {
    "Closed": [80.88, 79.04, 84.93, 84.93],
    "Open":   [41.98, 43.27, 54.81, 55.74],
}
labels = ["3B SFT", "7B SFT", "7B domain expert", "GATE + KG"]

fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.3), dpi=200)
fig.suptitle("内部同协议结果：VQA-RAD 提升明显，SLAKE-EN 基本持平", y=0.985, fontsize=13, fontweight="bold", color="#1f2d3d")
fig.text(0.5, 0.900, "Official test set / MMedPO eval_vqa；Closed=yes/no accuracy，Open=token recall",
         ha="center", fontsize=8.0, color="#52606d")

for ax, title, data, ylim, diff in [
    (axes[0], "SLAKE-EN", slake, (70, 87), "vs 7B SFT:  Closed −0.48,  Open +0.91"),
    (axes[1], "VQA-RAD", vqa, (30, 92), "vs 7B SFT:  Closed +5.88,  Open +12.47"),
]:
    x = np.arange(len(labels)); w = 0.36
    b1 = ax.bar(x - w/2, data["Closed"], w, label="Closed", color="#3B6FB6", edgecolor="#244b7a")
    b2 = ax.bar(x + w/2, data["Open"], w, label="Open", color="#F2A33A", edgecolor="#b5771f")
    ax.set_title(title, fontsize=11.5, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=8.3)
    ax.set_ylim(*ylim); ax.set_ylabel("Score (%)", fontsize=9)
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.2f}", (bar.get_x() + bar.get_width()/2, h),
                        xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.2)
    ax.text(0.02, 0.04, diff, transform=ax.transAxes, fontsize=7.6, color="#1f2d3d",
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#f5f7fa", edgecolor="#c8d0d9", linewidth=0.6))

handles, legend_labels = axes[0].get_legend_handles_labels()
fig.legend(handles, legend_labels, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.855),
           frameon=False, fontsize=8.0)
fig.text(0.5, 0.02,
         "Internal same-protocol comparison only. No official MMedPO/MedEvo peer checkpoint was reproduced under the same backbone/protocol.",
         ha="center", fontsize=7.4, color="#7a4a4a")
fig.tight_layout(rect=[0, 0.06, 1, 0.79])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=180, bbox_inches="tight", facecolor="white")
print("saved", OUT)
