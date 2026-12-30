#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/kg_evidence_repair.py \
  --model_path models/Qwen2.5-VL-7B-Instruct \
  --adapter experiments/a_sft_7b_vqa/final \
  --data_path data/processed/vqarad_test_kg.json \
  --out_dir experiments/a_kg_vqaex_vqarad
$PY code/eval_gated_medevo.py \
  --predictions experiments/a_kg_vqaex_vqarad/kg_repair.jsonl \
  --out experiments/a_kg_vqaex_vqarad/metrics.json --mode kg_only
$PY code/eval_gated_medevo.py \
  --predictions experiments/a_kg_vqaex_vqarad/kg_repair.jsonl \
  --out experiments/a_kg_vqaex_vqarad/metrics_kg_open.json --mode kg_open
echo A_KG_VQAEX_DONE
