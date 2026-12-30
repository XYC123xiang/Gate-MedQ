# -*- coding: utf-8 -*-
"""Aggregate SFT/DPO diagnostic metrics into a compact table."""
import argparse
import json
import os

from common import PROJECT_ROOT

KINDS = ["clean", "gaussian_noise", "gaussian_blur", "occlusion", "low_contrast",
         "missing_image", "mismatch_image"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = PROJECT_ROOT / "experiments"
    out = {}
    for k in KINDS:
        p = root / f"diag_{args.tag}_{k}" / "metrics.json"
        if not p.exists():
            continue
        m = json.load(open(p, encoding="utf-8"))
        out[k] = {
            "closed_accuracy": m.get("yes_no_accuracy"),
            "open_recall": m.get("recall"),
            "open_f1": m.get("f1_score"),
            "open_exact": m.get("exact_match_score"),
            "bleu": m.get("bleu_score"),
            "num_samples": m.get("num_samples"),
            "elapsed_sec": m.get("elapsed_sec"),
        }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
