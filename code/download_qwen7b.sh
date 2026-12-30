#!/bin/bash
# Download Qwen2.5-VL-7B-Instruct model files from ModelScope (small files + index shards).
set -e
DEST=/root/autodl-tmp/mml2026/models/Qwen2.5-VL-7B-Instruct
BASE="https://www.modelscope.cn/models/Qwen/Qwen2.5-VL-7B-Instruct/resolve/master"
mkdir -p "$DEST"
cd "$DEST"
for f in config.json configuration.json generation_config.json preprocessor_config.json chat_template.json tokenizer.json tokenizer_config.json vocab.json merges.txt added_tokens.json model.safetensors.index.json; do
  if [ ! -s "$f" ]; then
    echo "downloading $f"
    curl -L --retry 5 --silent --show-error -C - -o "$f" "$BASE/$f" || true
  fi
done
/root/miniconda3/bin/python - <<'PY'
import json, os
p='model.safetensors.index.json'
try:
    d=json.load(open(p))
    names=sorted(set(d.get('weight_map',{}).values()))
    open('shards.txt','w').write('\n'.join(names)+'\n')
    print('\n'.join(names))
except Exception as e:
    print('ERR parsing index', e)
    raise
PY
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if [ ! -s "$f" ]; then
    echo "downloading $f"
    curl -L --retry 5 --silent --show-error -C - -o "$f" "$BASE/$f"
  fi
done < shards.txt
echo "ALL DONE"
ls -lh
