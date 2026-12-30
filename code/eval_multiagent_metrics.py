# -*- coding: utf-8 -*-
"""Metrics for multi-agent outputs (single / routed final / selective abstention)."""
import argparse
import json
import os
import sys

from common import PROJECT_ROOT, load_jsonl


def get_mmedpo_eval():
    path = str(PROJECT_ROOT / "code" / "third_party" / "MMedPO" / "eval")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eval_vqa
    return eval_vqa


def score(rows, answer_key, mmedpo=None):
    if mmedpo is None:
        mmedpo = get_mmedpo_eval()
    gt = [{"question_id": x["qid"], "answer": x["gt_answer"], "answer_type": x["answer_type"]} for x in rows]
    pred = [{"question_id": x["qid"], "answer": x[answer_key]} for x in rows]
    return mmedpo.evaluate(gt, pred, answer_key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rows = load_jsonl(args.predictions)
    mmedpo = get_mmedpo_eval()
    out = {
        "n": len(rows),
        "single": score(rows, "single_answer", mmedpo),
        "final": score(rows, "final_answer", mmedpo),
    }
    kg_rows = [x for x in rows if x.get("kg_used")]
    if kg_rows:
        out["kg_subset_final"] = score(kg_rows, "final_answer", mmedpo)
        out["kg_subset_single"] = score(kg_rows, "single_answer", mmedpo)
    accepted = [x for x in rows if not x.get("any_conflict")]
    if accepted:
        out["selective_no_conflict"] = {
            "coverage": len(accepted) / len(rows),
            "metrics": score(accepted, "single_answer", mmedpo),
        }
    # simple conflict detection rates (clean vs known mismatch diagnostics can be separate)
    out["conflict_rate"] = sum(1 for x in rows if x.get("any_conflict")) / len(rows)
    out["kg_conflict_rate"] = sum(1 for x in rows if x.get("kg_conflict")) / len(rows)
    out["text_conflict_rate"] = sum(1 for x in rows if x.get("text_conflict")) / len(rows)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
