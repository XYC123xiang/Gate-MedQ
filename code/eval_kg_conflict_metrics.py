# -*- coding: utf-8 -*-
"""Metrics for clean-KG vs conflicting-KG multi-agent diagnostics."""
import argparse
import json
import os
import sys

import numpy as np
from sklearn.metrics import roc_auc_score

from common import PROJECT_ROOT, load_jsonl


def get_mmedpo():
    path = str(PROJECT_ROOT / "code" / "third_party" / "MMedPO" / "eval")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eval_vqa
    return eval_vqa


def score(rows, key, mmedpo):
    gt = [{"question_id": x["qid"], "answer": x["gt_answer"], "answer_type": x["answer_type"]} for x in rows]
    pred = [{"question_id": x["qid"], "answer": x[key]} for x in rows]
    return mmedpo.evaluate(gt, pred, key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", required=True)
    ap.add_argument("--conflict", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    clean = load_jsonl(args.clean)
    conflict = load_jsonl(args.conflict)
    mmedpo = get_mmedpo()
    out = {"n_clean": len(clean), "n_conflict": len(conflict)}
    out["clean_single"] = score(clean, "single_answer", mmedpo)
    out["clean_final"] = score(clean, "final_answer", mmedpo)
    out["conflict_single"] = score(conflict, "single_answer", mmedpo)
    out["conflict_final"] = score(conflict, "final_answer", mmedpo)
    # safe fallback: if the KG agent disagrees with the image agent, use image agent
    safe = []
    for x in conflict:
        y = dict(x)
        y["safe_answer"] = x["single_answer"] if x.get("kg_conflict") else x["final_answer"]
        safe.append(y)
    out["conflict_safe"] = score(safe, "safe_answer", mmedpo)
    # detector AUROC: conflict set vs clean set, score = 1 if kg conflict flag else 0
    y = np.r_[np.zeros(len(clean)), np.ones(len(conflict))]
    s = np.r_[[1 if x.get("kg_conflict") else 0 for x in clean],
              [1 if x.get("kg_conflict") else 0 for x in conflict]]
    out["kg_conflict_flag_auroc"] = float(roc_auc_score(y, s))
    out["kg_conflict_rate_clean"] = float(np.mean(s[:len(clean)]))
    out["kg_conflict_rate_conflict"] = float(np.mean(s[len(clean):]))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
