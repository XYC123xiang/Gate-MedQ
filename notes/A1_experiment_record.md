# A1 实验记录版：数据集、模型和结果

> 这个版本是**实验记录版**，不是课程汇报版。它只回答三件事：数据是什么、模型怎么工作、实际跑出了什么。
>
> 日期：2026-12-21 至 2026-12-22  
> 硬件：单张 RTX 4090 24GB  
> 任务：SLAKE-EN / VQA-RAD 医学视觉问答（Med-VQA）  
> 代码与记录：`D:\论文\MML2026_V2`；服务器 `/root/autodl-tmp/mml2026`

---

## 1. 数据集

**打个比方：SLAKE-EN 和 VQA-RAD 像两本风格不同的医学影像习题集。** 两本都是“给一张医学图像、再给一句问题，写一个短答案”，但 SLAKE 更像“CT/MRI 图谱 + 小词典”，VQA-RAD 更像“放射科胸片问答册”。它们都是多模态任务，因为回答时既要“看图”，又要“读题”。

**打个比方：SLAKE 的题像“看着 CT 片子问这是什么检查、肺在不在”。** 真实例子：`What modality is used to take this image? → CT`（OPEN），`Does the picture contain lung? → Yes`（CLOSED）。也就是说，同一个数据集里既有需要短答的知识题，也有只需“是/否”的判断。

**打个比方：VQA-RAD 的题像“看着胸片问有没有主动脉瘤、病人摆位是什么”。** 真实例子：`Is there evidence of an aortic aneurysm? → yes`（CLOSED），`How is the patient oriented? → Posterior-Anterior`（OPEN）。它和 SLAKE 同属 Med-VQA，但图像风格、题型和答案分布都不一样。

**打个比方：SLAKE 那本习题集后面夹了 2,461 张知识卡片。** 这些卡片是英文 KG 三元组（head–relation–tail），比如“某个器官位于某个部位”。SLAKE 的训练集有 4,919 条，验证集 1,053 条，测试集 1,061 条。我们只在需要给 VQA 开放题补证据时检索这些卡片；检索只匹配问题里出现的 head，**不使用 QA 的标准答案三元组**。

**打个比方：VQA-RAD 那本习题集更薄，但题目更偏放射科。** 它原本有 train 3,064 条、test 451 条。我们发现 train 和 test 之间有 22 条图像-问题完全重复的训练行，就把这 22 条删掉，训练集变成 3,042 条。这一步是为了避免模型提前“做过原题”。

**打个比方：把两本习题集倒进同一个书包，就是 7,961 条训练 QA。** 这个书包用来训练共享的 7B SFT 底座；但两本书的比例不平衡：SLAKE 4,919 条，占 61.8%；VQA 3,042 条，占 38.2%。后面 VQA 专门补一个 LoRA，就是在补这个比例差。

| 数据集 | 图像/模态 | 官方划分 | 这个项目里怎么用 |
|---|---|---:|---|
| SLAKE-EN | CT/MRI 医学图像 + 问题 + KG | train 4,919 / val 1,053 / test 1,061 | 合并进 7B SFT；训练 SLAKE LoRA 专家；test 只看结果 |
| VQA-RAD | 放射学图像 + 问题 | 原 train 3,064 / test 451，去重后 train 3,042 | 合并进 7B SFT；训练 VQA LoRA 专家；test 只看结果 |

![数据集示例与用途](../03_方案图_可编辑/dataset_overview.png)

**打个比方：VQA-RAD 的 203 张测试图像，训练集里其实都见过。** 我们进一步把 179 道 OPEN 测试题按“图像与归一化答案组合是否在训练集中出现过”分成两组：出现过的 99 题，7B SFT 与 VQA 专家 Open 为 46.47 对 66.04（+19.56）；未出现过的 80 题，为 39.31 对 40.92（+1.60）。这说明当前提升主要来自已见图像上的同答案类型迁移，图像级泛化证据不足；这是限制，不是模型记住了答案的结论。
**打个比方：考试题就是考试题，不能提前拿来练手。** 官方 test 不参与训练，也不参与阈值或偏好数据选择；实际训练只使用 train。SLAKE 的 val 存在，但 A1 最终没有用它调参，只做了数据体检；这是记录，不是“故意不用”。

