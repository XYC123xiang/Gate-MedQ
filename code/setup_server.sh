#!/bin/bash
# Setup the MML2026 experiment environment on the GPU server.
set -e
mkdir -p /root/autodl-tmp/mml2026
cd /root/autodl-tmp/mml2026
PY=/root/miniconda3/bin/python
PIP=/root/miniconda3/bin/pip
$PIP install --no-input -q -r requirements.txt
export HF_ENDPOINT=https://hf-mirror.com
$PY - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download(
    "Qwen/Qwen2.5-VL-3B-Instruct",
    local_dir="/root/autodl-tmp/mml2026/models/Qwen2.5-VL-3B-Instruct",
)
print("model downloaded")
PY
