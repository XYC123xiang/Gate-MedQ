#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_sft.py \
  --model_path models/Qwen2.5-VL-7B-Instruct \
  --init_adapter experiments/a_sft_7b/final \
  --data_path data/processed/vqarad_train_clean.json \
  --out_dir experiments/a_sft_7b_vqa \
  --epochs 1 --grad_accum 8 --lr 5e-5 \
  --log_every 20 --save_every 1000
