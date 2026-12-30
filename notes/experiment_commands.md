# Experiment commands (server run)

Server: `/root/autodl-tmp/mml2026`; Python `/root/miniconda3/bin/python`.

## Environment

- transformers 4.57.6, peft 0.22.0, bitsandbytes 0.51.0, accelerate 1.16.0, torch 2.8.0+cu128.
- Model: Qwen2.5-VL-3B-Instruct (ModelScope; 3,982,649,232 + 3,526,688,744 bytes).
- 4-bit NF4 QLoRA, language-layer LoRA r=16 alpha=32; max_pixels=448*448.

## Data

```bash
# server: normalize POSIX image paths in all processed JSON/JSONL
/root/miniconda3/bin/python code/normalize_paths.py
```

## SFT

```bash
# smoke: 32 samples, 4 steps
bash code/run_sft_smoke.sh
# full: 7,961 samples, 1 epoch, grad_accum=8, lr=2e-4; logs experiments/sft_full.log
bash code/run_sft_full.sh
```

## Post-SFT evaluation and DPO inputs

```bash
bash code/eval_adapter.sh experiments/sft_full/final sft
/root/miniconda3/bin/python code/quality_agent.py
/root/miniconda3/bin/python code/compute_ref_logps.py \
  --adapter experiments/sft_full/final \
  --out_path data/processed/dpo_pairs_clean_ref.jsonl
/root/miniconda3/bin/python code/compute_quality.py \
  --in_path data/processed/dpo_pairs_clean_ref.jsonl \
  --out_path data/processed/dpo_pairs_clean_ref_q.jsonl
```

## DPO

Fixed compute budget: 500 optimizer steps, grad_accum=4 (2,000 preference pairs), lr=5e-5.

```bash
bash code/run_dpo_mmedpo.sh   # clinical weights
bash code/run_dpo_qc.sh       # clinical * quality weights
bash code/eval_adapter.sh experiments/dpo_mmedpo/final dpo_mmedpo
bash code/eval_adapter.sh experiments/dpo_qc/final dpo_qc
```

## Inference diagnostics (QC-MMedPO)

```bash
bash code/run_quality_diag.sh experiments/dpo_qc/final qc
bash code/run_multiagent.sh experiments/dpo_qc/final qc
bash code/run_kg_conflict.sh experiments/dpo_qc/final qc
bash code/run_medevo.sh experiments/dpo_qc/final qc
bash code/run_memory.sh experiments/dpo_qc/final qc
```

## Analysis

```bash
/root/miniconda3/bin/python code/aggregate_diagnostics.py --tag qc --out experiments/diagnostics_qc_summary.json
/root/miniconda3/bin/python code/bootstrap_metrics.py \
  --pred "sft=experiments/eval_sft_slake/predictions.jsonl" ... --out experiments/bootstrap.json
/root/miniconda3/bin/python code/token_stats.py --data_path data/processed/slake_en_test.json --out experiments/token_stats_slake.json
```

The actual commands executed are recorded in `experiments/*.log` and `notes/server_run.md`.
