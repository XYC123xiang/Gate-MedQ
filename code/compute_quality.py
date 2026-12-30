# -*- coding: utf-8 -*-
"""Compute per-pair quality signals for DPO (image quality + SFT confidence)."""
import argparse
import json
import os
import numpy as np
import joblib
from PIL import Image

from common import PROC_DIR, RAW_DIR, load_jsonl


def image_features(path):
    im = Image.open(path).convert("L")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w = arr.shape
    # simple Laplacian
    lap = (
        -4.0 * arr[1:-1, 1:-1]
        + arr[:-2, 1:-1] + arr[2:, 1:-1]
        + arr[1:-1, :-2] + arr[1:-1, 2:]
    )
    sharp = float(np.var(lap)) if lap.size else 0.0
    contrast = float(np.std(arr))
    brightness = float(1.0 - abs(float(np.mean(arr)) - 0.5))
    size = float(min(h, w)) / 512.0
    return sharp, contrast, brightness, size


def rank01(values):
    a = np.asarray(values, dtype=np.float64)
    order = np.argsort(a)
    ranks = np.empty(len(a), dtype=np.float64)
    ranks[order] = np.arange(len(a), dtype=np.float64)
    return (ranks + 1.0) / (len(a) + 1.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in_path", default=str(PROC_DIR / "dpo_pairs_clean_ref.jsonl"))
    ap.add_argument("--out_path", default=str(PROC_DIR / "dpo_pairs_clean_ref_q.jsonl"))
    ap.add_argument("--agent_path", default=str(PROC_DIR.parents[1] / "experiments" / "quality_agent.joblib"))
    args = ap.parse_args()
    rows = load_jsonl(args.in_path)
    agent = None
    if args.agent_path and os.path.exists(args.agent_path):
        from quality_agent import features_for_image
        agent = joblib.load(args.agent_path)
    else:
        features_for_image = None
    # cache image features
    feat_cache = {}
    agent_cache = {}
    for x in rows:
        base = RAW_DIR / ("slake" if x["dataset"] == "slake" else "vqa_rad")
        p = base / x["image"]
        key = str(p)
        if key not in feat_cache:
            feat_cache[key] = image_features(p)
        if agent is not None and key not in agent_cache:
            X = np.asarray([features_for_image(p)], dtype=np.float64)
            p_corrupt = float(agent["clf"].predict_proba(agent["scaler"].transform(X))[0, 1])
            agent_cache[key] = p_corrupt
    # features by dataset, normalize within dataset
    by_ds = {}
    for i, x in enumerate(rows):
        by_ds.setdefault(x["dataset"], []).append(i)
    quality = [0.0] * len(rows)
    img_q = [0.0] * len(rows)
    conf = [0.0] * len(rows)
    agent_q = [0.0] * len(rows)
    for ds, idxs in by_ds.items():
        # feature arrays
        arr = np.array([feat_cache[str(RAW_DIR / ("slake" if ds == "slake" else "vqa_rad") / rows[i]["image"])] for i in idxs])
        sharp_r = rank01(np.log1p(arr[:, 0]))
        contrast_r = rank01(arr[:, 1])
        bright_r = rank01(arr[:, 2])
        size_r = rank01(arr[:, 3])
        iq = (sharp_r + contrast_r + bright_r + size_r) / 4.0
        confs = np.array([rows[i]["ref_chosen"] / max(1, rows[i]["n_chosen"]) for i in idxs])
        conf_r = rank01(confs)
        if agent is not None:
            ps = np.array([agent_cache[str(RAW_DIR / ("slake" if ds == "slake" else "vqa_rad") / rows[i]["image"])] for i in idxs])
            aq = rank01(1.0 - ps)
        else:
            aq = np.ones(len(idxs))
        for j, i in enumerate(idxs):
            img_q[i] = float(iq[j])
            conf[i] = float(conf_r[j])
            agent_q[i] = float(aq[j])
            if agent is not None:
                quality[i] = float(max(0.05, min(1.0, 0.30 * iq[j] + 0.40 * aq[j] + 0.30 * conf_r[j])))
            else:
                quality[i] = float(max(0.05, min(1.0, 0.5 * iq[j] + 0.5 * conf_r[j])))
    with open(args.out_path, "w", encoding="utf-8") as f:
        for i, x in enumerate(rows):
            y = dict(x)
            y["image_quality"] = img_q[i]
            y["confidence_quality"] = conf[i]
            y["quality_agent_quality"] = agent_q[i]
            y["quality"] = quality[i]
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
    print("wrote", args.out_path, len(rows), flush=True)


if __name__ == "__main__":
    main()
