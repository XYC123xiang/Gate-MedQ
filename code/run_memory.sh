#!/bin/bash
# Usage: bash code/run_memory.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
# Missing-image diagnostic: text-only baseline vs text-only + MoMKD memory
$PY code/eval_model.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" --text_only \
  --data_path data/processed/diag_missing_image.json \
  --out_dir "experiments/missing_${TAG}_textonly_baseline"
$PY code/memory_eval.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" --text_only \
  --data_path data/processed/diag_missing_image.json \
  --out_dir "experiments/missing_${TAG}_memory_textonly"
$PY code/eval_prediction_metrics.py \
  --predictions "experiments/missing_${TAG}_textonly_baseline/predictions.jsonl" \
  --keys answer --out "experiments/missing_${TAG}_textonly_baseline/metrics.json"
$PY code/eval_prediction_metrics.py \
  --predictions "experiments/missing_${TAG}_memory_textonly/memory_eval.jsonl" \
  --keys answer --out "experiments/missing_${TAG}_memory_textonly/metrics.json"
# Clean-image memory ablation
$PY code/memory_eval.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/diag_quality_clean.json \
  --out_dir "experiments/clean_${TAG}_memory"
$PY code/eval_prediction_metrics.py \
  --predictions "experiments/clean_${TAG}_memory/memory_eval.jsonl" \
  --keys answer --out "experiments/clean_${TAG}_memory/metrics.json"
