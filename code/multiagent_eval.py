# -*- coding: utf-8 -*-
"""Shared-backbone multi-agent inference: image agent, KG agent, text-prior agent."""
import argparse
import json
import os
import re
import time

from common import (
    MODEL_ID, load_json, load_processor, load_base_model, load_lora_model,
    generate_custom, clean_answer,
)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", str(s).lower()).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--max_new_tokens", type=int, default=24)
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--skip_text_prior", action="store_true")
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
    with open(os.path.join(args.out_dir, "multiagent.jsonl"), "w", encoding="utf-8") as f:
        for i, rec in enumerate(rows):
            a = generate_custom(model, processor, rec, prompt=rec["question"], use_image=True,
                                max_new_tokens=args.max_new_tokens)
            kg_text = rec.get("kg_text", "")
            b = None
            if kg_text:
                prompt = (
                    "Use the following medical knowledge when it is relevant. "
                    "If it conflicts with the image, rely on the image.\n"
                    f"Medical knowledge:\n{kg_text}\n"
                    f"Question: {rec['question']}\n"
                    "Answer with a short word or phrase."
                )
                b = generate_custom(model, processor, rec, prompt=prompt, use_image=True,
                                    max_new_tokens=args.max_new_tokens)
            c = None
            if not args.skip_text_prior:
                c = generate_custom(model, processor, rec, prompt=rec["question"], use_image=False,
                                    max_new_tokens=args.max_new_tokens)
            kg_conflict = bool(b is not None and norm(b) != norm(a))
            text_conflict = bool(c is not None and norm(c) != norm(a))
            # knowledge-based SLAKE questions can be routed to the KG agent;
            # for vision-only questions the image agent is the default.
            final = a
            if rec.get("question_type") == "KG" and b is not None:
                final = b
            out = {
                "qid": rec.get("qid", ""),
                "dataset": rec.get("dataset", ""),
                "image": rec.get("image", ""),
                "question": rec["question"],
                "gt_answer": rec["answer"],
                "answer_type": rec["answer_type"],
                "question_type": rec.get("question_type", ""),
                "kg_entities": rec.get("kg_entities", []),
                "kg_used": bool(kg_text),
                "single_answer": a,
                "kg_answer": b,
                "text_prior_answer": c,
                "kg_conflict": kg_conflict,
                "text_conflict": text_conflict,
                "any_conflict": bool(kg_conflict or text_conflict),
                "final_answer": final,
            }
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
            if (i + 1) % 25 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    print("done", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
