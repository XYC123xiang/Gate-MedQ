#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
$PY code/eval_model.py --model_path models/Qwen2.5-VL-3B-Instruct --adapter experiments/a_sft_3b/final --data_path data/processed/slake_en_test.json --out_dir experiments/eval_a_sft_3b_slake
$PY code/eval_model.py --model_path models/Qwen2.5-VL-3B-Instruct --adapter experiments/a_sft_3b/final --data_path data/processed/vqarad_test.json --out_dir experiments/eval_a_sft_3b_vqarad
