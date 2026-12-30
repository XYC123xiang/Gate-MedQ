# MedQConflict: 质量与冲突感知的多智能体医学视觉问答

> 历史工作稿（2026-12-16 的早期版本，含 TBD 规划）。最终报告与真实实验结果请见同目录的 `MML2026_Report_MedQConflict.docx` / `.pdf`。

## 摘要

医学视觉问答（Med-VQA）要求模型同时理解医学影像、临床问题和医学知识。SLAKE 与 VQA-RAD 是常用金标准，但现有模型在数据质量参差、模态冲突和知识缺失时仍不稳定。我们提出 **MedQConflict**：一个共享 Qwen2.5-VL-3B backbone 的质量与冲突感知多智能体 Med-VQA 框架。它包含：（1）由图像统计特征训练的质量 agent，用于估计图像质量与样本可靠度；（2）MMedPO 偏好数据的质量加权 DPO 变体 **QC-MMedPO**；（3）基于 SLAKE KG 证据的图像/KG/文本先验多智能体推理与冲突标记；（4）MedEvo 风格的错误类型诊断（V/R/D/K）和推理时局部修复；（5）MoMKD 风格的检索记忆与答案原型回退，用于缺失图像场景。我们在 SLAKE-EN（train 4,919 / val 1,053 / test 1,061）与 VQA-RAD（train 3,042 / test 451）上实际训练并评估；实验采用单张 RTX 4090 24 GB、4-bit QLoRA，报告真实结果、消融、诊断与效率分析。

## 1 引言

医学 VQA 的容错率低，一个只会“融合”而不会“质证”的模型很难安全使用。本文把系统拆成可审计的证据角色：图像 agent 给出图像证据下的答案，KG agent 使用检索到的医学知识，文本先验 agent 只依据问题给出答案；质量与冲突信号决定是否信任、复核或弃答。与提案相比，受单卡 24 GB 算力约束，主实验 backbone 采用 Qwen2.5-VL-3B-Instruct，MMedPO 的 7B/LLaVA-Med 公开结果只作为外部参考，不作为同 backbone 的主表对照。所有比较均在相同 backbone、相同官方划分、相同提示词与评测脚本下进行。

## 2 相关工作

- **MMedPO**：临床相关性加权的多模态偏好优化，强调幻觉文本与病灶局部噪声偏好对。我们复用其官方偏好数据与 weighted-DPO 目标，并把临床相关性权重扩展为质量权重。
- **MedEvo**：用 V/R/D/K 错误分类、无答案提示和局部轨迹修复进行医学推理演化。我们在推理时实现其错误诊断/自修复的轻量版本，并报告 token/延迟代价。
- **MoMKD**：标签条件动量记忆、跨模态蒸馏与缺失模态适应。我们实现其记忆思想的轻量接口：训练 QA 检索记忆 + EMA 答案原型，用于缺失图像时的回退。
- **SLAKE / VQA-RAD**：SLAKE 有官方 KG、双语与语义标注；VQA-RAD 无原生 KG，使用外部 KG 构造知识缺失/冲突诊断。

## 3 数据与诊断协议

数据审计见 `notes/data_audit.md` 与最终报告附录。要点：

- SLAKE 英文子集：4,919 / 1,053 / 1,061 QA；VQA-RAD：3,064 / 451，去除与测试集精确 (image, question) 重叠的 22 条训练行后 3,042；合并 SFT 7,961。
- MMedPO 偏好对：SLAKE 4,919 + VQA-RAD 1,797 = 6,716，去除 1 条测试泄漏对后 6,715。
- 第三模态：SLAKE 官方英文 KG，去重并去掉 `organ`/`disease` 等占位 head 与 `value`/`not clear` 等占位 tail 后为 2,461 个三元组；检索只使用问题中显式出现的 head，不使用 QA 的 gold `triple`。
- 质量/冲突/缺失诊断：100 条分层测试样本，clean + 4 种图像退化（高斯噪声、高斯模糊、遮挡、低对比度）、缺图、图文不匹配；另外每个数据集构造 100 条 clean KG 与 100 条 conflicting KG（同关系替换尾实体）诊断。

## 4 方法

### 4.1 共享 backbone 与 SFT

