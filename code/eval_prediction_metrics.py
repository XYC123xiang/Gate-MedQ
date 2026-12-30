# -*- coding: utf-8 -*-
"""Score one or more answer fields in a prediction JSONL using MMedPO eval_vqa."""
import argparse
import json
import os
import sys

from common import PROJECT_ROOT, load_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--keys", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rows = load_jsonl(args.predictions)
    path = str(PROJECT_ROOT / "code" / "third_party" / "MMedPO" / "eval")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eval_vqa
    out = {"n": len(rows)}
    for key in args.keys:
        gt = [{"question_id": x.get("qid", x.get("question_id", "")),
               "answer": x["gt_answer"], "answer_type": x["answer_type"]} for x in rows]
        pred = [{"question_id": x.get("qid", x.get("question_id", "")),
                 "answer": x[key]} for x in rows]
        out[key] = eval_vqa.evaluate(gt, pred, key)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
