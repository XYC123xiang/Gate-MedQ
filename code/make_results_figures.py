# -*- coding: utf-8 -*-
"""Create result figures from the actual experiment metrics."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = r"D:\论文\MML2026_Project\figures"
os.makedirs(OUT, exist_ok=True)

# Main results with bootstrap 95% CIs (closed/open), from bootstrap JSON.
# Values: mean, low, high
data = {
    "SFT": {
        "slake_closed": (81.01, 77.16, 84.62), "slake_open": (78.52, 75.32, 81.65),
        "vqarad_closed": (83.46, 79.04, 87.87), "vqarad_open": (41.75, 35.48, 48.22),
    },
    "MMedPO": {
        "slake_closed": (81.25, 77.40, 84.86), "slake_open": (73.43, 70.21, 76.55),
        "vqarad_closed": (79.04, 73.90, 84.19), "vqarad_open": (26.00, 20.46, 31.64),
    },
    "QC-MMedPO": {
        "slake_closed": (81.25, 77.64, 85.10), "slake_open": (73.73, 70.36, 76.90),
        "vqarad_closed": (79.41, 74.63, 84.19), "vqarad_open": (28.42, 22.49, 34.37),
    },
}
models = ["SFT", "MMedPO", "QC-MMedPO"]
colors = ["#4C78A8", "#F58518", "#54A24B"]

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for ax, metric, title in [(axes[0], "open", "Open recall"), (axes[1], "closed", "Closed accuracy")]:
    x = np.arange(2)
    width = 0.24
    for i, m in enumerate(models):
        vals = [data[m][f"slake_{metric}"][0], data[m][f"vqarad_{metric}"][0]]
        lo = [data[m][f"slake_{metric}"][0] - data[m][f"slake_{metric}"][1],
              data[m][f"vqarad_{metric}"][0] - data[m][f"vqarad_{metric}"][1]]
        hi = [data[m][f"slake_{metric}"][2] - data[m][f"slake_{metric}"][0],
              data[m][f"vqarad_{metric}"][2] - data[m][f"vqarad_{metric}"][0]]
        ax.bar(x + (i - 1) * width, vals, width, label=m, color=colors[i], yerr=[lo, hi],
               capsize=2, error_kw={"elinewidth": 0.8})
    ax.set_xticks(x); ax.set_xticklabels(["SLAKE-EN", "VQA-RAD"])
    ax.set_ylim(0, 100); ax.set_ylabel("Score (%)"); ax.set_title(title)
    ax.grid(axis="y", alpha=0.25)
axes[0].legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "main_results.png"), dpi=200, bbox_inches="tight")
plt.close(fig)

# Efficiency bubbles: x training GPU hours, y average open recall, size prompt tokens.
# cumulative training GPU hours: SFT 0.988 h; +DPO 0.527 h (MMedPO) / 0.518 h (QC).
pts = [
    ("SFT", 0.988, (78.52 + 41.75) / 2, 259, "#4C78A8"),
    ("MMedPO", 1.515, (73.43 + 26.00) / 2, 259, "#F58518"),
    ("QC-MMedPO", 1.506, (73.73 + 28.42) / 2, 259, "#54A24B"),
    ("QC-MMedPO + MA", 1.506, (74.13 + 28.42) / 2, 419, "#B279A2"),
]
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for name, x, y, tok, c in pts:
    axes[0].scatter(x, y, s=tok * 2.2, color=c, alpha=0.55, edgecolors=c)
    off = {"SFT": (-10, 10), "MMedPO": (-16, -16), "QC-MMedPO": (6, 8), "QC-MMedPO + MA": (8, -18)}[name]
    axes[0].annotate(name, (x, y), xytext=off, textcoords="offset points", fontsize=8)
axes[0].set_xlabel("Cumulative training GPU hours (SFT + DPO)")
axes[0].set_ylabel("Average Open recall (%)")
axes[0].set_xlim(0.8, 1.7); axes[0].set_ylim(45, 64)
axes[0].set_title("(a) Training cost"); axes[0].grid(alpha=0.25)
# inference latency (s/query), average over two test sets
lat = [
    ("SFT", 0.296, (78.52 + 41.75) / 2, 259, "#4C78A8"),
    ("MMedPO", 0.284, (73.43 + 26.00) / 2, 259, "#F58518"),
    ("QC-MMedPO", 0.270, (73.73 + 28.42) / 2, 259, "#54A24B"),
    ("QC-MMedPO + MA", 0.676, (74.13 + 28.42) / 2, 419, "#B279A2"),
]
for name, x, y, tok, c in lat:
    axes[1].scatter(x, y, s=tok * 2.2, color=c, alpha=0.55, edgecolors=c)
    off = {"SFT": (8, -6), "MMedPO": (8, -12), "QC-MMedPO": (8, 8), "QC-MMedPO + MA": (8, 8)}[name]
    axes[1].annotate(name, (x, y), xytext=off, textcoords="offset points", fontsize=8)
axes[1].set_xlabel("Inference latency (s/query)"); axes[1].set_ylabel("Average Open recall (%)")
axes[1].set_ylim(46, 64)
axes[1].set_title("(b) Inference cost"); axes[1].grid(alpha=0.25)
fig.suptitle("Bubble size = prompt tokens/query; Open recall averaged over SLAKE-EN and VQA-RAD", y=1.02, fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "efficiency_bubble.png"), dpi=200, bbox_inches="tight")
plt.close(fig)
print("saved main_results.png and efficiency_bubble.png")
