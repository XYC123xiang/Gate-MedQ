<div align="center">

<p><img src="docs/assets/readme-zju.svg" height="38" align="middle" alt="Zhejiang University"> &nbsp;&nbsp; <img src="docs/assets/readme-ant.svg" height="38" align="middle" alt="Ant Group"> &nbsp;&nbsp; <img src="docs/assets/readme-shanghai-ai.svg" height="38" align="middle" alt="Shanghai AI Lab"> &nbsp;&nbsp; <img src="docs/assets/readme-sjtu.svg" height="38" align="middle" alt="SJTU"></p>

<h1><img src="docs/assets/logos/medevo.svg" height="36" align="middle" alt=""> MedEvo: Medical Reasoning Evolution<br>through Knowledge Navigation</h1>

<p>Xiaoliang Wang, Zhuo Chen, Chuanyang Zheng, Quanbin Wang, Jiangwei Lao, Yingao Liu, Jiajia Liu, Jinming Cao, Honglin Lin, Zhihong Lu, Hao Jin, Jian Wang, Jinjie Gu, Lijun Wu</p>

<p><strong>Correspondence:</strong> Lijun Wu · <a href="mailto:wlj554215@antgroup.com">wlj554215@antgroup.com</a></p>

<p><strong>MedEvo repairs failed medical reasoning with answer-free hints and uses held-out feedback to choose what to repair next.</strong></p>