**打个比方：Closed 题像判断题，Open 题像填空/简答。** SLAKE 和 VQA-RAD 都有两种题：CLOSED 是“是/否”或短判断，OPEN 是自由短答。我们沿用了 MMedPO 的 `eval_vqa.py` 口径：CLOSED 用 gt-in-pred 的 yes/no accuracy，OPEN 用 token recall。缺图、零提示、额外 KG 的 `kg_text` 都不混入主指标。

**打个比方：KG 像考场上允许翻的词典，但只翻到能对上的词。** VQA-RAD 的 451 条 test 中，有 156 条能检索到 KG 证据；真正是 OPEN 且被 evidence gate 修复的只有 49 条。它在最终结果里只是小加分项，不是模型主体。

**打个比方：数据体检像上考场前检查准考证。** 实际检查结果：SLAKE test 1,061 条、VQA test 451 条，图片缺失均为 0；VQA 22 条训练/测试精确重复已删；测试集不进训练。SLAKE 的 KG 共 2,461 个三元组、407 个 head token keys。

---

## 2. 模型

**打个比方：7B SFT 像先让一个医生上医学院通识课。** 共享底座是 Qwen2.5-VL-7B-Instruct，4-bit NF4 量化，LoRA r=16、alpha=32，作用在语言层 q/k/v/o/gate/up/down。先用 7,961 条 QA 训练 1 epoch，batch=1、grad_accum=8、lr=1e-4、max_pixels=448×448，耗时 **3,159 秒**。总参数 8.34B，可训练参数 47.59M（0.57%）。

**打个比方：LoRA 像在通用医学教材上给不同科室贴小便利贴。** 我们不在整个 7B 上重训，而是在共享底座旁边各贴一张“补丁”：SLAKE LoRA 用 SLAKE 4,919 条继续训练 1 epoch，耗时 **1,861 秒**；VQA LoRA 用 VQA 3,042 条继续训练 1 epoch，耗时 **1,157 秒**。两张补丁各 47.59M，两个一起 95.18M（1.14%）。

**打个比方：域门控像医院分诊台。** 推理时如果不知道这道题来自哪本习题集，就先看问题文本判断：像 SLAKE 还是像 VQA-RAD，然后送到对应 LoRA 专家。这个分诊台是 TF-IDF + LogisticRegression，不是大模型。它在 SLAKE test 上的路由准确率是 1,039/1,061 = 97.9%，VQA 是 425/451 = 94.2%。分诊错误很少，但确实存在；这会让 VQA 的 Open 损失约 0.19。

**打个比方：evidence gate 像医生写完开放题答案后，再翻一次指南核对。** 它只在 **VQA 的 OPEN 题且能检索到 KG 证据** 时工作，让模型看一次检索到的 `kg_text` 后再回答。实际只修复 49 条；Closed 完全不动，VQA Open 从 54.81 提到 55.93。它不是 NODAL 图，也不是物理约束。

**打个比方：最终模型不是“在 MedEvo/MMedPO 里插了一个 NODAL 模块”，而是一个很朴素的领域适配系统。** 最终主模型只有：共享 7B SFT、SLAKE LoRA 专家、VQA LoRA 专家、问题文本域门控、VQA KG+OPEN 证据门控。**没有**把 NODAL 图、硬物理约束、MedEvo、MMedPO、MoMKD memory 作为主路径；它们是负结果或前序 3B 阶段的消融。

![GATE-MedQ 训练与推理流程](../03_方案图_可编辑/方案图主图_GATE_MedQ_pipeline.png)

---

## 3. 为什么 VQA 补丁有用，SLAKE 补丁没用

**打个比方：7B 全量 SFT 像一锅大锅饭，SLAKE 的米放得比 VQA 多。** 4,919 条对 3,042 条，VQA 被压成了 38.2%。7B 全量 SFT 的 SLAKE Closed 是 82.21，但 VQA Closed 只有 79.04；这就像通识课学得不错，放射科小测反而偏弱。

