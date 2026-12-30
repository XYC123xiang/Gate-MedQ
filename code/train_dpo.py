# -*- coding: utf-8 -*-
"""Weighted DPO on Qwen2.5-VL-3B + SFT LoRA, with cached SFT reference log-probs."""
import argparse
import json
import math
import os
import random
import time

import torch
import torch.nn.functional as F
from transformers import get_cosine_schedule_with_warmup
from peft import prepare_model_for_kbit_training

from common import (
    PROC_DIR, MODEL_ID, load_jsonl, load_processor, load_base_model,
    load_lora_model, answer_logprob_with_grad,
)


def compute_weight(x, mode):
    clin = float(x.get("clinical_weight", 1.0))
    q = float(x.get("quality", 1.0))
    c = float(x.get("conflict", 0.0))
    if mode == "clinical":
        w = clin
    elif mode == "quality":
        w = q
    elif mode == "clinical_quality":
        w = clin * q
    elif mode == "clinical_quality_conflict":
        w = clin * q * (1.0 + c)
    else:
        raise ValueError(mode)
    return max(w, 1e-6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dpo_path", required=True)
    ap.add_argument("--adapter", required=True, help="SFT LoRA adapter")
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--max_steps", type=int, default=-1)
    ap.add_argument("--limit", type=int, default=-1)
    ap.add_argument("--grad_accum", type=int, default=4)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--beta", type=float, default=0.1)
    ap.add_argument("--length_norm", action="store_true",
                    help="normalize chosen/rejected log-probs by answer token count")
    ap.add_argument("--weight_decay", type=float, default=0.0)
    ap.add_argument("--warmup_ratio", type=float, default=0.03)
    ap.add_argument("--weight_mode", default="clinical",
                    choices=["clinical", "quality", "clinical_quality", "clinical_quality_conflict"])
    ap.add_argument("--max_pixels", type=int, default=448 * 448)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--log_every", type=int, default=20)
    ap.add_argument("--save_every", type=int, default=1000)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)
    os.makedirs(args.out_dir, exist_ok=True)

    rows = load_jsonl(args.dpo_path)
    if args.limit > 0:
        rows = rows[:args.limit]
    weights = [compute_weight(x, args.weight_mode) for x in rows]
    mean_w = sum(weights) / max(1, len(weights))
    weights = [w / mean_w for w in weights]
    print("weight mode", args.weight_mode, "n", len(rows), "mean", mean_w,
          "min", min(weights), "max", max(weights), flush=True)

    processor = load_processor(args.model_path, max_pixels=args.max_pixels,
                               cache_dir=args.cache_dir or None)
    base = load_base_model(args.model_path, quantize=True, cache_dir=args.cache_dir or None)
    base = prepare_model_for_kbit_training(base, use_gradient_checkpointing=True)
    model = load_lora_model(base, args.adapter, is_trainable=True)
    model.train()
    if hasattr(model, "enable_input_require_grads"):
        model.enable_input_require_grads()
    model.config.use_cache = False

    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=args.lr, weight_decay=args.weight_decay)
    steps_per_epoch = max(1, math.ceil(len(rows) / args.grad_accum))
    total_steps = args.epochs * steps_per_epoch
    if args.max_steps > 0:
        total_steps = min(total_steps, args.max_steps)
    scheduler = get_cosine_schedule_with_warmup(
        optimizer, int(total_steps * args.warmup_ratio), total_steps
    )

    t0 = time.time()
    step = 0
    micro = 0
    loss_sum = 0.0
    losses = []
    stop = False
    optimizer.zero_grad()
    for epoch in range(args.epochs):
        idxs = list(range(len(rows)))
        random.shuffle(idxs)
        for idx in idxs:
            x = rows[idx]
            rec = {"dataset": x["dataset"], "image": x["image"], "question": x["question"]}
            w = torch.tensor(weights[idx], device=args.device, dtype=torch.float32)
            lp_ch = answer_logprob_with_grad(model, processor, rec, x["chosen"])
            lp_rej = answer_logprob_with_grad(model, processor, rec, x["rejected"])
            ref_ch = torch.tensor(float(x["ref_chosen"]), device=args.device)
            ref_rej = torch.tensor(float(x["ref_rejected"]), device=args.device)
            if args.length_norm:
                n_ch = max(1, int(x.get("n_chosen", 1)))
                n_rej = max(1, int(x.get("n_rejected", 1)))
                lp_ch = lp_ch / n_ch
                lp_rej = lp_rej / n_rej
                ref_ch = ref_ch / n_ch
                ref_rej = ref_rej / n_rej
            logits = args.beta * ((lp_ch - lp_rej) - (ref_ch - ref_rej))
            loss = -w * F.logsigmoid(logits)
            if not torch.isfinite(loss):
                print("WARN non-finite dpo loss at", idx, flush=True)
                optimizer.zero_grad()
                micro = 0
                continue
            (loss / args.grad_accum).backward()
            micro += 1
            loss_sum += float(loss.detach().cpu().item())
            if micro >= args.grad_accum:
                torch.nn.utils.clip_grad_norm_(trainable, 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                micro = 0
                step += 1
                if step % args.log_every == 0:
                    avg = loss_sum / (args.log_every * args.grad_accum)
                    losses.append({"step": step, "loss": avg, "elapsed": time.time() - t0})
                    print(f"dpo step {step}/{total_steps} loss {avg:.4f} elapsed {time.time()-t0:.1f}s", flush=True)
                    loss_sum = 0.0
                if args.save_every > 0 and step % args.save_every == 0:
                    ck = os.path.join(args.out_dir, f"checkpoint-{step}")
                    model.save_pretrained(ck)
                    print("saved", ck, flush=True)
                if args.max_steps > 0 and step >= args.max_steps:
                    stop = True
                    break
            if stop:
                break
        if stop:
            break
        if micro > 0:
            torch.nn.utils.clip_grad_norm_(trainable, 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            micro = 0

    final_dir = os.path.join(args.out_dir, "final")
    model.save_pretrained(final_dir)
    processor.save_pretrained(final_dir)
    with open(os.path.join(args.out_dir, "loss_history.json"), "w", encoding="utf-8") as f:
        json.dump(losses, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out_dir, "dpo_args.json"), "w", encoding="utf-8") as f:
        json.dump({"args": vars(args), "n": len(rows), "mean_weight": mean_w}, f, ensure_ascii=False, indent=1)
    print("saved final", final_dir, "time", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
