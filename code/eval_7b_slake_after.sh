#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
while ! grep -q "saved final" experiments/a_sft_7b_slake.log 2>/dev/null; do
  sleep 30
done
/root/miniconda3/bin/python code/eval_model.py --model_path models/Qwen2.5-VL-7B-Instruct --adapter experiments/a_sft_7b_slake/final --data_path data/processed/slake_en_test.json --out_dir experiments/eval_a_sft_7b_slake_slake
/root/miniconda3/bin/python code/eval_model.py --model_path models/Qwen2.5-VL-7B-Instruct --adapter experiments/a_sft_7b_slake/final --data_path data/processed/vqarad_test.json --out_dir experiments/eval_a_sft_7b_slake_vqarad
echo A_7B_SLAKE_EVAL_DONE
