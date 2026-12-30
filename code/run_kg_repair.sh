#!/bin/bash
# Usage: bash code/run_kg_repair.sh <adapter_dir> <tag> [model_path]
set -e
ADAPTER=$1
TAG=$2
MODEL=${3:-models/Qwen2.5-VL-7B-Instruct}
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
for ds in slake vqarad; do
  if [ "$ds" = "slake" ]; then DATA=data/processed/slake_en_test_kg.json; else DATA=data/processed/vqarad_test_kg.json; fi
  $PY code/kg_evidence_repair.py --model_path "$MODEL" --adapter "$ADAPTER" --data_path "$DATA" --out_dir "experiments/a_kg_${TAG}_${ds}"
  $PY code/eval_gated_medevo.py --predictions "experiments/a_kg_${TAG}_${ds}/kg_repair.jsonl" --out "experiments/a_kg_${TAG}_${ds}/metrics.json" --mode kg_only
  $PY code/eval_gated_medevo.py --predictions "experiments/a_kg_${TAG}_${ds}/kg_repair.jsonl" --out "experiments/a_kg_${TAG}_${ds}/metrics_kg_open.json" --mode kg_open
done
