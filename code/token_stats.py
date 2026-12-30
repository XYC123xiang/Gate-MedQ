# -*- coding: utf-8 -*-
"""Measure prompt token counts for single-agent / KG / text-only prompts."""
import argparse
import json
import os
import numpy as np

from common import (
    PROC_DIR, MODEL_ID, load_json, load_processor, preprocess, preprocess_prompt,
    preprocess_text_only,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    p = load_processor(args.model_path, max_pixels=args.max_pixels, cache_dir=args.cache_dir or None)
    rows = load_json(args.data_path)
    if args.limit > 0:
        rows = rows[:args.limit]
    vals = {"standard": [], "kg": [], "text_only": []}
    for i, rec in enumerate(rows):
        inp = preprocess(p, rec, answer=None)
        vals["standard"].append(int(inp["input_ids"].shape[1]))
        if rec.get("kg_text"):
            prompt = (
                "Use the following medical knowledge when it is relevant. "
                "If it conflicts with the image, rely on the image.\n"
                f"Medical knowledge:\n{rec['kg_text']}\n"
                f"Question: {rec['question']}\n"
                "Answer with a short word or phrase."
            )
            inp = preprocess_prompt(p, rec, prompt, answer=None)
            vals["kg"].append(int(inp["input_ids"].shape[1]))
        inp = preprocess_text_only(p, rec["question"], answer=None)
        vals["text_only"].append(int(inp["input_ids"].shape[1]))
    out = {"n": len(rows)}
    for k, v in vals.items():
        if v:
            a = np.array(v, dtype=np.float64)
            out[k] = {"mean": float(a.mean()), "median": float(np.median(a)),
                      "p95": float(np.percentile(a, 95)), "max": float(a.max())}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
