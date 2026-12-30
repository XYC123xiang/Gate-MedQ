#!/bin/bash
# Evaluate the SFT adapter on SLAKE-EN and VQA-RAD test sets.
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/eval_model.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter experiments/sft_full/final \
  --data_path data/processed/slake_en_test.json \
  --out_dir experiments/eval_sft_slake
$PY code/eval_model.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter experiments/sft_full/final \
  --data_path data/processed/vqarad_test.json \
  --out_dir experiments/eval_sft_vqarad
