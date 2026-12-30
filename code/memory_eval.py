# -*- coding: utf-8 -*-
"""MoMKD-inspired inference-time memory: retrieval of training QA + EMA answer prototypes."""
import argparse
import json
import os
import re
import time

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from common import (
    PROC_DIR, MODEL_ID, load_json, load_processor, load_base_model, load_lora_model,
    generate_custom,
)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", str(s).lower()).strip()


def build_memory():
    rows = load_json(PROC_DIR / "sft_train_clean.json")
    texts = [x["question"] for x in rows]
    vec = TfidfVectorizer(max_features=30000, ngram_range=(1, 2), lowercase=True)
    X = vec.fit_transform(texts)
    # EMA prototypes of question TF-IDF vectors per normalized answer
    proto = {}
    for i, x in enumerate(rows):
        a = norm(x["answer"])
        v = X[i].toarray().ravel()
        if a not in proto:
            proto[a] = v.copy()
        else:
            proto[a] = 0.9 * proto[a] + 0.1 * v
    return rows, vec, X, proto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--top_k", type=int, default=3)
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--use_image", action="store_true", default=True)
    ap.add_argument("--text_only", action="store_true")
    ap.add_argument("--use_proto", action="store_true")
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    use_image = not args.text_only

    mem_rows, vec, X, proto = build_memory()
    print("memory bank", len(mem_rows), "answers", len(proto), flush=True)
    rows = load_json(args.data_path)
    if args.limit > 0:
        rows = rows[:args.limit]

    processor = load_processor(args.model_path, max_pixels=args.max_pixels,
                               cache_dir=args.cache_dir or None)
    base = load_base_model(args.model_path, quantize=True, cache_dir=args.cache_dir or None)
    model = load_lora_model(base, args.adapter, is_trainable=False)
    model.eval()
    model.config.use_cache = True

    t0 = time.time()
    with open(os.path.join(args.out_dir, "memory_eval.jsonl"), "w", encoding="utf-8") as f:
        for i, rec in enumerate(rows):
            qv = vec.transform([rec["question"]])
            sims = cosine_similarity(qv, X).ravel()
            idx = np.argsort(-sims)[:args.top_k]
            examples = []
            for j in idx:
                examples.append(f"Q: {mem_rows[j]['question']}\nA: {mem_rows[j]['answer']}")
            prompt = (
                "Here are similar training questions and their answers:\n"
                + "\n".join(examples)
                + f"\nQuestion: {rec['question']}\n"
                "Answer with a short word or phrase."
            )
            if args.use_proto and proto:
                pv = qv.toarray().ravel()
                names = list(proto.keys())
                P = np.stack([proto[a] for a in names])
                # cosine with prototypes (all vectors are non-negative)
                sims_p = (P @ pv) / (np.linalg.norm(P, axis=1) * (np.linalg.norm(pv) + 1e-8) + 1e-8)
                top_p = np.argsort(-sims_p)[:3]
                prompt = ("Answer memory candidates: "
                          + "; ".join(names[k] for k in top_p) + "\n" + prompt)
            ans = generate_custom(model, processor, rec, prompt=prompt, use_image=use_image,
                                  max_new_tokens=24)
            y = {
                "qid": rec.get("qid", ""),
                "dataset": rec.get("dataset", ""),
                "question": rec["question"],
                "gt_answer": rec["answer"],
                "answer_type": rec["answer_type"],
                "answer": ans,
                "use_image": use_image,
            }
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
            if (i + 1) % 25 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    print("done", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
