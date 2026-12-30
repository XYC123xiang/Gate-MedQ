# -*- coding: utf-8 -*-
"""Image-quality detector diagnostic (no model): clean vs corrupted AUROC."""
import argparse
import json
import os

import numpy as np
from sklearn.metrics import roc_auc_score

from common import PROC_DIR, RAW_DIR, load_json
from compute_quality import image_features


def scores(rows):
    raw = []
    for x in rows:
        base = RAW_DIR / ("slake" if x["dataset"] == "slake" else "vqa_rad")
        sharp, contrast, bright, size = image_features(base / x["image"])
        raw.append([np.log1p(sharp), contrast, bright, size])
    return np.asarray(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PROC_DIR.parents[1] / "experiments" / "quality_detection_metrics.json"))
    args = ap.parse_args()
    clean = load_json(PROC_DIR / "diag_quality_clean.json")
    clean_feat = scores(clean)
    results = {}
    for kind in ["gaussian_noise", "gaussian_blur", "occlusion", "low_contrast"]:
        corr = load_json(PROC_DIR / f"diag_quality_{kind}.json")
        corr_feat = scores(corr)
        # normalize each feature by the clean distribution quantiles
        mu = clean_feat.mean(axis=0)
        sd = clean_feat.std(axis=0) + 1e-8
        clean_s = ((clean_feat - mu) / sd).mean(axis=1)
        corr_s = ((corr_feat - mu) / sd).mean(axis=1)
        # higher = better image quality; corrupted images should have lower mean
        y = np.r_[np.ones(len(clean_s)), np.zeros(len(corr_s))]
        s = np.r_[clean_s, corr_s]
        # clean=1, corrupted=0; the quality score is high for clean images
        auc = roc_auc_score(y, s)
        results[kind] = {
            "auroc_clean_vs_corrupt": float(auc),
            "clean_mean": float(clean_s.mean()),
            "corrupt_mean": float(corr_s.mean()),
            "n_clean": len(clean_s),
            "n_corrupt": len(corr_s),
        }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