**打个比方：VQA 专用 LoRA 是给放射科单独开的小灶。** 在 VQA 的 3,042 条上继续训练 1 epoch 后，VQA 从 79.04/43.27 变成 **84.93/54.81**；再加 KG evidence gate 是 **84.93/55.93**。这次最大的收益来自“补数据分布”，不是“换更复杂网络”。

**打个比方：SLAKE 专用 LoRA 是在已经背过的书上再抄一遍。** 共享底座已经看过 SLAKE 的 4,919 条；SLAKE 专家只是同一批数据再训练 1 epoch，结果 81.97/80.20，对比 7B 全量的 82.21/79.55，Closed −0.24、Open +0.65，都不显著。不是模块失效，而是“没有新信息”。

**打个比方：7B 全量 SFT 的 VQA Closed 甚至低于新服务器 3B SFT 的 80.88。** 这并不说明“大模型一定更强”；它说明在混合训练里，7B 的偏好被 SLAKE 拉走了，VQA 这个小数据集被牺牲了。VQA 专用 LoRA 把这个缺口补回来。

**打个比方：KG evidence gate 的增益像“考完试再查一次小词典”。** 它只能修 49 条，所以是 +1.12；这不足以解释主提升，但它是真实的、可复现的正向小结果。

---

## 4. 结果

**打个比方：VQA 从 79 分/43 分到 85 分/56 分，是这次成绩单上最明显的一档。** 完整主表如下：

| 方法 | SLAKE Closed/Open | VQA-RAD Closed/Open |
|---|---:|---:|
| 3B SFT | 81.73 / 79.28 | 80.88 / 41.98 |
| 7B SFT | 82.21 / 79.55 | 79.04 / 43.27 |
| 7B SLAKE expert | 81.97 / 80.20 | 81.62 / 41.99 |
| 7B VQA expert | 81.25 / 79.93 | 84.93 / 54.81 |
| GATE + KG evidence gate | 81.73 / 80.46 | 84.93 / 55.74 |
| 真实域上界 + KG | 81.97 / 80.20 | 84.93 / 55.93 |

**打个比方：VQA 的提升像从“勉强及格”到“明显领先”。** 配对 bootstrap（2,000 次）显示：

- VQA 专家相对 7B 全量 SFT：Closed +5.88（p=0.001），Open +11.54（p<0.001）；
- SLAKE 专家相对 7B 全量 SFT：Closed −0.24（p=0.927），Open +0.65（p=0.495），不显著；
- VQA 专家相对 3B SFT：Open +12.83（p<0.001），Closed +4.04（p=0.099）；
- 加上 evidence gate 后：Closed 84.93 不变，Open 从 54.81 到 55.93。

**打个比方：SLAKE 像已经接近上限的科目，再加一小时自习也提不上去。** GATE 相对 7B 全量 SFT 是 Closed −0.48、Open +0.91，不显著；SLAKE 专家相对 7B 全量是 Closed −0.24、Open +0.65，也不显著。所以这个项目不能声称“SLAKE 有提升”。

**打个比方：消融实验像拆开成绩单，看看每一页是谁带来的。** 主要消融：

| 实验 | 结果 | 结论 |
|---|---|---|
| 7B 全量 + MedEvo 修复 | SLAKE Open 79.55→71.54；VQA Open 43.27→39.97 | 7B 上明显变差，不采用 |
| 7B 全量 + KG+OPEN | SLAKE Open 78.48；VQA Open 43.83 | 只有 VQA Open +0.56，不是主增益 |
| 7B VQA expert + KG+OPEN | 84.93/54.81 → 84.93/55.93 | Closed 不变，Open +1.12；保留 |
| closed-only prompt | VQA Closed 79.04→79.41 | +0.37，太小 |
| 规则 KG 图 + PPR | 100 条中 0 条答案改变 | 规则图没起效 |
| 学习式 KG/约束 verifier | Open 41.28 vs 44.68 | 50 维特征不够 |
| 3B MMedPO-style DPO | SLAKE Open 78.52→73.43；VQA Open 41.75→26.00 | 旧阶段 DPO 使 Open 明显变差 |
| 3B QC-MMedPO | SLAKE Open 73.73；VQA Open 28.42 | 比 MMedPO 好一点，但仍不如 SFT |
| MoMKD memory（缺图） | 48/18.78 → 68/29.55 | 只解决缺图，不是主指标 |

