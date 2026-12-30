# -*- coding: utf-8 -*-
"""Create quality / missing-image / image-question-mismatch diagnostic manifests."""
import json
import os
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from common import PROC_DIR, RAW_DIR

SEED = 2026
rng = random.Random(SEED)


def stratified_sample(rows, n=50):
    open_rows = [x for x in rows if x["answer_type"] == "OPEN"]
    closed_rows = [x for x in rows if x["answer_type"] == "CLOSED"]
    n_open = n // 2
    n_closed = n - n_open
    rng.shuffle(open_rows)
    rng.shuffle(closed_rows)
    return open_rows[:n_open] + closed_rows[:n_closed]


def open_image(rec):
    base = RAW_DIR / ("slake" if rec["dataset"] == "slake" else "vqa_rad")
    return Image.open(base / rec["image"]).convert("RGB")


def save_under_raw(rec, subdir, img):
    base = RAW_DIR / ("slake" if rec["dataset"] == "slake" else "vqa_rad")
    # Keep the original relative path (e.g. imgs/xmlab0/source.jpg) to avoid
    # collisions: all SLAKE images are called source.jpg but live in img folders.
    rel = Path(subdir) / Path(rec["image"])
    out = base / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=95)
    return str(rel).replace("\\", "/")


def corrupt(img, kind):
    arr = np.asarray(img).astype(np.float32) / 255.0
    if kind == "gaussian_noise":
        noise = np.random.RandomState(SEED).normal(0, 0.08, arr.shape)
        arr = np.clip(arr + noise, 0, 1)
        return Image.fromarray((arr * 255).astype(np.uint8))
    if kind == "gaussian_blur":
        return img.filter(ImageFilter.GaussianBlur(radius=2.0))
    if kind == "occlusion":
        im = img.copy()
        w, h = im.size
        bw, bh = int(w * 0.35), int(h * 0.25)
        x0 = (w - bw) // 2
        y0 = (h - bh) // 2
        from PIL import ImageDraw
        ImageDraw.Draw(im).rectangle([x0, y0, x0 + bw, y0 + bh], fill=(0, 0, 0))
        return im
    if kind == "low_contrast":
        arr = 0.5 + (arr - 0.5) * 0.45
        return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    raise ValueError(kind)


def main():
    rows = []
    for f in ["slake_en_test.json", "vqarad_test.json"]:
        d = json.load(open(PROC_DIR / f, encoding="utf-8"))
        rows += stratified_sample(d, 50)
    print("selected", len(rows))
    with open(PROC_DIR / "diag_quality_clean.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)

    corruptions = ["gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]
    for kind in corruptions:
        out = []
        for rec in rows:
            img = open_image(rec)
            c = corrupt(img, kind)
            rel = save_under_raw(rec, f"diag/quality/{kind}", c)
            y = dict(rec)
            y["original_image"] = rec["image"]
            y["image"] = rel
            y["diagnostic"] = f"quality_{kind}"
            out.append(y)
        with open(PROC_DIR / f"diag_quality_{kind}.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print(kind, len(out))

    # missing image: a black image of the original size
    out = []
    for rec in rows:
        img = open_image(rec)
        black = Image.new("RGB", img.size, (0, 0, 0))
        rel = save_under_raw(rec, "diag/missing", black)
        y = dict(rec)
        y["original_image"] = rec["image"]
        y["image"] = rel
        y["diagnostic"] = "missing_image"
        out.append(y)
    with open(PROC_DIR / "diag_missing_image.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("missing_image", len(out))

    # image-question mismatch: use another image from the same dataset
    out = []
    by_ds = {}
    for rec in rows:
        by_ds.setdefault(rec["dataset"], []).append(rec)
    for rec in rows:
        candidates = [x for x in by_ds[rec["dataset"]] if x["image"] != rec["image"]]
        other = rng.choice(candidates)
        y = dict(rec)
        y["original_image"] = rec["image"]
        y["image"] = other["image"]
        y["image_name"] = other.get("image_name", Path(other["image"]).name)
        y["mismatch_with_qid"] = other.get("qid", "")
        y["diagnostic"] = "image_question_mismatch"
        out.append(y)
    with open(PROC_DIR / "diag_mismatch_image.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("mismatch_image", len(out))


if __name__ == "__main__":
    main()
