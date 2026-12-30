# -*- coding: utf-8 -*-
"""Evaluate a Qwen2.5-VL-3B/QLoRA checkpoint on SLAKE-EN and VQA-RAD test sets."""
import argparse
import json
import os
import sys
import time

import torch

from common import (
    PROJECT_ROOT, PROC_DIR, MODEL_ID, load_json, load_processor, load_base_model,
    load_lora_model, preprocess, preprocess_text_only, move_inputs, clean_answer,
)


def get_mmedpo_eval():
    path = str(PROJECT_ROOT / "code" / "third_party" / "MMedPO" / "eval")
    if path not in sys.path:
        sys.path.insert(0, path)
    import eval_vqa
    return eval_vqa


def generate(model, processor, rec, max_new_tokens=24, text_only=False):
    if text_only:
        inputs = preprocess_text_only(processor, rec["question"], answer=None)
    else:
        inputs = preprocess(processor, rec, answer=None)
    inputs = move_inputs(inputs)
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_beams=1,
            use_cache=True,
        )
    prompt_len = inputs["input_ids"].shape[1]
    gen = out[0, prompt_len:]
    return clean_answer(processor.tokenizer.decode(gen, skip_special_tokens=True))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--adapter", default="")
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--max_new_tokens", type=int, default=24)
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--text_only", action="store_true")
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    processor = load_processor(args.model_path, max_pixels=args.max_pixels,
                               cache_dir=args.cache_dir or None)
    base = load_base_model(args.model_path, quantize=True, cache_dir=args.cache_dir or None)
    model = load_lora_model(base, args.adapter, is_trainable=False) if args.adapter else base
    model.eval()
    model.config.use_cache = True

    rows = load_json(args.data_path)
    total = len(rows)
    if args.limit > 0:
        rows = rows[:args.limit]
    preds = []
    t0 = time.time()
    for i, rec in enumerate(rows):
        ans = generate(model, processor, rec, args.max_new_tokens, text_only=args.text_only)
        preds.append({
            "question_id": rec.get("qid", ""),
            "image": rec.get("image_name", ""),
            "question": rec["question"],
            "answer": ans,
            "gt_answer": rec["answer"],
            "answer_type": rec["answer_type"],
            "dataset": rec.get("dataset", ""),
        })
        if (i + 1) % 25 == 0:
            print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)

    pred_path = os.path.join(args.out_dir, "predictions.jsonl")
    with open(pred_path, "w", encoding="utf-8") as f:
        for x in preds:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    # MMedPO-compatible evaluation: recall for OPEN, yes/no accuracy for CLOSED
    mmedpo = get_mmedpo_eval()
    gt = [{"question_id": x.get("qid", ""), "answer": x["answer"], "answer_type": x["answer_type"]} for x in rows]
    pred = [{"question_id": x.get("qid", ""), "answer": x["answer"]} for x in preds]
    metrics = mmedpo.evaluate(gt, pred, os.path.basename(args.data_path))
    metrics["num_samples"] = len(rows)
    metrics["elapsed_sec"] = time.time() - t0
    with open(os.path.join(args.out_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=1)
    print(json.dumps(metrics, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    main()
