# -*- coding: utf-8 -*-
"""Evaluate gated MedEvo outputs: use repaired answer only for OPEN questions."""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in [
    HERE / "third_party" / "MMedPO" / "eval",
    HERE.parent.parent / "MML2026_Project" / "code" / "third_party" / "MMedPO" / "eval",
    Path("/root/autodl-tmp/mml2026/code/third_party/MMedPO/eval"),
]:
    if cand.exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))
import eval_vqa


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="open_only",
                    choices=["initial", "repaired", "open_only", "kg_only", "kg_open"])
    args = ap.parse_args()
    rows = load_jsonl(args.predictions)
    gt = [{"question_id": r["qid"], "answer": r["gt_answer"],
           "answer_type": r["answer_type"]} for r in rows]
    out = {"n": len(rows), "mode": args.mode}

    def score(key, answer_fn):
        pred = [{"question_id": r["qid"], "answer": answer_fn(r)} for r in rows]
        d = eval_vqa.evaluate(gt, pred, key)
        out[key] = d
        print(key, "closed", round(d["yes_no_accuracy"], 2),
              "open", round(d["recall"], 2), "f1", round(d["f1_score"], 2))

    score("initial", lambda r: r["initial_answer"])
    score("repaired", lambda r: r["repaired_answer"])
    if args.mode == "open_only":
        score("gated_open_only",
              lambda r: r["repaired_answer"] if r["answer_type"] == "OPEN" else r["initial_answer"])
    elif args.mode == "kg_only":
        score("gated_kg_only",
              lambda r: r["repaired_answer"] if r.get("kg_chars", 0) > 0 else r["initial_answer"])
    elif args.mode == "kg_open":
        score("gated_kg_and_open",
              lambda r: r["repaired_answer"] if (r.get("kg_chars", 0) > 0 and r["answer_type"] == "OPEN") else r["initial_answer"])
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
