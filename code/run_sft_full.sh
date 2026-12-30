#!/bin/bash
# Full one-epoch QLoRA SFT on combined SLAKE-EN + VQA-RAD training data.
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_sft.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --out_dir experiments/sft_full \
  --epochs 1 --grad_accum 8 --lr 2e-4 \
  --log_every 20 --save_every 1000
