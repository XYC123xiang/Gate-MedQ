#!/bin/bash
# Usage: bash code/eval_adapter.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/eval_model.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/slake_en_test.json \
  --out_dir "experiments/eval_${TAG}_slake"
$PY code/eval_model.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/vqarad_test.json \
  --out_dir "experiments/eval_${TAG}_vqarad"
