# GPU server run log (2026-12-16)

## Connection

- AutoDL: `ssh -p 32632 root@connect.westb.seetacloud.com`
- Project: `/root/autodl-tmp/mml2026`
- Model: `/root/autodl-tmp/mml2026/models/Qwen2.5-VL-3B-Instruct` (ModelScope; 3,982,649,232 + 3,526,688,744 bytes)
- GPU: RTX 4090 24GB; disk 34GB free at start.
- Python: `/root/miniconda3/bin/python` (3.12, torch 2.8.0+cu128)
- transformers 4.57.6, peft 0.22.0, bitsandbytes 0.51.0, accelerate 1.16.0.
- Setup issue: transformers 5.27 removed `prepare_model_for_kbit_training`; downgraded to 4.57.6 and imported it from peft.
- Setup issue: processed JSON image paths had Windows backslashes; ran `normalize_paths.py` on server.
- Setup issue: `mm_token_type_ids` from processor dropped in `common.py`.

## Processes

- SFT full: PID 5986; started ~2026-12-16 18:50; log `experiments/sft_full.log`; `run_sft_full.sh`; 7,961 samples, 1 epoch, grad_accum 8, 996 optimizer steps.
- post_sft waiter: PID 7061; after SFT finishes runs SFT eval on SLAKE-EN/VQA-RAD, quality agent retrain, reference log-probs, quality weights; log `experiments/post_sft.log`; ends with `POST_SFT_DONE`.
- post_post_sft waiter: PID 7240; after post_sft runs DPO smoke; log `experiments/post_post_sft.log`.
- DPO chain: `code/run_dpo_after_smoke.sh`; waits for `DPO_SMOKE_DONE`, then runs budgeted MMedPO-style and QC-MMedPO DPO (500 optimizer steps / 2,000 pairs each), evaluates both; logs `experiments/dpo_chain.log`, `dpo_mmedpo.log`, `dpo_qc.log`, `eval_dpo_mmedpo.log`, `eval_dpo_qc.log`.
- Diagnostics chain: `code/run_diag_chain.sh`; waits for `DPO_RUNS_DONE`, then runs quality diagnostics, full multi-agent, KG clean/conflict, MedEvo repair, MoMKD memory on QC-MMedPO; logs `experiments/diag_chain.log` and individual logs.
- quality agent server run completed before SFT; updated 8-feature version will be retrained in post_sft.
- Diagnostics images generated on server; `experiments/make_diag.log`.

## SFT status (last check)

- Step 240/996, loss 0.5103, elapsed 973.6s; GPU ~30-43%, memory 5.68 GB.
- Smoke: 4 steps; loss 1.68 -> 0.228; 37.15M trainable params (0.98%); 4-bit load ~7s; LoRA language params updated.

## Next (planned)

1. Inspect `experiments/sft_full.log` and `sft_full/final`.
2. Inspect `experiments/eval_sft_slake/metrics.json` and `eval_sft_vqarad/metrics.json`.
3. Inspect `experiments/quality_agent_metrics.json`, `ref_logps.log`, `quality_weights.log`.
4. Inspect DPO smoke log `experiments/dpo_smoke.log`.
5. Decide DPO budget (full 6,715 pairs vs fixed 500 optimizer steps / 2,000 pairs); run MMedPO-style and QC-MMedPO.
6. Evaluate DPO; run multiagent, quality diagnostics, KG conflict, MedEvo, MoMKD.
7. Pull results; **after all experiments and downloads, shut down the AutoDL instance** (user requested automatic shutdown when done). Do not shut down before pulling results.

## Shutdown reminder

User explicitly requested: "跑完了自动帮我关服务器." Only shut down after experiments finish and results/logs are downloaded locally. Command likely `sync; shutdown -h now` or AutoDL console. Verify SSH drops after.
