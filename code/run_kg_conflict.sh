#!/bin/bash
# Usage: bash code/run_kg_conflict.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
for ds in slake vqarad; do
  $PY code/multiagent_eval.py \
    --model_path models/Qwen2.5-VL-3B-Instruct \
    --adapter "$ADAPTER" \
    --data_path "data/processed/diag_kg_clean_${ds}.json" \
    --out_dir "experiments/kgclean_${TAG}_${ds}"
  $PY code/multiagent_eval.py \
    --model_path models/Qwen2.5-VL-3B-Instruct \
    --adapter "$ADAPTER" \
    --data_path "data/processed/diag_kg_conflict_${ds}.json" \
    --out_dir "experiments/kgconflict_${TAG}_${ds}"
  $PY code/eval_kg_conflict_metrics.py \
    --clean "experiments/kgclean_${TAG}_${ds}/multiagent.jsonl" \
    --conflict "experiments/kgconflict_${TAG}_${ds}/multiagent.jsonl" \
    --out "experiments/kgconflict_${TAG}_${ds}/metrics.json"
done
