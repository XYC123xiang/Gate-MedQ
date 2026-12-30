# Results so far (final, 2026-12-19)

## SFT baseline (Qwen2.5-VL-3B + QLoRA, 7,961 QA, 1 epoch)

| Dataset | Closed acc | Open recall | Open F1 | Open EM | Eval time |
|---|---:|---:|---:|---:|---:|
| SLAKE-EN test (1,061) | 81.01 | 78.52 | 78.44 | 78.33 | 311.1 s |
| VQA-RAD test (451) | 83.46 | 41.75 | 42.64 | 46.94 | 134.7 s |

Protocol: MMedPO `eval_vqa.py`; CLOSED = gt-in-pred, OPEN = token F1-recall.

## Quality agent (8 features, trained on synthetic corruptions of 200 training images)

- CV AUROC: 0.8011 ± 0.0230.
- Test clean-vs-corrupted AUROC:
  - Gaussian noise: 0.9666
  - Gaussian blur: 0.5991
  - Occlusion: 0.7949
  - Low contrast: 0.9664
- Mean clean p(corrupt) 0.269; corrupted 0.801 / 0.324 / 0.520 / 0.752.

## Run facts

- SFT 4-bit QLoRA: 37,152,768 trainable / 3,791,775,744 total (0.98%).
- Training: 7,961 samples, 1 epoch, grad_accum=8, lr=2e-4; 996 optimizer steps.
- Current stage: all experiments complete; server shut down after results download.
- DPO final (500 steps, 2,000 pairs): MMedPO-style SLAKE 81.25/73.43, VQA-RAD 79.04/26.00; QC-MMedPO SLAKE 81.25/73.73, VQA-RAD 79.41/28.42 (Closed/Open).
- Length-normalized DPO ablation (beta=0.5): MMedPO-style 81.97/66.23 and 78.68/18.99; QC-MMedPO 80.53/67.26 and 75.37/21.04 (SLAKE/VQA, Closed/Open).
- Final report: report/MML2026_Report_MedQConflict.docx and .pdf (8 pages).
