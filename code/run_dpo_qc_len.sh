#!/bin/bash
# Length-normalized quality-weighted DPO (objective ablation).
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_dpo.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter experiments/sft_full/final \
  --dpo_path data/processed/dpo_pairs_clean_ref_q.jsonl \
  --out_dir experiments/dpo_qc_len \
  --weight_mode clinical_quality --epochs 1 --max_steps 500 --grad_accum 4 --lr 5e-5 \
  --beta 0.5 --length_norm --log_every 20 --save_every 1000
