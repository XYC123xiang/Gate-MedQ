# -*- coding: utf-8 -*-
"""Test answer-type prompts on CLOSED VQA questions with a fixed adapter."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in [HERE / "third_party" / "MMedPO" / "eval",
             HERE.parent.parent / "MML2026_Project" / "code" / "third_party" / "MMedPO" / "eval",
             Path("/root/autodl-tmp/mml2026/code/third_party/MMedPO/eval")]:
    if cand.exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))
sys.path.insert(0, str(HERE))
from common import load_json, load_processor, load_base_model, load_lora_model, generate_custom
import eval_vqa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default="models/Qwen2.5-VL-7B-Instruct")
    ap.add_argument("--prompt_suffix", default="Answer with yes or no.")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    processor = load_processor(args.model_path, max_pixels=448 * 448)
    base = load_base_model(args.model_path, quantize=True)
    model = load_lora_model(base, args.adapter, is_trainable=False)
    model.eval(); model.config.use_cache = True
    rows = [r for r in load_json(args.data_path) if r["answer_type"] == "CLOSED"]
    t0 = time.time()
    outs = []
    with open(os.path.join(args.out_dir, "closed_prompt.jsonl"), "w", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            prompt = r["question"] + "\n" + args.prompt_suffix
            ans = generate_custom(model, processor, r, prompt=prompt, use_image=True, max_new_tokens=8)
            y = {"qid": r["qid"], "dataset": r["dataset"], "question": r["question"],
                 "gt_answer": r["answer"], "answer_type": r["answer_type"], "answer": ans}
            outs.append(y)
            f.write(json.dumps(y, ensure_ascii=False) + "\n")
            if (i + 1) % 25 == 0:
                print(f"[{i+1}/{len(rows)}] {time.time()-t0:.1f}s", flush=True)
    gt = [{"question_id": r["qid"], "answer": r["gt_answer"], "answer_type": r["answer_type"]} for r in outs]
    pred = [{"question_id": r["qid"], "answer": r["answer"]} for r in outs]
    d = eval_vqa.evaluate(gt, pred, "closed_prompt")
    print(json.dumps(d, ensure_ascii=False, indent=1))
    with open(os.path.join(args.out_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
