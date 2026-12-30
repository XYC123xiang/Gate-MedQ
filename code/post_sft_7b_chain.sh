#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
# Wait for the 7B SFT final checkpoint.
while ! grep -q "saved final" experiments/a_sft_7b.log 2>/dev/null; do
  sleep 60
done
bash code/eval_7b.sh experiments/a_sft_7b/final a_sft_7b > experiments/eval_a_sft_7b.log 2>&1
bash code/run_medevo_full.sh experiments/a_sft_7b/final a_sft_7b > experiments/a_medevo_7b_chain.log 2>&1
bash code/run_kg_repair.sh experiments/a_sft_7b/final a_sft_7b > experiments/a_kginfo_7b_chain.log 2>&1
echo A_7B_MODULES_DONE