主模型为 Qwen2.5-VL-3B-Instruct，4-bit NF4 量化 + LoRA（r=16, alpha=32，dropout=0.05，语言层 q/k/v/o/gate/up/down），以 448×448 最大像素处理图像。SFT 在合并的 7,961 条 QA 上进行 1 epoch，batch=1，梯度累积 8，lr=2e-4，答案部分计算 loss，问题/图像/special tokens 屏蔽。

### 4.2 质量 agent 与 QC-MMedPO

质量 agent 使用 8 维图像特征：Laplacian 锐度、对比度、亮度、分辨率、平坦区噪声估计、中心区域标准差、中心暗像素比例、中心均值；在 200 张训练图像（每数据集 100）生成的 1,000 条 clean/4 种退化样本上训练标准化 + LogisticRegression。质量分数结合图像统计、质量 agent 预测与 SFT 对 chosen answer 的平均 log-prob。

QC-MMedPO 复用 MMedPO 的 chosen/rejected 与 clinical relevance 权重，并使用质量权重：

w_i = norm(S_i * Q_i),

其中 S_i 为 MMedPO 权重，Q_i 由图像质量、质量 agent 可靠度与 SFT 置信度组成。DPO 使用 SFT 模型作为 frozen reference；为避免重复加载 reference 模型，先缓存 6,715 对在 SFT 下的 reference log-prob，再以 LoRA 训练 policy。主对照为 same-backbone MMedPO-style（仅 S_i）。

### 4.3 多智能体推理与 KG 冲突

- **Image agent**：图像 + 问题，输出短答案。
- **KG agent**：图像 + 问题 + 检索到的 KG 证据，提示在冲突时以图像为准；输出答案。
- **Text-prior agent**：仅问题、不输入图像，用于暴露文本先验。
- **冲突标记**：KG agent 与 image agent 答案不一致记 `kg_conflict`；text-prior 与 image 不一致记 `text_conflict`。对 KG 型问题，协调器默认使用 KG agent；冲突下使用 image 答案或弃答的变体在诊断中报告。质量 agent 的分数也作为弃答信号。
- 没有使用独立的 MedKLIP/视觉证据图；所有 agent 共享同一 VLM，用 role prompt 区分。

### 4.4 MedEvo 轻量修复

给定 image agent 初始答案，先让模型在 V/R/D/K 四类中给出最可能的错误类型，再以该错误类型作为提示重新观察图像并回答；不向模型提供 gold answer。记录初始/修复答案、错误类型、token 与延迟。

### 4.5 MoMKD 轻量记忆

在训练 QA 上建立 TF-IDF 检索记忆，并在同一空间维护按规范化答案的 EMA 向量原型；推理时检索 top-3 相似训练问题/答案，缺失图像时使用 text-only prompt + 记忆回退。该方法只做推理时记忆，不训练完整的跨模态记忆蒸馏损失。

## 5 实验设置

- **主指标**：沿用 MMedPO `eval_vqa.py` 协议，CLOSED 为 gt-in-pred 的 yes/no accuracy，OPEN 为 recall（同时报告 F1/EM/BLEU）。
- **测试集**：SLAKE-EN test 1,061；VQA-RAD test 451。
- **主模型**：零样本/ SFT / MMedPO-style DPO / QC-MMedPO；DPO 对照保持相同 preference 数据与训练预算。
- **诊断**：图像质量退化、缺图、图文不匹配、KG clean/conflict、MedEvo 修复、MoMKD 记忆、多智能体冲突/弃答。
- **统计**：测试集 bootstrap 95% CI；配对比较计划用配对 bootstrap；若仅一个训练 seed，在限制中明确说明。
- **效率**：参数量、可训练参数量、训练/推理 GPU 小时、tokens/query、延迟、显存；最终报告用 bubble chart。

## 6 结果（待实验完成后填入）

### 6.1 主结果

TBD

### 6.2 消融

TBD

### 6.3 质量/冲突/缺失诊断

TBD

### 6.4 效率

TBD

## 7 讨论与限制

- 受单卡 4090 约束，主实验为一个训练 seed、3B backbone；未复现 LLaVA-Med 7B 与多 seed 结果。外部 7B 数字只作参考。
- 受算力限制，MedEvo 与 MoMKD 采用推理时轻量实现，不是完整训练闭环；报告将明确边界。
- 质量 agent 基于合成退化训练，真实临床退化分布仍需外部验证。
- KG 覆盖只有 SLAKE-EN 40.7% / VQA-RAD 34.6%；缺失 KG 场景本身是评测的一部分。

## 8 结论

TBD
