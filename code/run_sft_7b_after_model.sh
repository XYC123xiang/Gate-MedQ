#!/bin/bash
set -e
cd /root/autodl-tmp/mml2026
# Wait until the download script prints ALL DONE.
while ! grep -q "ALL DONE" notes/model7b_download.log 2>/dev/null; do
  sleep 60
done
bash code/run_sft_7b.sh > experiments/a_sft_7b.log 2>&1
echo A_SFT_7B_DONE
