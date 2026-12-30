# -*- coding: utf-8 -*-
"""KG/anatomy evidence-guided second-pass repair for MedVQA.

The prompt uses only retrieved KG evidence (kg_text), never a gold triple.
Outputs initial and repaired answers for later gating.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
# server layout: code/ contains common.py; local layout: ../MML2026_Project/code
for cand in [HERE.parent.parent / "MML2026_Project" / "code",
             Path("/root/autodl-tmp/mml2026/code")]:
    if cand.exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))

from common import (
    MODEL_ID, load_json, load_processor, load_base_model, load_lora_model,
    generate_custom,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    processor = load_processor(args.model_path, max_pixels=args.max_pixels,
                               cache_dir=args.cache_dir or None)
    base = load_base_model(args.model_path, quantize=True, cache_dir=args.cache_dir or None)
    model = load_lora_model(base, args.adapter, is_trainable=False)
    model.eval()
    model.config.use_cache = True

    rows = load_json(args.data_path)
    if args.limit > 0:
        rows = rows[:args.limit]
    t0 = time.time()
    out_path = os.path.join(args.out_dir, "kg_repair.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for i, rec in enumerate(rows):
            initial = generate_custom(
                model, processor, rec, prompt=rec["question"], use_image=True,
                max_new_tokens=24,
            )
            kg = (rec.get("kg_text") or "").strip()
            repaired = initial
            if kg:
                prompt = (
                    f"Question: {rec['question']}\n"
                    f"Previous answer: {initial}\n\n"
                    "Retrieved medical knowledge evidence:\n"
                    f"{kg}\n\n"
                    "Re-examine the image. Use the evidence only if it is relevant. "
                    "Check anatomical/structural consistency between the image and the answer. "
                    "If the previous answer conflicts with the image or the evidence, correct it; "
                    "otherwise keep it. Answer with a short word or phrase."
                )
                repaired = generate_custom(
                    model, processor, rec, prompt=prompt, use_image=True,
                    max_new_tokens=24,
                )
            y = {
                "qid": rec.get("qid", ""),
                "dataset": rec.get("dataset", ""),
                "question": rec["question"],
                "gt_answer": rec["answer"],
                "answer_type": rec["answer_type"],
                "initial_answer": initial,
                "repaired_answer": repaired,
                "kg_chars": len(kg),
            }
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
            if (i + 1) % 25 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    print("done", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
