#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
ADAPTER=experiments/a_sft_7b_vqa/final
MODEL=models/Qwen2.5-VL-7B-Instruct
for name in diag_quality_clean diag_quality_gaussian_noise diag_quality_gaussian_blur diag_quality_occlusion diag_quality_low_contrast diag_missing_image diag_mismatch_image diag_kg_clean_slake diag_kg_conflict_slake diag_kg_clean_vqarad diag_kg_conflict_vqarad; do
  $PY code/eval_model.py --model_path "$MODEL" --adapter "$ADAPTER" --data_path "data/processed/${name}.json" --out_dir "experiments/a_diag_${name}" > /dev/null 2>&1
  echo "DONE ${name}"
done
echo A_7B_DIAG_DONE
