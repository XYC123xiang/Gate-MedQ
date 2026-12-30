# -*- coding: utf-8 -*-
"""QLoRA SFT for MedQConflict (Qwen2.5-VL-3B)."""
import argparse
import json
import math
import os
import random
import time
from pathlib import Path

import torch
from transformers import get_cosine_schedule_with_warmup

from common import (
    PROJECT_ROOT, PROC_DIR, MODEL_ID, load_json, preprocess, load_processor,
    load_base_model, attach_lora, load_lora_model, move_inputs,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_path", default=str(PROC_DIR / "sft_train_clean.json"))
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", default=MODEL_ID)
    ap.add_argument("--init_adapter", default="", help="continue training an existing LoRA adapter")
    ap.add_argument("--cache_dir", default="")
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--max_steps", type=int, default=-1)
    ap.add_argument("--max_samples", type=int, default=-1)
    ap.add_argument("--grad_accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--weight_decay", type=float, default=0.0)
    ap.add_argument("--warmup_ratio", type=float, default=0.03)
    ap.add_argument("--lora_r", type=int, default=16)
    ap.add_argument("--lora_alpha", type=int, default=32)
    ap.add_argument("--lora_dropout", type=float, default=0.05)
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

    processor = load_processor(
        args.model_path,
        max_pixels=args.max_pixels,
        cache_dir=args.cache_dir or None,
    )
    base = load_base_model(
        args.model_path,
        quantize=True,
        cache_dir=args.cache_dir or None,
    )
    if args.init_adapter:
        from peft import prepare_model_for_kbit_training
        base = prepare_model_for_kbit_training(base, use_gradient_checkpointing=True)
        model = load_lora_model(base, args.init_adapter, is_trainable=True)
    else:
        model = attach_lora(
            base, r=args.lora_r, alpha=args.lora_alpha, dropout=args.lora_dropout
        )
    model.train()
    if hasattr(model, "enable_input_require_grads"):
        model.enable_input_require_grads()
    model.print_trainable_parameters()

    rows = load_json(args.data_path)
    if args.max_samples > 0:
        rows = rows[:args.max_samples]
    # keep a copy of metadata for the run
    with open(os.path.join(args.out_dir, "train_args.json"), "w", encoding="utf-8") as f:
        json.dump({"args": vars(args), "num_samples": len(rows)}, f, ensure_ascii=False, indent=1)

    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=args.lr, weight_decay=args.weight_decay)
    steps_per_epoch = max(1, math.ceil(len(rows) / args.grad_accum))
    total_steps = args.epochs * steps_per_epoch
    if args.max_steps > 0:
        total_steps = min(total_steps, args.max_steps)
    scheduler = get_cosine_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(total_steps * args.warmup_ratio),
        num_training_steps=total_steps,
    )

    version = 0
    step = 0
    micro = 0
    t0 = time.time()
    loss_sum = 0.0
    losses = []
    model.train()
    optimizer.zero_grad()
    stop = False
    for epoch in range(args.epochs):
        idxs = list(range(len(rows)))
        random.shuffle(idxs)
        for idx in idxs:
            rec = rows[idx]
            inputs = preprocess(processor, rec, answer=rec["answer"])
            inputs = move_inputs(inputs, device=args.device)
            outputs = model(**inputs)
            loss = outputs.loss
            if loss is None or not torch.isfinite(loss):
                print("WARN non-finite loss at", idx, flush=True)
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
                    print(f"step {step}/{total_steps} loss {avg:.4f} elapsed {time.time()-t0:.1f}s", flush=True)
                    loss_sum = 0.0
                if args.save_every > 0 and step % args.save_every == 0:
                    version += 1
                    ckpt = os.path.join(args.out_dir, f"checkpoint-{version}")
                    model.save_pretrained(ckpt)
                    print("saved", ckpt, flush=True)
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
    print("saved final", final_dir, "time", time.time() - t0, flush=True)


if __name__ == "__main__":
    main()
