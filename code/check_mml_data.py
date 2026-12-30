import json
import os
from pathlib import Path

root = Path("/root/autodl-tmp/mml2026")
proc = root / "data" / "processed"
raw = root / "data" / "raw"
files = ["sft_train_clean.json", "slake_en_test.json", "vqarad_test.json",
         "slake_en_test_kg.json", "vqarad_test_kg.json"]
for f in files:
    rows = json.load(open(proc / f, encoding="utf-8"))
    missing = 0
    for r in rows:
        base = raw / ("slake" if r.get("dataset") == "slake" else "vqa_rad")
        if not (base / str(r["image"]).replace("\\", "/")).exists():
            missing += 1
    print(f, "n", len(rows), "missing_images", missing)
for m in ["tabulate", "nltk", "qwen_vl_utils", "transformers", "peft", "bitsandbytes", "accelerate"]:
    try:
        mod = __import__(m)
        print(m, "ok", getattr(mod, "__version__", ""))
    except Exception as e:
        print(m, "MISSING", e)
