# -*- coding: utf-8 -*-
"""MedEvo-style lightweight inference-time error diagnosis and local repair."""
import argparse
import json
import os
import time

from common import (
    MODEL_ID, load_json, load_processor, load_base_model, load_lora_model,
    generate_custom, clean_answer,
)


def parse_error(text):
    text = str(text).upper()
    for c in "VRDK":
        if c in text:
            return c
    return "R"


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
    with open(os.path.join(args.out_dir, "medevo_repair.jsonl"), "w", encoding="utf-8") as f:
        for i, rec in enumerate(rows):
            initial = generate_custom(model, processor, rec, prompt=rec["question"], use_image=True,
                                      max_new_tokens=24)
            err_prompt = (
                f"Question: {rec['question']}\n"
                f"Your previous answer: {initial}\n"
                "Consider the image. Identify the most likely error type for a wrong answer:\n"
                "V = visual misreading, R = reasoning error, D = wrong differential, K = knowledge gap.\n"
                "Reply with exactly one letter."
            )
            err_text = generate_custom(model, processor, rec, prompt=err_prompt, use_image=True,
                                       max_new_tokens=4)
            etype = parse_error(err_text)
            repair_prompt = (
                f"Question: {rec['question']}\n"
                f"Your previous answer: {initial}\n"
                f"Likely error type: {etype}.\n"
                "Re-examine the image and answer the question again. "
                "Answer with a short word or phrase."
            )
            repaired = generate_custom(model, processor, rec, prompt=repair_prompt, use_image=True,
                                       max_new_tokens=24)
            y = {
                "qid": rec.get("qid", ""),
                "dataset": rec.get("dataset", ""),
                "question": rec["question"],
                "gt_answer": rec["answer"],
                "answer_type": rec["answer_type"],
                "initial_answer": initial,
                "error_type": etype,
                "repaired_answer": repaired,
            }
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
            if (i + 1) % 25 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    print("done", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
