#!/bin/bash
# Usage: bash code/run_quality_diag.sh <adapter_dir> <tag>
set -e
ADAPTER=$1
TAG=$2
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
for kind in clean gaussian_noise gaussian_blur occlusion low_contrast; do
  if [ "$kind" = "clean" ]; then
    D=data/processed/diag_quality_clean.json
  else
    D=data/processed/diag_quality_${kind}.json
  fi
  $PY code/eval_model.py \
    --model_path models/Qwen2.5-VL-3B-Instruct \
    --adapter "$ADAPTER" \
    --data_path "$D" \
    --out_dir "experiments/diag_${TAG}_${kind}"
done
for kind in missing_image mismatch_image; do
  $PY code/eval_model.py \
    --model_path models/Qwen2.5-VL-3B-Instruct \
    --adapter "$ADAPTER" \
    --data_path "data/processed/diag_${kind}.json" \
    --out_dir "experiments/diag_${TAG}_${kind}"
done
