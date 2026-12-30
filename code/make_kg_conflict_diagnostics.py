# -*- coding: utf-8 -*-
"""Create clean-KG and conflicting-KG diagnostic sets for conflict coordination."""
import json
import random
from collections import defaultdict

from common import PROC_DIR
from kg_retrieval import load_kg, build_index, format_evidence

SEED = 2026
rng = random.Random(SEED)


def main():
    kg = load_kg()
    by_rel = defaultdict(list)
    for t in kg:
        by_rel[t["relation"]].append(t)
    selected_counts = {"slake": 100, "vqarad": 100}
    all_counts = {"slake": 0, "vqarad": 0}
    for ds, fname in [("slake", "slake_en_test_kg.json"), ("vqarad", "vqarad_test_kg.json")]:
        rows = json.load(open(PROC_DIR / fname, encoding="utf-8"))
        cand = [x for x in rows if x.get("kg_evidence")]
        rng.shuffle(cand)
        cand = cand[:selected_counts[ds]]
        clean_rows, conflict_rows = [], []
        for x in cand:
            ev = x["kg_evidence"]
            if not ev:
                continue
            t0 = ev[0]
            # choose a contradictory tail with the same relation, different head/tail
            options = [t for t in by_rel[t0["relation"]]
                       if t["head"] != t0["head"] and t["tail"] != t0["tail"]]
            if not options:
                options = [t for t in kg if t["tail"] != t0["tail"]]
            if not options:
                conflict_rows.append(dict(x, kg_text=x.get("kg_text", ""),
                                          conflict=True, conflict_note="no_alt"))
                clean_rows.append(dict(x, conflict=False))
                continue
            alt = rng.choice(options)
            new_triple = {"head": t0["head"], "relation": t0["relation"],
                          "tail": alt["tail"], "source": alt.get("source", "")}
            new_ev = [new_triple] + ev[1:]
            conflict_rows.append(dict(
                x,
                kg_text=format_evidence(new_ev),
                kg_evidence_original=ev,
                kg_text_original=x.get("kg_text", ""),
                conflict=True,
                conflict_note=f"tail replaced by {alt['head']}#{alt['relation']}#{alt['tail']}",
            ))
            clean_rows.append(dict(x, conflict=False))
        with open(PROC_DIR / f"diag_kg_clean_{ds}.json", "w", encoding="utf-8") as f:
            json.dump(clean_rows, f, ensure_ascii=False, indent=1)
        with open(PROC_DIR / f"diag_kg_conflict_{ds}.json", "w", encoding="utf-8") as f:
            json.dump(conflict_rows, f, ensure_ascii=False, indent=1)
        print(ds, "clean", len(clean_rows), "conflict", len(conflict_rows), flush=True)


if __name__ == "__main__":
    main()
