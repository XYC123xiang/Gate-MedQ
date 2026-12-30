# -*- coding: utf-8 -*-
"""Train a lightweight image-quality agent on synthetic corruptions of training images."""
import argparse
import json
import os
import random
from pathlib import Path

import joblib
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import median_filter
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler

from common import PROC_DIR, RAW_DIR, load_json, PROJECT_ROOT
from make_quality_diagnostics import corrupt


def features_for_image(path):
    im = Image.open(path).convert("L")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w = arr.shape
    lap = (
        -4.0 * arr[1:-1, 1:-1]
        + arr[:-2, 1:-1] + arr[2:, 1:-1]
        + arr[1:-1, :-2] + arr[1:-1, 2:]
    )
    sharp = float(np.var(lap)) if lap.size else 0.0
    contrast = float(np.std(arr))
    brightness = float(1.0 - abs(float(np.mean(arr)) - 0.5))
    size = float(min(h, w)) / 512.0
    med = median_filter(arr, size=3)
    res = arr - med
    gy, gx = np.gradient(arr)
    grad = np.sqrt(gx * gx + gy * gy)
    mask = grad < np.percentile(grad, 30)
    noise = float(np.std(res[mask])) if mask.any() else 0.0
    # center-patch statistics help detect occlusion and local blur
    c0, c1 = h // 4, max(h // 4 + 1, 3 * h // 4)
    r0, r1 = w // 4, max(w // 4 + 1, 3 * w // 4)
    center = arr[c0:c1, r0:r1]
    center_std = float(np.std(center)) if center.size else 0.0
    center_dark = float(np.mean(center < 0.05)) if center.size else 0.0
    center_mean = float(np.mean(center)) if center.size else 0.0
    return [np.log1p(sharp), contrast, brightness, size, noise,
            center_std, center_dark, center_mean]


def raw_image_path(rec):
    return RAW_DIR / ("slake" if rec["dataset"] == "slake" else "vqa_rad") / str(rec["image"]).replace("\\", "/")


def sample_train(n_per_ds=50, seed=2026):
    rng = random.Random(seed)
    rows = load_json(PROC_DIR / "sft_train_clean.json")
    out = []
    for ds in ["slake", "vqa_rad"]:
        cand = [x for x in rows if x["dataset"] == ds]
        rng.shuffle(cand)
        out += cand[:n_per_ds]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_metrics", default=str(PROJECT_ROOT / "experiments" / "quality_agent_metrics.json"))
    ap.add_argument("--model_out", default=str(PROJECT_ROOT / "experiments" / "quality_agent.joblib"))
    args = ap.parse_args()
    os.makedirs(os.path.dirname(args.out_metrics), exist_ok=True)

    train_recs = sample_train(100)
    feats, labels, meta = [], [], []
    for rec in train_recs:
        p = raw_image_path(rec)
        feats.append(features_for_image(p))
        labels.append(0)
        meta.append({"dataset": rec["dataset"], "qid": rec.get("qid", ""), "kind": "clean",
                     "image": rec["image"], "label": 0})
        img = Image.open(p).convert("RGB")
        for kind in ["gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]:
            c = corrupt(img, kind)
            base = RAW_DIR / ("slake" if rec["dataset"] == "slake" else "vqa_rad")
            rel = Path("diag/train_quality") / kind / Path(rec["image"])
            out = base / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            c.save(out, quality=95)
            feats.append(features_for_image(out))
            labels.append(1)
            meta.append({"dataset": rec["dataset"], "qid": rec.get("qid", ""), "kind": kind,
                         "image": str(rel).replace("\\", "/"), "label": 1})
    X = np.asarray(feats, dtype=np.float64)
    y = np.asarray(labels, dtype=np.int64)
    scaler = StandardScaler().fit(X)
    clf = LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced")
    clf.fit(scaler.transform(X), y)
    cv = cross_val_score(clf, scaler.transform(X), y, cv=5, scoring="roc_auc")
    joblib.dump({"scaler": scaler, "clf": clf}, args.model_out)

    # evaluate on held-out clean/corrupted test diagnostics
    results = {"train_n": len(y), "train_clean": int((y == 0).sum()), "train_corrupt": int((y == 1).sum()),
               "cv_auroc": float(cv.mean()), "cv_auroc_std": float(cv.std())}
    clean = load_json(PROC_DIR / "diag_quality_clean.json")
    clean_X = np.asarray([features_for_image(raw_image_path(x)) for x in clean])
    clean_p = clf.predict_proba(scaler.transform(clean_X))[:, 1]
    per_kind = {}
    for kind in ["gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]:
        corr = load_json(PROC_DIR / f"diag_quality_{kind}.json")
        Xc = np.asarray([features_for_image(raw_image_path(x)) for x in corr])
        pc = clf.predict_proba(scaler.transform(Xc))[:, 1]
        y_test = np.r_[np.zeros(len(clean_p)), np.ones(len(pc))]
        s = np.r_[clean_p, pc]
        per_kind[kind] = {"auroc_corrupt": float(roc_auc_score(y_test, s)),
                          "mean_clean_p": float(clean_p.mean()),
                          "mean_corrupt_p": float(pc.mean())}
    results["test_per_corruption"] = per_kind
    with open(args.out_metrics, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
