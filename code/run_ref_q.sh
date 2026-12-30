#!/bin/bash
# Precompute SFT reference log-probs and quality weights for DPO.
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/compute_ref_logps.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter experiments/sft_full/final \
  --out_path data/processed/dpo_pairs_clean_ref.jsonl
$PY code/compute_quality.py \
  --in_path data/processed/dpo_pairs_clean_ref.jsonl \
  --out_path data/processed/dpo_pairs_clean_ref_q.jsonl
