# -*- coding: utf-8 -*-
"""Bootstrap CIs and paired comparisons for closed accuracy / open recall."""
import argparse
import json
import random
import sys
from collections import defaultdict

import numpy as np

from common import PROJECT_ROOT, load_jsonl


def get_mmedpo():
    path = str(PROJECT_ROOT / "code" / "third_party" / "MMedPO" / "eval")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eval_vqa
    return eval_vqa


def per_row(rows, mmedpo):
    closed, opn = [], []
    for x in rows:
        gt = mmedpo.normalize_word(x["gt_answer"].lower())
        pred = mmedpo.normalize_word(x["answer"].lower())
        if x["answer_type"] == "CLOSED":
            closed.append(1.0 if gt in pred else 0.0)
        else:
            # calculate_f1score returns (f1, precision, recall)
            closed.append(np.nan)
            opn.append(mmedpo.calculate_f1score(pred, gt)[2])
    return np.asarray(closed), np.asarray(opn)


def summarize(closed, opn, rng, nboot=2000):
    out = {}
    for name, arr in [("closed_accuracy", closed), ("open_recall", opn)]:
        v = arr[~np.isnan(arr)]
        if len(v) == 0:
            out[name] = None
            continue
        idx = rng.integers(0, len(v), size=(nboot, len(v)))
        scores = v[idx].mean(axis=1)
        out[name] = {"mean": float(v.mean()), "ci95": [float(np.quantile(scores, 0.025)),
                                                       float(np.quantile(scores, 0.975))],
                     "n": int(len(v))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", action="append", required=True, help="label=path")
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    mmedpo = get_mmedpo()
    rng = np.random.default_rng(args.seed)
    models = {}
    for spec in args.pred:
        label, path = spec.split("=", 1)
        models[label] = load_jsonl(path)
    # group by dataset, keep qid alignment
    by = defaultdict(dict)
    for label, rows in models.items():
        for x in rows:
            ds = x.get("dataset", "")
            by[ds].setdefault(label, {})[x["question_id"]] = x
    out = {}
    for ds, d in by.items():
        out[ds] = {}
        # use the first model's qid order as reference
        ref_label = sorted(d.keys())[0]
        ref_ids = list(d[ref_label].keys())
        for label in sorted(d.keys()):
            rows = [d[label][q] for q in ref_ids if q in d[label]]
            closed, opn = per_row(rows, mmedpo)
            out[ds][label] = summarize(closed, opn, rng, args.boot)
        # paired comparisons vs first model
        for label in sorted(d.keys()):
            if label == ref_label:
                continue
            common = [q for q in ref_ids if q in d[label]]
            a = [d[ref_label][q] for q in common if q in d[ref_label]]
            b = [d[label][q] for q in common if q in d[label]]
            ca, oa = per_row(a, mmedpo)
            cb, ob = per_row(b, mmedpo)
            pair = {}
            for name, xa, xb in [("closed_accuracy", ca, cb), ("open_recall", oa, ob)]:
                mask = ~np.isnan(xa) & ~np.isnan(xb)
                xa, xb = xa[mask], xb[mask]
                if len(xa) == 0:
                    pair[name] = None
                    continue
                idx = rng.integers(0, len(xa), size=(args.boot, len(xa)))
                diff = xb[idx].mean(axis=1) - xa[idx].mean(axis=1)
                p = 2 * min(np.mean(diff <= 0), np.mean(diff >= 0))
                pair[name] = {"diff_mean": float(xb.mean() - xa.mean()),
                              "ci95": [float(np.quantile(diff, 0.025)), float(np.quantile(diff, 0.975))],
                              "p_two_sided": float(min(1.0, p)), "n": int(len(xa))}
            out[ds][f"{label}_vs_{ref_label}"] = pair
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
