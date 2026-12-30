# -*- coding: utf-8 -*-
"""Precompute reference log-probs of chosen/rejected answers under the SFT model."""
import argparse
import json
import os
import time

import torch

from common import (
    PROC_DIR, MODEL_ID, load_jsonl, load_processor, load_base_model,
    load_lora_model, answer_logprob_stats,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dpo_path", default=str(PROC_DIR / "dpo_pairs_clean.jsonl"))
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out_path", default=str(PROC_DIR / "dpo_pairs_clean_ref.jsonl"))
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()

    rows = load_jsonl(args.dpo_path)
    if args.limit > 0:
        rows = rows[:args.limit]
    processor = load_processor(args.model_path, max_pixels=args.max_pixels,
                               cache_dir=args.cache_dir or None)
    base = load_base_model(args.model_path, quantize=True, cache_dir=args.cache_dir or None)
    model = load_lora_model(base, args.adapter, is_trainable=False)
    model.eval()
    model.config.use_cache = False

    t0 = time.time()
    n = 0
    with open(args.out_path, "w", encoding="utf-8") as f:
        for i, x in enumerate(rows):
            rec = {
                "dataset": x["dataset"],
                "image": x["image"],
                "question": x["question"],
            }
            s_ch, n_ch = answer_logprob_stats(model, processor, rec, x["chosen"])
            s_rej, n_rej = answer_logprob_stats(model, processor, rec, x["rejected"])
            y = dict(x)
            y.update({
                "ref_chosen": s_ch,
                "ref_rejected": s_rej,
                "n_chosen": n_ch,
                "n_rejected": n_rej,
            })
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
            n += 1
            if (i + 1) % 50 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    print("wrote", args.out_path, n, "time", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
