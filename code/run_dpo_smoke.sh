#!/bin/bash
# Smoke test weighted DPO with cached reference log-probs.
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_dpo.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter experiments/sft_full/final \
  --dpo_path data/processed/dpo_pairs_clean_ref.jsonl \
  --out_dir experiments/dpo_smoke \
  --weight_mode clinical --limit 16 --max_steps 2 --grad_accum 1 \
  --lr 5e-5 --log_every 1 --save_every 1000
