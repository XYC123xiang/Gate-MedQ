# A 线（MedQGraph / GATE-MedQ）实验矩阵大纲

## 目标定义

同一评测协议下超过：
1. 当前 Qwen2.5-VL-3B SFT（SLAKE 81.01/78.52；VQA-RAD 83.46/41.75，Closed/Open）；
2. 同协议可比 MMedPO/MedEvo/MoMKD 复现结果；
3. 公开 MMedPO 7B 数字（只作外部参考，不作同 backbone 主表）。

不允许用 test 数据构造训练/偏好/阈值；最终报告如未达到绝对 SOTA，必须按结果写“同协议最佳/相对改进”，不能夸大。

## 主要瓶颈（来自 SFT 错误分析）

- Open 题明显弱于 Closed，尤其：
  - SLAKE Abnormality OPEN 0.403、Quantity OPEN 0.673、Position OPEN 0.726、KG OPEN 0.763；
  - VQA-RAD PRES OPEN 0.361、POS OPEN 0.467、ABN OPEN 0.342、OTHER OPEN 0.167；
- KG 覆盖样本反而更难（SLAKE Closed/Open 0.763/0.730 vs 非 KG 0.874/0.808）；
- 因此优先做：强底座 + Open 题门控修复 + KG/约束证据；不要只做质量/缺失模块。

## 候选模块

| 模块 | 作用 | 优先级 | 备注 |
|---|---|---|---|
| Qwen2.5-VL-7B SFT | 强底座；3B→7B | P0 | 需显存/磁盘验证 |
| Gated MedEvo | 只对 OPEN/低置信/质量差/冲突样本一次修复 | P0 | 当前 MedEvo 在 100 样本上 Open +4.4、Closed -4；门控避免 Closed 损失 |
| KG evidence / anatomy constraint reranker | 利用第三模态做答案约束与重排 | P0 | 不用 gold triple；需保持检索口径 |
| Graph evidence / Laplacian prior | NODAL 思路的医学版：question-KG-evidence graph；CLASP/SPAN/TETHER 思想 | P1 | 先做无训练规则/轻量评分，避免大改 VLM |
| Constraint-aware preference | 用约束/质量构造 MMedPO 偏好对 | P1 | 旧官方偏好使 3B Open 下降；先修训练 lr/budget 再引入新偏好 |
| MoMKD memory | 缺图/低质量回退 | P2 | 只在缺失场景启用，不默认干净样本 |
| Parallel evidence bus | 一次 VLM 生成 + 并行 KG/质量/约束 | P1 | 旧多智能体 3 次完整 VLM 太慢；作为效率贡献 |
| Physics/anatomy constraints | 解剖/侧别/器官-KG/影像质量 | P1 | SLAKE 有 masks/KG；VQA-RAD 缺；不能直接套 EEG lead-field |

## 实验顺序

1. 服务器检查；7B 下载；7B SFT；与 3B 同协议比较；
2. 3B/7B 上测试 **gated MedEvo**（仅 OPEN 或低置信度）；target Open 提升、Closed 不降；
3. 构建 KG/anatomy constraint verifier；在 test 上先做离线约束评分/错误分析，再做生成时 rerank；
4. 若能稳定正增益，扩成 MedQGraph：evidence graph/constraint + gated repair；
5. 再尝试 constraint-aware preference/MMedPO；如 DPO 仍伤 Open，只作为消融并如实报告；
6. 质量/冲突/缺失诊断 + 效率；
7. 最终报告。

## 关键控制

- 不加过多模块；最多：底座、KG/约束证据、gated repair、一个记忆/效率模块。
- 不能把 MedQConflict 旧结果直接当 MedQGraph；必须重新跑。
- 不把测试集当验证集；需要验证时用 SLAKE validation / 训练内部分割。
- 没有显著提升就写负结果/诊断定位，不伪造 SOTA。

## 早期 pilot 结论（2026-12-21）

- 在旧 100 样本 MedEvo 输出上，用“仅 OPEN 启用修复”的门控：Closed 88.00 / Open 40.28 → 88.00 / 44.68；这是目前最确定的候选增量。
- 分数据集看：SLAKE Closed/Open 92.00/56.95 → 92.00/62.95；VQA-RAD 84.00/23.60 → 84.00/26.40。两个数据集都是 Open 提升、Closed 不变，支持“仅 OPEN 门控”的策略。
- 尝试了一个纯规则 KG 证据图（实体图 + PPR）来在 initial/repaired 之间选择：0/100 改变答案，没有增益。说明**简单字符串实体图/Laplacian 分数不足以直接 rerank**；图模块需要学习式 verifier 或作为训练信号，不能只靠规则。
- 又训练了一个轻量学习式 KG/约束 verifier（训练 QA 的 gold vs random negative；图/PPR/关系/类型/答案先验等 50 维特征，LogisticRegression）：100 样本上 gated Open 仅 41.28，低于纯 OPEN 门控的 44.68，说明当前特征/负样本设计不足以做候选选择。图/约束模块暂不作为主增益来源，保留为诊断/消融。
- 后续优先顺序调整为：7B SFT → gated MedEvo → KG evidence repair → 学到的约束/图 verifier → constraint-aware preference/记忆。不要在规则图上耗太多时间。
