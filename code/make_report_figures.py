# -*- coding: utf-8 -*-
"""Make data/quality example figures for the report (real dataset images)."""
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from common import PROC_DIR, RAW_DIR, PROJECT_ROOT, load_json

OUT = PROJECT_ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def raw_path(rec, image_field="image"):
    base = RAW_DIR / ("slake" if rec["dataset"] == "slake" else "vqa_rad")
    return base / rec[image_field]


def quality_examples():
    clean = load_json(PROC_DIR / "diag_quality_clean.json")
    # pick a SLAKE example with a unique image name so the paths are easy to inspect
    rec = next(x for x in clean if x["dataset"] == "slake")
    kinds = ["clean", "gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]
    paths = [raw_path(rec)]
    for k in kinds[1:]:
        d = load_json(PROC_DIR / f"diag_quality_{k}.json")
        row = next(x for x in d if x["qid"] == rec["qid"] and x["dataset"] == rec["dataset"] and x["question"] == rec["question"])
        paths.append(raw_path(row))
    pretty = ["clean", "Gaussian noise", "Gaussian blur", "occlusion", "low contrast"]
    fig, axes = plt.subplots(1, 5, figsize=(15, 3.4))
    for ax, p, label in zip(axes, paths, pretty):
        ax.imshow(Image.open(p).convert("RGB"))
        ax.set_title(label, fontsize=11)
        ax.axis("off")
    fig.suptitle("SLAKE test image quality perturbations", fontsize=12)
    fig.tight_layout()
    out = OUT / "quality_examples.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("saved", out)


def data_examples():
    slake = load_json(PROC_DIR / "slake_en_test_kg.json")
    vqa = load_json(PROC_DIR / "vqarad_test_kg.json")
    s = next((x for x in slake if x.get("question_type") == "KG"
              and "respiratory" in x["question"].lower() and x.get("kg_evidence")), None)
    if s is None:
        s = next(x for x in slake if x.get("kg_evidence"))
    v = vqa[0]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.0))
    for ax, rec, title in [(axes[0], s, "SLAKE (with retrieved KG)"), (axes[1], v, "VQA-RAD")]:
        ax.imshow(Image.open(raw_path(rec)).convert("RGB"))
        ax.axis("off")
        ax.set_title(title, fontsize=11)
    text_s = f"Q: {s['question']}\nA: {s['answer']}\nKG: {s['kg_text'][:260]}"
    text_v = f"Q: {v['question']}\nA: {v['answer']}"
    fig.text(0.02, 0.04, text_s, fontsize=9, va="bottom", wrap=True)
    fig.text(0.52, 0.04, text_v, fontsize=9, va="bottom", wrap=True)
    fig.suptitle("Dataset examples", fontsize=12)
    fig.tight_layout(rect=[0, 0.18, 1, 1])
    out = OUT / "data_examples.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    quality_examples()
    data_examples()
