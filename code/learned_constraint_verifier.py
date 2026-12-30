# -*- coding: utf-8 -*-
"""Learned KG/anatomy constraint verifier on top of CLASP-like entity graphs.

Pilot: train on training QA (gold vs random negatives), evaluate as a selector
between initial and repaired answers on the 100-sample MedEvo diagnostic set.
No test labels are used for training or feature fitting.
"""
import argparse
import collections
import json
import math
import os
import random
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\论文\MML2026_Project")
DATA = ROOT / "data" / "processed"
EVAL = ROOT / "server_results" / "experiments"
sys.path.insert(0, str(ROOT / "code" / "third_party" / "MMedPO" / "eval"))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def graph_from_sample(r):
    ev = r.get("kg_evidence") or []
    adj = collections.defaultdict(set)
    nodes = set()
    rels = collections.Counter()
    for e in ev:
        h = norm(e.get("head", ""))
        t = norm(e.get("tail", ""))
        if not h or not t:
            continue
        nodes.update([h, t])
        adj[h].add(t)
        adj[t].add(h)
        rels[norm(e.get("relation", ""))] += 1
    seeds = [norm(x) for x in (r.get("kg_entities") or []) if norm(x)]
    return nodes, adj, rels, seeds


def ppr(adj, seeds, alpha=0.85, iters=25):
    nodes = list(adj)
    if not nodes:
        return {}
    n = len(nodes)
    rank = {x: 1.0 / n for x in nodes}
    seeds = [s for s in seeds if s in adj]
    if not seeds:
        return {x: 0.0 for x in nodes}
    for _ in range(iters):
        new = {x: (1.0 - alpha) / n for x in nodes}
        for x in nodes:
            d = len(adj[x])
            if d == 0:
                continue
            for y in adj[x]:
                new[y] += alpha * rank[x] / d
        rank = new
    return rank


QTYPE_REL = {
    "position": {"position"},
    "organ": {"component", "position", "location"},
    "color": {"color", "texture"},
    "size": {"length", "weight"},
    "shape": {"shape"},
    "abnormality": {"definition", "cause", "symptom", "function"},
    "quantity": {"number of heartbeats per year", "length", "weight"},
}


def candidate_features(rec, cand, prior, qtypes):
    nodes, adj, rels, seeds = graph_from_sample(rec)
    rank = ppr(adj, seeds)
    cn = norm(cand)
    matches = [x for x in nodes if x and (x in cn or cn in x)] if cn else []
    pprs = [rank.get(x, 0.0) for x in matches]
    max_ppr = max(pprs) if pprs else 0.0
    sum_ppr = sum(pprs)
    qtype = str(rec.get("question_type", ""))
    relevant = QTYPE_REL.get(qtype.lower(), set())
    rel_match = sum(v for k, v in rels.items() if k in relevant)
    feats = [
        1.0 if kg_nonempty(rec) else 0.0,
        len(rec.get("kg_evidence") or []),
        len(nodes),
        len(seeds),
        len(matches),
        1.0 if (cn and cn in {x for x in nodes}) else 0.0,
        max_ppr,
        sum_ppr,
        max_ppr / (sum_ppr + 1e-9),
        rel_match,
        float(len(cn.split())),
        1.0 if cn in {"yes", "no"} else 0.0,
        1.0 if re.fullmatch(r"\d+(\.\d+)?", cn or "") else 0.0,
        1.0 if cn and cn in norm(rec.get("kg_text", "")) else 0.0,
        prior.get((rec.get("dataset"), rec.get("answer_type"), cn), 0.0),
    ]
    # question type one-hot (fixed vocabulary from training)
    for qt in qtypes:
        feats.append(1.0 if qt == qtype else 0.0)
    return feats


def kg_nonempty(rec):
    return bool((rec.get("kg_text") or "").strip() or (rec.get("kg_evidence") or []))


def eval_vqa_import():
    import eval_vqa
    return eval_vqa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=r"D:\论文\MML2026_V2\notes\verifier_pilot.json")
    ap.add_argument("--neg_per_pos", type=int, default=2)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    random.seed(args.seed); np.random.seed(args.seed)
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline

    # Training data (with retrieved KG); no test rows.
    train = []
    for f in ["slake_en_train_kg.json", "vqarad_train_clean_kg.json"]:
        train.extend(json.load(open(DATA / f, encoding="utf-8")))
    # Test join data for the 100-sample diagnostic.
    test_kg = {}
    for f, ds in [("slake_en_test_kg.json", "slake"), ("vqarad_test_kg.json", "vqa_rad")]:
        for r in json.load(open(DATA / f, encoding="utf-8")):
            test_kg[(ds, str(r["qid"]))] = r

    # Answer prior and type vocab from training only.
    prior = collections.Counter()
    pools = collections.defaultdict(list)
    for r in train:
        a = norm(r["answer"])
        prior[(r.get("dataset"), r.get("answer_type"), a)] += 1
        pools[(r.get("dataset"), r.get("answer_type"))].append(r["answer"])
    qtypes = sorted({str(r.get("question_type", "")) for r in train})
    total = max(1, len(train))
    prior = {k: v / total for k, v in prior.items()}

    X, y = [], []
    for r in train:
        pos = candidate_features(r, r["answer"], prior, qtypes)
        X.append(pos); y.append(1)
        pool = pools[(r.get("dataset"), r.get("answer_type"))]
        for _ in range(args.neg_per_pos):
            for _try in range(10):
                cand = random.choice(pool)
                if norm(cand) != norm(r["answer"]):
                    break
            X.append(candidate_features(r, cand, prior, qtypes)); y.append(0)
    X = np.asarray(X, dtype=float); y = np.asarray(y)
    clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced"))
    clf.fit(X, y)
    print("trained", X.shape, "pos", int(y.sum()), "neg", int((1-y).sum()))

    import eval_vqa
    rows = load_jsonl(EVAL / "medevo_qc" / "medevo_repair.jsonl")
    gt = [{"question_id": r["qid"], "answer": r["gt_answer"], "answer_type": r["answer_type"]} for r in rows]
    choices = []
    changed = 0
    for r in rows:
        rec = test_kg.get((r["dataset"], str(r["qid"])))
        if rec is None:
            choices.append(r["initial_answer"]); continue
        s0 = float(clf.predict_proba([candidate_features(rec, r["initial_answer"], prior, qtypes)])[0, 1])
        s1 = float(clf.predict_proba([candidate_features(rec, r["repaired_answer"], prior, qtypes)])[0, 1])
        if r["answer_type"] == "OPEN" and s1 > s0:
            choices.append(r["repaired_answer"]); changed += 1
        else:
            choices.append(r["initial_answer"])
    out = {"trained": {"n": len(y), "pos": int(y.sum()), "qtypes": len(qtypes)}, "changed": changed}
    for name, key, ans in [("initial", "initial_answer", [r["initial_answer"] for r in rows]),
                            ("repaired", "repaired_answer", [r["repaired_answer"] for r in rows]),
                            ("verifier_gated", "verifier", choices)]:
        pred = [{"question_id": r["qid"], "answer": a} for r, a in zip(rows, ans)]
        d = eval_vqa.evaluate(gt, pred, name)
        out[name] = d
        print(name, "closed", round(d["yes_no_accuracy"], 2),
              "open", round(d["recall"], 2), "f1", round(d["f1_score"], 2))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
