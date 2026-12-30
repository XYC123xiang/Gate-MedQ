# -*- coding: utf-8 -*-
"""Collect experiment metrics into one summary JSON for the final report."""
import json
import os
from pathlib import Path

ROOT = Path(r"D:\论文\MML2026_Project")
E = ROOT / "experiments"


def load(rel):
    p = E / rel
    if not p.exists():
        return None
    return json.load(open(p, encoding="utf-8"))


def simple_eval(name, tag):
    return {
        "slake": load(f"eval_{tag}_slake/metrics.json"),
        "vqarad": load(f"eval_{tag}_vqarad/metrics.json"),
    }


out = {}
out["sft"] = simple_eval("sft", "sft")
out["dpo_mmedpo"] = simple_eval("dpo_mmedpo", "dpo_mmedpo")
out["dpo_qc"] = simple_eval("dpo_qc", "dpo_qc")
out["quality_agent"] = load("quality_agent_metrics.json")
for k in ["clean", "gaussian_noise", "gaussian_blur", "occlusion", "low_contrast",
          "missing_image", "mismatch_image"]:
    out[f"quality_diag_{k}"] = load(f"diag_qc_{k}/metrics.json")
out["multiagent_slake"] = load("multiagent_qc_slake/metrics.json")
out["multiagent_vqarad"] = load("multiagent_qc_vqarad/metrics.json")
out["kgconflict_slake"] = load("kgconflict_qc_slake/metrics.json")
out["kgconflict_vqarad"] = load("kgconflict_qc_vqarad/metrics.json")
out["medevo"] = load("medevo_qc/metrics.json")
out["missing_textonly"] = load("missing_qc_textonly_baseline/metrics.json")
out["missing_memory"] = load("missing_qc_memory_textonly/metrics.json")
out["clean_memory"] = load("clean_qc_memory/metrics.json")

out_path = E / "results_summary.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("wrote", out_path)
for k, v in out.items():
    print(k, "OK" if v else "MISSING")
