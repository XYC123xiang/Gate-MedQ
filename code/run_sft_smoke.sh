#!/bin/bash
# Smoke-test the QLoRA SFT pipeline (32 samples, 4 optimizer steps).
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/train_sft.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --out_dir experiments/sft_smoke \
  --max_samples 32 --max_steps 4 --grad_accum 1 \
  --log_every 1 --save_every 1000
