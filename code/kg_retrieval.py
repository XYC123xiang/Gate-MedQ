# -*- coding: utf-8 -*-
"""Lightweight KG retrieval over the SLAKE official knowledge base.

The official SLAKE release provides CSV triples in the form head#relation#tail.
For a question, we retrieve triples whose head is explicitly mentioned in the
question.  The gold `triple` field is deliberately NOT used for retrieval.
"""
import argparse
import json
import re
from pathlib import Path

from common import PROC_DIR, RAW_DIR

KG_DIR = RAW_DIR / "slake" / "KG" / "KG"


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def load_kg():
    triples = []
    for fname in ["en_organ.csv", "en_disease.csv"]:
        p = KG_DIR / fname
        with open(p, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("#")
                if len(parts) < 3:
                    continue
                head, rel, tail = parts[0].strip(), parts[1].strip(), "#".join(parts[2:]).strip()
                # Drop generic placeholder heads/tails from the original KG export.
                if head.lower() in {"organ", "disease"}:
                    continue
                if tail.lower() in {"value", "not clear"}:
                    continue
                triples.append({"head": head, "relation": rel, "tail": tail, "source": fname})
    return triples


def build_index(triples):
    head_map = {}
    for t in triples:
        h = t["head"]
        toks = tuple(tokenize(h))
        if toks:
            head_map.setdefault(toks, h)
    max_len = max((len(k) for k in head_map), default=1)
    return {"head_map": head_map, "max_len": max_len, "triples": triples}


def find_entities(question, index):
    toks = tokenize(question)
    head_map = index["head_map"]
    max_len = index["max_len"]
    found = []
    seen = set()
    for n in range(max_len, 0, -1):
        for i in range(0, len(toks) - n + 1):
            key = tuple(toks[i:i + n])
            if key in head_map:
                h = head_map[key]
                if h not in seen:
                    seen.add(h)
                    found.append(h)
    if not found:
        # simple plural fallback: singularize each token and retry
        toks2 = [t[:-1] if t.endswith("s") and len(t) > 3 else t for t in toks]
        for n in range(max_len, 0, -1):
            for i in range(0, len(toks2) - n + 1):
                key = tuple(toks2[i:i + n])
                if key in head_map:
                    h = head_map[key]
                    if h not in seen:
                        seen.add(h)
                        found.append(h)
    return found


def retrieve(question, index, top_k=5):
    ents = find_entities(question, index)
    ent_set = set(ents)
    hits = [t for t in index["triples"] if t["head"] in ent_set]
    out, seen = [], set()
    for t in hits:
        key = (t["head"], t["relation"], t["tail"])
        if key not in seen:
            seen.add(key)
            out.append(t)
    return ents, out[:top_k]


def format_evidence(triples):
    lines = []
    for t in triples:
        tail = t["tail"]
        if len(tail) > 400:
            tail = tail[:400] + "..."
        lines.append(f"- {t['head']} | {t['relation']} | {tail}")
    return "\n".join(lines)


def annotate_file(data_path, out_path, index, top_k=5):
    rows = json.load(open(data_path, encoding="utf-8"))
    n_with = 0
    for x in rows:
        ents, ev = retrieve(x["question"], index, top_k=top_k)
        x["kg_entities"] = ents
        x["kg_evidence"] = ev
        x["kg_text"] = format_evidence(ev)
        if ev:
            n_with += 1
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{data_path} -> {out_path}: {len(rows)} rows, {n_with} with KG ({n_with/len(rows):.1%})", flush=True)
    return len(rows), n_with


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--top_k", type=int, default=5)
    args = ap.parse_args()
    triples = load_kg()
    index = build_index(triples)
    print("KG triples", len(triples), "head token keys", len(index["head_map"]), flush=True)
    for split in ["train", "val", "test"]:
        annotate_file(PROC_DIR / f"slake_en_{split}.json", PROC_DIR / f"slake_en_{split}_kg.json", index, args.top_k)
    annotate_file(PROC_DIR / "vqarad_train_clean.json", PROC_DIR / "vqarad_train_clean_kg.json", index, args.top_k)
    annotate_file(PROC_DIR / "vqarad_test.json", PROC_DIR / "vqarad_test_kg.json", index, args.top_k)
