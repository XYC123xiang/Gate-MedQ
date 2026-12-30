# -*- coding: utf-8 -*-
"""Unify SLAKE and VQA-RAD into simple JSON files and extract images."""
import os
import json
import zipfile
import pandas as pd

ROOT = r"D:\论文\MML2026_Project"
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")
os.makedirs(OUT, exist_ok=True)

# ---------- SLAKE images ----------
slake_dir = os.path.join(RAW, "slake")
imgs_dir = os.path.join(slake_dir, "imgs")
if not os.path.isdir(imgs_dir):
    with zipfile.ZipFile(os.path.join(slake_dir, "imgs.zip")) as zf:
        names = [n for n in zf.namelist() if n.startswith("imgs/") and not n.startswith("__MACOSX")]
        for n in names:
            if n.endswith("/"):
                continue
            # skip __MACOSX entries inside imgs
            if "__MACOSX" in n:
                continue
            target = os.path.join(slake_dir, n)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with zf.open(n) as src, open(target, "wb") as dst:
                dst.write(src.read())
    print("extracted SLAKE images", flush=True)

# ---------- VQA-RAD images from OctoMed parquet ----------
vr_dir = os.path.join(RAW, "vqa_rad")
vr_img_dir = os.path.join(vr_dir, "images_octomed")
os.makedirs(vr_img_dir, exist_ok=True)
vr_qa = {}
for split in ["train", "test"]:
    p = os.path.join(vr_dir, "octomed", f"{split}-00000-of-00001.parquet")
    df = pd.read_parquet(p)
    rows = []
    for _, r in df.iterrows():
        img_name = str(r["image_name"])
        img_bytes = r["image"]["bytes"] if isinstance(r["image"], dict) else r["image"]
        img_path = os.path.join(vr_img_dir, img_name)
        if not os.path.exists(img_path):
            with open(img_path, "wb") as f:
                f.write(img_bytes)
        q = str(r["question"])
        q = q.replace(" Answer in a short word or phrase.", "").strip()
        rows.append({
            "qid": str(r["qid"]),
            "image_name": img_name,
            "image": "images_octomed/" + img_name,
            "question": q,
            "answer": str(r["answer"]),
            "answer_type": str(r["answer_type"]),
            "question_type": str(r.get("question_type", "")),
            "image_organ": str(r.get("image_organ", "")),
            "phrase_type": str(r.get("phrase_type", "")),
            "dataset": "vqa_rad",
        })
    vr_qa[split] = rows
    print("VQA-RAD", split, len(rows), "unique images", len(set(x["image_name"] for x in rows)), flush=True)

# ---------- SLAKE English splits ----------
slake_splits = {}
for split in ["train", "validation", "test"]:
    d = json.load(open(os.path.join(slake_dir, f"{split}.json"), encoding="utf-8"))
    rows = []
    for x in d:
        if x.get("q_lang") != "en":
            continue
        img_name = str(x["img_name"]).replace("\\", "/")
        rows.append({
            "qid": str(x.get("qid", "")),
            "image_name": img_name,
            "image": "imgs/" + str(img_name).replace("\\", "/"),
            "question": str(x["question"]).strip(),
            "answer": str(x["answer"]).strip(),
            "answer_type": str(x["answer_type"]),
            "question_type": str(x.get("content_type", "")),
            "modality": str(x.get("modality", "")),
            "location": str(x.get("location", "")),
            "triple": x.get("triple", []),
            "dataset": "slake",
        })
    slake_splits[split] = rows
    print("SLAKE", split, "EN", len(rows), "images", len(set(x["image_name"] for x in rows)), flush=True)

# save
with open(os.path.join(OUT, "slake_en_train.json"), "w", encoding="utf-8") as f:
    json.dump(slake_splits["train"], f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "slake_en_val.json"), "w", encoding="utf-8") as f:
    json.dump(slake_splits["validation"], f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "slake_en_test.json"), "w", encoding="utf-8") as f:
    json.dump(slake_splits["test"], f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "vqarad_train.json"), "w", encoding="utf-8") as f:
    json.dump(vr_qa["train"], f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "vqarad_test.json"), "w", encoding="utf-8") as f:
    json.dump(vr_qa["test"], f, ensure_ascii=False, indent=1)

# combined SFT
sft_train = slake_splits["train"] + vr_qa["train"]
with open(os.path.join(OUT, "sft_train.json"), "w", encoding="utf-8") as f:
    json.dump(sft_train, f, ensure_ascii=False, indent=1)
print("combined SFT train", len(sft_train), flush=True)

# ---------- MMedPO preference pairs -> unified DPO JSONL ----------
pref_dir = os.path.join(ROOT, "code", "third_party", "MMedPO", "data")
dpo_rows = []
for fname, dataset in [("slake_dpo_weighted.json", "slake"), ("vqa-rad_dpo_weighted.json", "vqa_rad")]:
    d = json.load(open(os.path.join(pref_dir, fname), encoding="utf-8"))
    for x in d:
        q = x["conversations"][0]["value"].replace("<image>", "").strip()
        chosen = x["conversations"][1]["value"].strip()
        rejected = x["rejected_conversations"][1]["value"].strip()
        img = x["image"]
        if dataset == "slake":
            image_path = "imgs/" + img.replace("\\", "/")
        else:
            image_path = "images_octomed/" + img.replace("\\", "/")
        dpo_rows.append({
            "dataset": dataset,
            "image": image_path,
            "image_name": img,
            "question": q,
            "chosen": chosen,
            "rejected": rejected,
            "clinical_weight": float(x.get("weighted_score", 1.0)),
        })
with open(os.path.join(OUT, "dpo_pairs.jsonl"), "w", encoding="utf-8") as f:
    for x in dpo_rows:
        f.write(json.dumps(x, ensure_ascii=False) + "\n")
print("DPO pairs", len(dpo_rows), flush=True)
