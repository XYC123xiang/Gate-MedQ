# GATE-MedQ：门控领域自适应 LoRA 专家的医学视觉问答

[![MML-2026](https://img.shields.io/badge/MML--2026-Course%20Project-blue)](https://github.com/XYC123xiang/Gate-MedQ)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.8.0%2Bcu128-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)

GATE-MedQ 是 MML-2026 多模态学习课程大作业（第 3 组，自选模块 / 开式选题）的
医学视觉问答项目。最终方法由四部分组成：

> **共享 Qwen2.5-VL-7B SFT 底座** + **SLAKE-EN / VQA-RAD 两个领域 LoRA 专家**
> + **问题文本域门控（GATE）** + **VQA KG+OPEN evidence gate**

- 任务：SLAKE-EN / VQA-RAD 医学视觉问答（Closed accuracy / Open recall）
- 评测协议：MMedPO `eval_vqa.py`（CLOSED = gt-in-pred yes/no accuracy，OPEN = token recall）
- 作者：项骐（Xiang Qi），智能科学与技术（2）班，学号 2024337621162
- 报告与图表：见 [`report/`](report/) 与 [`figures/`](figures/)

---

## 1. 主要结果

| 方法 | SLAKE-EN Closed / Open | VQA-RAD Closed / Open |
|---|---:|---:|
| 3B SFT（旧服务器） | 81.01 / 78.52 | 83.46 / 41.75 |
| 3B SFT（新服务器） | 81.73 / 79.28 | 80.88 / 41.98 |
| 7B SFT | 82.21 / 79.55 | 79.04 / 43.27 |
| 7B SLAKE 专家 | 81.97 / 80.20 | 81.62 / 41.99 |
| 7B VQA 专家 | 81.25 / 79.93 | 84.93 / 54.81 |
| **GATE dual（域门控 + evidence gate）** | **81.73 / 80.46** | **84.93 / 55.74** |
| 双专家真实域上界（已知域 + KG） | 81.97 / 80.20 | 84.93 / 55.93 |

关键统计（配对 bootstrap，2,000 次）：

- **VQA 专家 vs 7B SFT**：Closed **+5.88**（p=0.001），Open **+11.54**（p<0.001）
- **VQA 专家 vs 3B SFT（新服务器）**：Closed **+4.04**（p=0.099），Open **+12.83**（p<0.001）
- **SLAKE 专家 vs 7B SFT**：Closed −0.24（p=0.927），Open +0.65（p=0.495），不显著
- **evidence gate**：VQA Open 54.81 → 55.93（**+1.12**，修复 49 条），Closed 不变
- **域门控路由**：SLAKE 1,039/1,061（97.9%），VQA 425/451（94.2%）

> 主要增益来自 VQA 领域 LoRA 适配；SLAKE 与共享底座基本持平；evidence gate 是稳定的
> 小幅正增益。所有对比均为项目内部的同协议对比，未在相同 backbone / 数据 / 评测下
> 复现 MMedPO、MedEvo 或 2026 年外部模型，因此不声称对外绝对 SOTA。

---

## 2. 方法

1. **共享 7B SFT 底座**：Qwen2.5-VL-7B-Instruct，4-bit NF4 量化 + LoRA
   （r=16，alpha=32，语言层 q/k/v/o/gate/up/down）。在 SLAKE-EN 4,919 + VQA-RAD
   3,042 = 7,961 条训练 QA 上训练 1 epoch（batch=1，grad_accum=8，lr=1e-4，
   max_pixels=448×448）。总参数 8.34B，可训练 47.59M（0.57%）。
2. **两个领域 LoRA 专家**：从共享底座继续训练 1 epoch（lr=5e-5）：
   - SLAKE 专家：SLAKE-EN train 4,919 条；
   - VQA 专家：VQA-RAD train 3,042 条（已去除与 test 精确重复的 22 条）。
3. **GATE 域门控**：推理时用问题文本做 TF-IDF + LogisticRegression 二分类，
   判断问题来自 SLAKE 还是 VQA-RAD，并路由到对应专家（不依赖 benchmark 标签）。
4. **VQA KG+OPEN evidence gate**：仅在 VQA、OPEN 且问题能检索到 SLAKE KG 证据时，
   把 `kg_text` 交给模型再答一次；检索只匹配问题中显式出现的 head，不使用 gold triple。
5. **前序阶段（legacy）**：MedQConflict 阶段的 MMedPO-style DPO、QC-MMedPO、
   MedEvo 轻量修复、MoMKD 检索记忆、质量 agent 等保存在
   `experiments/legacy_medqconflict/` 与 `report/legacy_medqconflict/`，作为历史
   消融与复现资料保留，不属于最终主路径。

---

## 3. 仓库结构

```
Gate-MedQ/
├─ README.md                    本文件
├─ requirements.txt             依赖
├─ code/                        训练、评测、图与报告生成脚本（含 third_party/）
│  ├─ train_sft.py / train_dpo.py        QLoRA SFT / DPO 入口
│  ├─ eval_model.py / common.py          评测与公共模型、数据工具
│  ├─ run_sft_7b.sh                      7B 共享底座 SFT
│  ├─ run_sft_7b_slake_cont.sh           SLAKE 专家（从共享底座继续）
│  ├─ run_sft_7b_vqa_cont.sh             VQA 专家（从共享底座继续）
│  ├─ eval_7b.sh                         7B 评测
│  ├─ run_kg_vqaex.sh                    VQA 专家 + KG+OPEN evidence gate
│  ├─ kg_evidence_repair.py              KG 证据修复
│  ├─ eval_gated_medevo.py               MedEvo 门控评测
│  ├─ learned_constraint_verifier.py     学习式 KG/约束 verifier（负结果）
│  ├─ eval_closed_prompt.py              closed prompt 消融
│  ├─ build_A_report.py / build_gate_*.py / make_*_figure.py
│  └─ third_party/{MMedPO,MedEvo,MoMKD}  官方代码（参考 / 二次开发）
├─ data/
│  └─ processed/                清洗后的 train/val/test JSON、KG 版本、DPO 对、诊断 JSON、data_audit.json
├─ experiments/
│  ├─ a1/                       A 线逐题预测 JSONL、metrics、训练/评测日志
│  └─ legacy_medqconflict/      前序 MedQConflict 阶段的 metrics / 日志 / quality agent
├─ notes/                       实验记录与设计笔记（A1_experiment_record.md、results_7b.md、data_audit.md 等）
├─ figures/                     A 线报告图（PNG + 可编辑 PPTX）
└─ report/                      A 线最终报告（8 页 PDF + 可编辑 DOCX）、实验记录、前序 MedQConflict 报告
```

**未包含在本仓库的项**（体积原因，完整包内保留）：

- `data/raw/`：SLAKE / VQA-RAD 原始图像与原始 JSON（约 687 MB）
- `experiments/legacy_server_results/`：前序服务器完整结果归档（约 106 MB）
- `models/qwen25vl_processor/`：processor / tokenizer 快照（约 11 MB）
- `task/`、`proposal/`：课程任务书与早期 proposal
- 模型权重（Qwen2.5-VL-7B/3B）与 7B LoRA adapter 权重

原始数据可从 SLAKE / VQA-RAD 官方渠道下载；`data/processed/` 已包含本实验使用的
清洗后数据与 `data_audit.json`，可直接用于评测复算。

---

## 4. 复现

### 环境

```bash
pip install -r requirements.txt
```

- 单张 RTX 4090 24GB（或同等显存）；4-bit QLoRA
- Python 3.12，torch 2.8.0+cu128，transformers 4.57.6，peft 0.22.0，
  bitsandbytes 0.51.0，accelerate 1.16.0（详见 `requirements.txt`）

### 模型权重

本仓库**不包含** Qwen2.5-VL-7B/3B 权重。请从 HuggingFace / ModelScope 下载到本地
`models/Qwen2.5-VL-7B-Instruct/`，或修改脚本中的 `--model_path`。

### 运行（服务器布局）

`code/run_*.sh`、`code/eval_*.sh` 默认使用原服务器目录 `/root/autodl-tmp/mml2026`。
迁移到其他机器时修改脚本顶部的 `cd` 与 `PY` 路径即可。

```bash
# 1) 7B 共享底座 SFT
bash code/run_sft_7b.sh

# 2) 两个领域专家（从共享底座继续）
bash code/run_sft_7b_slake_cont.sh
bash code/run_sft_7b_vqa_cont.sh

# 3) 评测
bash code/eval_7b.sh experiments/a_sft_7b/final a_sft_7b
bash code/eval_7b.sh experiments/a_sft_7b_vqa/final vqa_expert

# 4) VQA 专家 + KG+OPEN evidence gate
bash code/run_kg_vqaex.sh
```

复算主表：使用 `experiments/a1/` 中的逐题预测 JSONL 与 `code/bootstrap_metrics.py`。

---

## 5. 已知限制

- 模型权重与 7B LoRA adapter 未随仓库发布；需自行下载/重新训练。
- 单训练 seed；统计仅估计测试抽样不确定性，不含训练方差。
- 未做多 seed、SLAKE 中文、PathVQA、UMLS/RadLex、语义掩码、人工评测。
- VQA-RAD 的 203 张测试图像全部在训练集中出现过（图像级重叠）；179 道 OPEN 题中
  99 道的（图像，归一化答案）组合在训练集中出现过，图像级泛化证据不足。
- 报告如实列出负结果：NODAL 图先验、硬物理约束、MedEvo、MMedPO-style DPO、
  MoMKD memory 等未进入最终主路径。

---

## 6. 数据与许可

- SLAKE：Liu et al., MICCAI 2021。
- VQA-RAD：Lau et al., Scientific Data 2018。
- MMedPO：Zhu et al., ICML 2025；MedEvo：Wang et al., 2026；
  MoMKD：Guo et al., CVPR 2026。
- 数据集请遵守各自原始许可与引用要求；`code/third_party/` 保留官方 LICENSE。

## 7. 引用

如果这个项目对你有帮助，欢迎按以下方式引用：

```bibtex
@misc{xiang2026gatemedq,
  title  = {GATE-MedQ: Gated Domain-Adaptive LoRA Experts for Medical Visual Question Answering},
  author = {Xiang, Qi},
  year   = {2026},
  note   = {MML-2026 course project, Group 3}
}
```
