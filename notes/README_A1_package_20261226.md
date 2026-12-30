# MML2026 A1 / GATE-MedQ 完整项目包

打包日期：2026-12-26  
打包内容：A1 方法、实验记录、报告、图表、代码、数据（含原始图像与处理后的 JSON）、旧 MedQConflict 阶段、课程任务书。  
解压后建议放在 `D:\论文\` 下，以保持 A1 代码中使用的相对/绝对数据路径不变。

## 1. 这个包里有什么

| 目录/文件 | 内容 |
|---|---|
| `MML2026_V2/` | A1 / GATE-MedQ：代码、实验记录、报告、图表、分析和结果 |
| `MML2026_Project/` | 前序 MedQConflict 项目与 A1 使用的数据：代码、数据处理、原始图像、旧实验、旧报告、旧服务器结果 |
| `MML2026/` | 早期课程 proposal 与图 |
| `任务书/` | 课程任务书材料 |
| `MML2026-大作业项目要求书.pdf` | 课程项目要求书 |

## 2. 最重要的文件

- 课程版报告（8 页）：
  - `MML2026_V2/report/MML2026_A_GATE_MedQ_Report_final.pdf`
  - `MML2026_V2/report/MML2026_A_GATE_MedQ_Report.docx`
- 实验记录版（6 页，按“数据-模型-结果”展开）：
  - `MML2026_V2/report/A1_experiment_record.pdf`
  - `MML2026_V2/report/A1_experiment_record.docx`
  - Markdown 源稿：`MML2026_V2/notes/A1_experiment_record.md`
- A1 结果与负结果记录：
  - `MML2026_V2/notes/results_7b.md`
- 实验预测、日志、统计：
  - `MML2026_V2/notes/a_sft_7b.log`
  - `MML2026_V2/notes/a_sft_7b_vqa.log`
  - `MML2026_V2/notes/a_sft_7b_slake.log`
  - `MML2026_V2/notes/a_sft_3b.log`
  - `MML2026_V2/notes/a_sft_*_predictions.jsonl`
  - `MML2026_V2/notes/a_kg_*`
  - `MML2026_V2/notes/a_diag_*`
- A1 代码与脚本：
  - `MML2026_V2/code/`
- 图：
  - `MML2026_V2/figures/dataset_overview.png`
  - `MML2026_V2/figures/GATE_MedQ_pipeline.pptx` / `.png`
  - `MML2026_V2/figures/GATE_MedQ_framework.pptx` / `.png`
  - `MML2026_V2/figures/results_main.png`
  - `MML2026_V2/figures/a_efficiency_bubble.png`
- 数据：
  - 处理后的 JSON：`MML2026_Project/data/processed/`
  - 原始图像：`MML2026_Project/data/raw/slake/`、`MML2026_Project/data/raw/vqa_rad/`
  - 质量/缺失/冲突诊断图像：`MML2026_Project/data/raw/*/diag/`
  - 统计/旧结果：`MML2026_Project/server_results/`
- 旧 MedQConflict 报告：
  - `MML2026_Project/report/MML2026_Report_MedQConflict.docx` / `.pdf`

## 3. A1 的核心结果

评测协议：`MMedPO eval_vqa.py`；CLOSED 为 gt-in-pred yes/no accuracy，OPEN 为 token recall。

| 方法 | SLAKE Closed/Open | VQA-RAD Closed/Open |
|---|---:|---:|
| 3B SFT | 81.73 / 79.28 | 80.88 / 41.98 |
| 7B SFT | 82.21 / 79.55 | 79.04 / 43.27 |
| 7B SLAKE expert | 81.97 / 80.20 | 81.62 / 41.99 |
| 7B VQA expert | 81.25 / 79.93 | 84.93 / 54.81 |
| **GATE + KG evidence gate** | **81.73 / 80.46** | **84.93 / 55.74** |
| 真实域上界 + KG | 81.97 / 80.20 | 84.93 / 55.93 |

关键事实：

- 最终主方法：共享 7B SFT + SLAKE LoRA 专家 + VQA LoRA 专家 + 问题文本域门控 + VQA KG+OPEN evidence gate。
- 主要增益来自 VQA 领域 LoRA：VQA 79.04/43.27 → 84.93/54.81；KG evidence gate 再给 Open +1.12（54.81→55.93，Closed 不变）。
- VQA 专家相对 7B SFT：Closed +5.88（p=0.001），Open +11.54（p<0.001）。
- SLAKE 没有显著提升；SLAKE 专家相对 7B SFT：Closed −0.24（p=0.927），Open +0.65（p=0.495）。
- 交付中没有把 NODAL 图/物理约束、MedEvo、MMedPO、MoMKD 作为最终主路径；它们是负结果或前序 3B 消融。
- **没有在相同 backbone/相同训练数据/相同评测下复现 MMedPO、MedEvo 或最新 2026 外部模型**；当前只能声称内部同协议对比，不是对外绝对 SOTA。

## 4. 数据说明

- SLAKE-EN：train 4,919 / val 1,053 / test 1,061；CT/MRI 图像 + 问题 + KG。
- VQA-RAD：原始 train 3,064 / test 451；去除训练/测试精确重复的 22 条训练行后 train 3,042。
- 合并 7B SFT：7,961 QA。
- SLAKE KG：2,461 个英文三元组；检索只匹配问题中显式出现的 head，不使用 QA gold triple。
- 图片缺失检查为 0；数据为公开数据集，请遵守 SLAKE / VQA-RAD 原始许可和引用要求。

## 5. 复现注意

- A1 代码在 `MML2026_V2/code/`；数据路径默认指向 `D:\论文\MML2026_Project\data`。
- 本包不包含 Qwen2.5-VL-7B / 3B 的模型权重，也不包含服务器 `/root/autodl-tmp/mml2026/models` 下的权重。模型需从 ModelScope/HuggingFace 获取。
- 4-bit QLoRA 训练环境：Python 3.12、torch 2.8.0+cu128、transformers 4.57.6、peft 0.22.0、bitsandbytes 0.51.0、accelerate 1.16.0。
- 训练配置与命令可参考 `MML2026_V2/code/` 下的脚本及日志。
- 旧 MedQConflict 阶段代码在 `MML2026_Project/code/`，旧服务器结果在 `MML2026_Project/server_results/`。

## 6. 未包含

- 模型权重（Qwen2.5-VL-7B/3B 等，体积数十 GB）；
- 服务器工作目录 `/root/autodl-tmp/mml2026`（包含模型、数据副本和 adapter）；
- B 线 NODAL V2（ICMR 2027）的独立内容和交接文档；
- 根目录下的重复打包文件（如 `MML2026_Project_upload.tar.gz`、`mml2026_data.tar.gz` 等）。
