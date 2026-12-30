#!/bin/bash
# 7B QLoRA SFT baseline for A (same combined 7,961 training set).
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_sft.py \
  --model_path models/Qwen2.5-VL-7B-Instruct \
  --out_dir experiments/a_sft_7b \
  --epochs 1 --grad_accum 8 --lr 1e-4 \
  --log_every 20 --save_every 1000
