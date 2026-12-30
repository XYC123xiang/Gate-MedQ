# A 线 7B SFT / module results (2026-12-21)

## Baselines

| Model | SLAKE Closed | SLAKE Open | VQA-RAD Closed | VQA-RAD Open |
|---|---:|---:|---:|---:|
| Qwen2.5-VL-3B SFT (old server) | 81.01 | 78.52 | 83.46 | 41.75 |
| Qwen2.5-VL-3B SFT (new server) | 81.73 | 79.28 | 80.88 | 41.98 |
| Qwen2.5-VL-7B SFT | 82.21 | 79.55 | 79.04 | 43.27 |
| Qwen2.5-VL-7B VQA-finetuned adapter | 81.25 | 79.93 | **84.93** | **54.81** |
| Qwen2.5-VL-7B SLAKE-finetuned adapter | 81.97 | 80.20 | 81.62 | 41.99 |

- 7B SFT: 8.34B total, 47.6M trainable (0.57%), 1 epoch, 3,159s (~52.7min).
- 7B improves SLAKE (both) and VQA Open; VQA Closed drops 4.42 points vs old 3B, 1.84 points vs new 3B.
- 3B SFT on the new server: 1 epoch, ~3,400s; 3B/7B differences are not large; 3B VQA Closed still better.
- Hybrid (SLAKE=7B; VQA Closed=3B; VQA Open=7B with KG+open repair): SLAKE 82.21/79.55, VQA 80.88/43.83; average Closed 81.545 / Open 61.69. This is better than both single models on average, but depends on benchmark/answer-type routing and is not yet a single end-to-end model.
- **7B VQA-specific adapter** (continue 7B SFT on VQA-RAD train only, 1 epoch, 3,042 QA): VQA-RAD **84.93 Closed / 54.81 Open** (huge gain over 7B full 79.04/43.27 and 3B 80.88/41.98). SLAKE remains 81.25/79.93 (small closed drop, open +0.38). This is the strongest result so far.
- **7B SLAKE-specific adapter** (continue 7B SFT on SLAKE-EN train only, 1 epoch, 4,919 QA): SLAKE 81.97/80.20; VQA 81.62/41.99. SLAKE closed -0.24 vs full, open +0.65 (both n.s.); VQA worse than VQA expert.
- **Dual-domain experts**: SLAKE expert 81.97/80.20, VQA expert 84.93/54.81; average Closed 83.45 / Open 67.505. A VQA-expert single model gives 81.25/79.93 on SLAKE and 84.93/54.81 on VQA; the performance gain is driven by domain-specific LoRA adaptation, not the tested KG graph/MedEvo modules.
- **Statistics (paired bootstrap, 2,000)**: VQA expert vs 7B full: Closed +5.88 (p=.001), Open +11.54 (p<.001); VQA expert vs 3B: Closed +4.04 (p=.099), Open +12.83 (p<.001); SLAKE expert vs 7B full: Closed -0.24 (p=.927), Open +0.65 (p=.495).

## Module tests on 7B SFT

### Open-gated MedEvo full test
- SLAKE: Closed 82.21 unchanged; Open **79.55 → 71.54** (worse).
- VQA-RAD: Closed 79.04 unchanged; Open **43.27 → 39.97** (worse).
- Conclusion: full MedEvo repair is not useful on 7B; do not use as main.

### KG evidence repair on the 7B VQA expert (new, positive)
- VQA-RAD: initial 84.93/54.81 → KG+open gated **84.93/55.93** (Closed fixed, Open **+1.12**, 49 repairs).
- GATE (question-text domain gate) + KG+open: VQA **84.93/55.74**; SLAKE GATE 81.73/80.46.
- This is the only reproducible KG positive in A; it is small, so the report keeps it as an evidence gate rather than the main contribution.

### KG evidence repair on 7B full
- SLAKE: initial 82.21/79.55 → gated KG+open 82.21/78.48 (Open worse).
- VQA-RAD: initial 79.04/43.27 → gated KG+open 79.04/**43.83** (Open +0.56, Closed unchanged).
- Conclusion: only a small VQA Open gain; not a general main gain.

### Closed-only prompt (VQA-RAD)
- Initial 7B VQA Closed 79.04; prompt "Answer with yes or no." = 79.41 (+0.37).
- Still below 3B 83.46.

## Final A state (A1, 2026-12-21)

- 7B VQA expert is the strongest VQA model: **84.93/55.93** with KG+open evidence gate (84.93/54.81 without).
- 7B SLAKE expert: **81.97/80.20**; 7B full: 82.21/79.55.
- GATE question-text domain gate (97.9% SLAKE / 94.2% VQA routing) + VQA evidence gate: SLAKE **81.73/80.46**, VQA **84.93/55.74**; real-domain upper bound **81.97/80.20** and **84.93/55.93**.
- A's main gain is domain-specific LoRA adaptation; KG+OPEN evidence gate adds +1.12 VQA Open with Closed fixed.
- NODAL-style rule KG graph/PPR and learned constraint verifier did not yield gains on the 100-sample pilot; hard physics constraints are not implemented.
- MMedPO-style DPO, MedEvo, MoMKD memory, quality agent are historical 3B-stage ablations (Appendix D of report), not the A main model.