[![Paper](https://img.shields.io/badge/Paper-PDF-b31b1b.svg)](https://arxiv.org/pdf/2610.17690)
[![Website](https://img.shields.io/badge/Website-MedEvo-287DB1.svg)](https://pork-pay.github.io/MedEvo/)
[![GitHub stars](https://img.shields.io/github/stars/pork-pay/MedEvo?style=social)](https://github.com/pork-pay/MedEvo/stargazers)
[![Code status](https://img.shields.io/badge/Code-Being%20prepared-6C757D.svg)](#release-plan)

<p>
  <a href="#method"><img src="docs/assets/icons/building_construction.svg" width="16" height="16" align="middle" alt=""> <b>Method</b></a> &nbsp;·&nbsp;
  <a href="#walkthrough"><img src="docs/assets/icons/film_strip.svg" width="16" height="16" align="middle" alt=""> <b>Walkthrough</b></a> &nbsp;·&nbsp;
  <a href="#results"><img src="docs/assets/icons/bar_chart.svg" width="16" height="16" align="middle" alt=""> <b>Results</b></a> &nbsp;·&nbsp;
  <a href="#release-plan"><img src="docs/assets/icons/open_file_folder.svg" width="16" height="16" align="middle" alt=""> <b>Release plan</b></a>
</p>

</div>

<span id="method"></span>

## <img src="docs/assets/icons/building_construction.svg" width="20" height="20" align="middle" alt=""> How MedEvo works

1. <img src="docs/assets/icons/mag.svg" width="16" height="16" align="middle" alt=""> **Find and repair the error.** Give the student a brief hint that omits the answer. The student keeps the valid reasoning and regenerates the steps after the error.
2. <img src="docs/assets/icons/ballot_box_with_check.svg" width="16" height="16" align="middle" alt=""> **Train on screened repairs.** Accepted repairs update the training targets. Every round fine-tunes the same base model on the full updated dataset.
3. <img src="docs/assets/icons/dart.svg" width="16" height="16" align="middle" alt=""> **Use feedback to guide the next round.** A fixed set of 5,000 questions identifies weaknesses by medical tag and error type. Seven independent benchmarks measure downstream accuracy.

<span id="walkthrough"></span>

## <img src="docs/assets/icons/film_strip.svg" width="20" height="20" align="middle" alt=""> Walkthrough

The schematic follows four examples of reasoning errors through repair and training. [Open the interactive walkthrough →](https://pork-pay.github.io/MedEvo/#walkthrough)

<p align="center">
  <a href="https://pork-pay.github.io/MedEvo/#walkthrough"><img src="docs/assets/knowledge-navigation.gif" width="100%" alt="MedEvo schematic showing four reasoning errors, targeted repair, and feedback for the next round of training."></a>
</p>

<span id="results"></span>

## <img src="docs/assets/icons/bar_chart.svg" width="20" height="20" align="middle" alt=""> Results

**Accuracy (%) on seven medical multimodal benchmarks.**
Each cell shows **Base → MedEvo** after three rounds for 9B, 35B, and Ling, and two rounds for 397B.

| Benchmark | Qwen3.5-9B | Qwen3.5-35B | Qwen3.5-397B | Ling-3.0-flash-VL |
|:--|:--:|:--:|:--:|:--:|
| PMC-VQA | 59.20 → 62.68 | 62.40 → 64.80 | 63.47 → 65.72 | 65.07 → 68.12 |
| VQA-RAD | 68.10 → 70.40 | 70.50 → 76.20 | 74.72 → 77.15 | 78.49 → 80.47 |
| SLAKE | 76.80 → 78.23 | 70.10 → 80.30 | 77.38 → 79.10 | 85.28 → 86.84 |
| PathVQA | 48.80 → 53.34 | 49.15 → 59.80 | 52.49 → 57.90 | 65.13 → 67.89 |
| OmniMedVQA | 82.20 → 85.41 | 83.20 → 84.10 | 85.10 → 85.05 | 89.08 → 90.14 |
| MedXpertQA-MM | 47.40 → 54.50 | 60.00 → 66.75 | 67.65 → 75.00 | 60.09 → 63.58 |
| MMMU-Med | 76.50 → 79.28 | 80.00 → 84.10 | 82.03 → 84.75 | 79.34 → 84.20 |
| **Mean (7 benchmarks)** | **65.57 → 69.12** | **67.91 → 73.72** | **71.83 → 74.95** | **74.64 → 77.32** |

The mean gives each benchmark equal weight. MedXpertQA-MM is the multimodal track of MedXpertQA; MMMU-Med is the medical subset of MMMU.

[Project results and model comparison](https://pork-pay.github.io/MedEvo/#results) · [Paper v3, Tables 3–5](https://arxiv.org/html/2610.17690v3#S4.T3)

<span id="release-plan"></span>

## <img src="docs/assets/icons/open_file_folder.svg" width="20" height="20" align="middle" alt=""> Release plan

| Item | Status |
|:--|:--|
| Paper (PDF) | ✅ [Available](https://arxiv.org/pdf/2610.17690) |
| Project page & interactive demo | ✅ [Available](https://pork-pay.github.io/MedEvo/) |
| arXiv | ✅ [2610.17690](https://arxiv.org/abs/2610.17690) |
| Discovered programs | ⏳ Being prepared |
| Full codebase | ⏳ Being prepared |
| Reproduction scripts | ⏳ Being prepared |

Related project: [ECG-RSI](https://pork-pay.github.io/ECG-RSI/)

[Icon credits](docs/assets/icons/README.md)

<details>
<summary><img src="docs/assets/icons/page_facing_up.svg" width="16" height="16" align="middle" alt=""> Citation</summary>

```bibtex
@misc{wang2026medevo,
  title  = {{MedEvo}: Medical Reasoning Evolution through Knowledge Navigation},
  author = {Wang, Xiaoliang and Chen, Zhuo and Zheng, Chuanyang and
            Wang, Quanbin and Lao, Jiangwei and Liu, Yingao and Liu, Jiajia and
            Cao, Jinming and Lin, Honglin and Lu, Zhihong and Jin, Hao and
            Wang, Jian and Gu, Jinjie and Wu, Lijun},
  year   = {2026},
  eprint = {2610.17690},
  archivePrefix = {arXiv},
  primaryClass = {cs.AI},
  doi = {10.48550/arXiv.2610.17690},
  url = {https://arxiv.org/abs/2610.17690}
}
```

</details>
