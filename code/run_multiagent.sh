#!/bin/bash
# Usage: bash code/run_multiagent.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/multiagent_eval.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/slake_en_test_kg.json \
  --out_dir "experiments/multiagent_${TAG}_slake"
$PY code/eval_multiagent_metrics.py \
  --predictions "experiments/multiagent_${TAG}_slake/multiagent.jsonl" \
  --out "experiments/multiagent_${TAG}_slake/metrics.json"
$PY code/multiagent_eval.py \
  --model_path models/Qwen2.5-VL-3B-Instruct \
  --adapter "$ADAPTER" \
  --data_path data/processed/vqarad_test_kg.json \
  --out_dir "experiments/multiagent_${TAG}_vqarad"
$PY code/eval_multiagent_metrics.py \
  --predictions "experiments/multiagent_${TAG}_vqarad/multiagent.jsonl" \
  --out "experiments/multiagent_${TAG}_vqarad/metrics.json"
