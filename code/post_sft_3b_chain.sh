#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
while ! grep -q "saved final" experiments/a_sft_3b.log 2>/dev/null; do
  sleep 60
done
bash code/eval_3b_a.sh > experiments/eval_a_sft_3b.log 2>&1
echo A_3B_EVAL_DONE