**打个比方：诊断表像体检报告，不是成绩单。** 7B VQA 专家在质量、缺失、冲突条件下的结果：

| 条件 | Closed | Open |
|---|---:|---:|
| Clean | 88.00 | 54.16 |
| Gaussian noise | 90.00 | 54.34 |
| Gaussian blur | 84.00 | 55.36 |
| Occlusion | 86.00 | 45.77 |
| Low contrast | 92.00 | 52.58 |
| Missing image | 56.00 | 16.53 |
| Image-question mismatch | 70.00 | 19.30 |
| KG clean（SLAKE/VQA） | 81.36 / 77.46 | 74.39 / 53.94 |
| KG conflict（SLAKE/VQA） | 81.36 / 77.46 | 74.39 / 53.94 |

**打个比方：缺图/错图是这套系统最大的“阿喀琉斯之踵”。** 缺图时 Closed 从 88 掉到 56，Open 从 54.16 掉到 16.53；图文不匹配时 Closed 70、Open 19.30。KG clean 和 conflict 输出相同，因为主模型并没有用 KG 做冲突仲裁；这也说明“KG 冲突协调成为主模块”没有做到。

**打个比方：效率表像看这辆车要多少油、多快能到。** 4 个训练任务合计约 2.7 GPU 小时：3B SFT 59.2 分钟、7B SFT 52.7 分钟、VQA 专家 19.3 分钟、SLAKE 专家 31.0 分钟。7B 测试平均延迟约 0.256 s/题，3B 约 0.27–0.29 s/题。共享底座每题为 249/268 个 prompt tokens。

---

## 5. 和同行 SOTA 的关系

**打个比方：现在的成绩单是“本班第一”，不是“全市第一”。** 我们只对比了本项目的 3B SFT、7B SFT、领域专家和旧 MedQConflict 的 3B MMedPO/QC。**没有**在相同 backbone、相同训练数据和相同评测下复现 MMedPO、MedEvo 或 2026 年最新公开模型。因此目前不能说“超过同行 SOTA”。

**打个比方：数据集相同，不等于考卷和评分标准完全相同。** 我们用的是同一个 SLAKE-EN/VQA-RAD 官方 test 和 MMedPO 的 Closed/Open 指标，但同行论文的 backbone、训练数据和报告方式不同；MMedPO 原始表使用多种 backbone，MedEvo 当前版本主要使用 Qwen3.5 系列并在七个 benchmark 上报告平均准确率。放在同一张表里比较是不严格的。

**打个比方：这个项目更像“找到一个很有效的补课办法”，而不是“造了一台新引擎”。** 真实有效的发现是：VQA 数据在混合 SFT 里被稀释，给 VQA 单独加一个 LoRA 就能显著提高 VQA；KG+OPEN evidence gate 再给一点小增益。NODAL 图先验、硬物理约束、MedEvo、MMedPO 没有成为稳定主增益。

---

## 6. 实验记录的位置

- 7B SFT：`experiments/a_sft_7b`，`a_sft_7b.log`
- VQA 专家：`experiments/a_sft_7b_vqa`，`a_sft_7b_vqa.log`
- SLAKE 专家：`experiments/a_sft_7b_slake`，`a_sft_7b_slake.log`
- 3B SFT：`experiments/a_sft_3b`，`a_sft_3b.log`
- VQA 专家 KG evidence：`experiments/a_kg_vqaex_vqarad`
- 诊断：`experiments/a_diag_*`
- 结果汇总：`notes/results_7b.md`
- 课程版报告：`report/MML2026_A_GATE_MedQ_Report.docx`
- 数据集示例图：`figures/dataset_overview.png`
- 模型流程图：`figures/GATE_MedQ_pipeline.png`
- 主结果图：`figures/results_main.png`
