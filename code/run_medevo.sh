#!/bin/bash
# Usage: bash code/run_medevo.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/medevo_repair.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/diag_quality_clean.json \
  --out_dir "experiments/medevo_${TAG}"
$PY code/eval_prediction_metrics.py \
  --predictions "experiments/medevo_${TAG}/medevo_repair.jsonl" \
  --keys initial_answer repaired_answer \
  --out "experiments/medevo_${TAG}/metrics.json"
