# -*- coding: utf-8 -*-
"""Normalize image paths in processed JSON/JSONL files to forward slashes."""
import json
import os
import argparse
from pathlib import Path

from common import PROC_DIR


def fix_obj(x):
    if isinstance(x, dict):
        for k, v in list(x.items()):
            if k in {"image", "original_image"} and isinstance(v, str):
                x[k] = v.replace("\\", "/")
            else:
                fix_obj(v)
    elif isinstance(x, list):
        for v in x:
            fix_obj(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(PROC_DIR))
    args = ap.parse_args()
    d = Path(args.dir)
    nfiles = nfields = 0
    for p in sorted(d.glob("*.json")):
        rows = json.load(open(p, encoding="utf-8"))
        fix_obj(rows)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        nfiles += 1
    for p in sorted(d.glob("*.jsonl")):
        out = []
        for line in open(p, encoding="utf-8"):
            if line.strip():
                x = json.loads(line)
                fix_obj(x)
                out.append(x)
        with open(p, "w", encoding="utf-8") as f:
            for x in out:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        nfiles += 1
    print("normalized", nfiles, "files in", d, flush=True)


if __name__ == "__main__":
    main()
