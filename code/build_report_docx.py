# -*- coding: utf-8 -*-
"""Build a Chinese technical report draft for MML-2026 (results filled later)."""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

ROOT = r"D:\论文\MML2026_Project"
OUT = os.path.join(ROOT, "report", "MML2026_Report_MedQConflict.docx")

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
sec.top_margin = Inches(0.75)
sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.8)
sec.right_margin = Inches(0.8)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")


def para(text, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=4, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    if color:
        r.font.color.rgb = color
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    return p


def heading(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimHei")
    return p


def bullet(text):
    p = doc.add_paragraph(text, style="List Bullet")
    for r in p.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
        r.font.size = Pt(10.5)
    return p


def figure(path, caption, width=6.6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    c = doc.add_paragraph(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in c.runs:
        r.font.size = Pt(9)
        r.font.italic = True
        r.font.color.rgb = RGBColor(80, 80, 80)


def add_table(headers, rows, caption=None, font_size=8.5):
    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cp.add_run(caption)
        r.font.size = Pt(9)
        r.font.italic = True
        r.font.color.rgb = RGBColor(80, 80, 80)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        r = p.add_run(str(h))
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            p = cells[j].paragraphs[0]
            r = p.add_run(str(v))
            r.font.size = Pt(font_size)
            r.font.name = "Times New Roman"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# Title block
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("MedQConflict：质量与冲突感知的多智能体医学视觉问答")
r.font.size = Pt(20); r.font.bold = True
r.font.name = "Times New Roman"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimHei")
st = doc.add_paragraph()
st.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = st.add_run("——基于 MMedPO、MedEvo 与 MoMKD 的二次开发与升级")
r.font.size = Pt(12); r.font.color.rgb = RGBColor(70, 70, 70)
r.font.name = "Times New Roman"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = meta.add_run("MML-2026 多模态学习课程大作业 · 第 3 组（自选模块）\n"
                 "姓名：__________    学号：__________    邮箱：__________")
r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(90, 90, 90)

heading("摘要", 1)
para("医学视觉问答要求模型同时理解医学影像、临床问题与结构化医学知识。针对数据质量参差、模态冲突和知识/图像缺失等共性问题，我们提出 MedQConflict：在共享 Qwen2.5-VL-3B-Instruct backbone 上构建质量与冲突感知的多智能体医学 VQA 框架。方法包括：（1）8 维图像特征训练的轻量质量 agent；（2）复用 MMedPO 官方偏好数据的质量加权 DPO 变体 QC-MMedPO；（3）基于 SLAKE KG 检索的图像/KG/文本先验多智能体推理与冲突标记；（4）MedEvo 风格的 V/R/D/K 错误诊断与推理时局部修复；（5）MoMKD 风格的检索记忆与答案原型回退。实际实验中，SFT baseline 在 SLAKE-EN / VQA-RAD 的 Open recall 为 78.52 / 41.75，Closed accuracy 为 81.01 / 83.46；MMedPO-style DPO 的 Open recall 降至 73.43 / 26.00，QC-MMedPO 为 73.73 / 28.42，即质量加权在 VQA-RAD Open recall 上显著优于 MMedPO-style（+2.42，p=0.004），但仍未超过 SFT。质量 agent 的合成退化交叉验证 AUROC 为 0.801；缺图时 MoMKD 记忆把 text-only 的 Closed/Open 从 48.00/18.78 提升到 68.00/29.55；MedEvo 修复把 Open recall 从 40.28 提升到 44.68（Closed 从 88.00 降至 84.00）。KG 冲突检测 AUROC 仅约 0.5，提示了当前证据协调的明显局限。")

heading("1 引言", 1)
para("医学 VQA 的容错率低，一个只会“融合”而不会“质证”的模型很难安全使用。本文把系统拆成可审计的证据角色：图像 agent 给出图像证据下的答案，KG agent 使用检索到的医学知识，文本先验 agent 只依据问题给出答案；质量与冲突信号决定是否信任、复核或弃答。受单卡 RTX 4090 24 GB 算力约束，主实验 backbone 采用 Qwen2.5-VL-3B-Instruct；MMedPO 论文的 LLaVA-Med 7B 数字只作为外部参考，不作为同 backbone 主表对照。所有比较使用相同 backbone、官方划分、提示词与评测脚本。")

heading("2 数据与诊断协议", 1)
para("数据审计详见附录 A。SLAKE 英文子集训练/验证/测试为 4,919/1,053/1,061 QA；VQA-RAD 使用 3,064/451 官方划分，去除与测试集精确 (image, question) 重叠的 22 条训练行后为 3,042；合并 SFT 为 7,961 条。MMedPO 偏好数据为 SLAKE 4,919 + VQA-RAD 1,797 = 6,716 对，去除 1 条测试泄漏对后为 6,715 对。第三模态为 SLAKE 官方英文 KG：去掉占位 head/tail 后 2,461 个三元组；检索只匹配问题中显式出现的 head，不使用 QA 的 gold triple。")
para("质量/冲突/缺失诊断集由 100 条分层测试样本构成：clean、4 种图像退化（高斯噪声/高斯模糊/遮挡/低对比度）、缺图、图文不匹配；另为每个数据集构造 100 条 clean KG 与 100 条 conflicting KG（同关系替换尾实体）。")

heading("3 方法", 1)
figure(os.path.join(ROOT, "figures", "MedQConflict_actual_framework.png"),
       "图 1  MedQConflict 总体框架（可编辑原生形状版本见 figures/MedQConflict_actual_framework.pptx）。")
para("共享 backbone 与 SFT：主模型为 Qwen2.5-VL-3B-Instruct，4-bit NF4 量化 + LoRA（r=16, alpha=32，语言层 q/k/v/o/gate/up/down），图像最大像素 448×448；在合并 7,961 条 QA 上训练 1 epoch，batch=1、梯度累积 8、lr=2e-4，仅在答案 token 上计算 loss。")
para("质量 agent 与 QC-MMedPO：质量 agent 使用 8 维图像特征（Laplacian 锐度、对比度、亮度、分辨率、平坦区噪声、中心区域标准差、中心暗像素比例、中心均值），在 200 张训练图像生成的 1,000 条 clean/退化样本上训练标准化 + LogisticRegression。质量分数 Q 结合图像统计、质量 agent 预测和 SFT 对 chosen answer 的平均 log-prob。QC-MMedPO 复用 MMedPO 的 chosen/rejected 与 clinical relevance 权重，并使用 w_i = Norm(S_i * Q_i)；DPO 以 SFT 为 frozen reference，先缓存 6,715 对的 reference log-prob，再训练 LoRA policy。主对照为同 backbone 的 MMedPO-style（仅 S_i）。")
para("多智能体推理与 KG 冲突：image agent、KG agent、text-prior agent 共享同一个 VLM，以 role prompt 区分；KG agent 的 prompt 包含检索到的 KG 证据，明确冲突时以图像为准。kg_conflict 标记 KG agent 与 image agent 答案不一致，text_conflict 标记 text-prior 与 image 不一致；对 KG 型问题默认使用 KG agent，冲突时使用 image 答案或弃答的变体在诊断中报告。")
para("MedEvo 与 MoMKD 轻量模块：MedEvo 风格模块先让模型在 V/R/D/K 中选择最可能错误类型，再以该类型提示重新观察图像并回答，不提供 gold answer；MoMKD 风格记忆在训练 QA 上建立 TF-IDF 检索记忆（代码中也实现了按规范化答案的 EMA 原型选项；主实验使用检索记忆），缺失图像时使用 text-only prompt + 记忆回退。两者均为推理时轻量实现，不训练完整闭环。")

heading("4 实验设置", 1)
para("主指标沿用 MMedPO 的 eval_vqa.py 协议：CLOSED 为 gt-in-pred 的 yes/no accuracy，OPEN 为 recall，同时报告 F1/EM/BLEU。测试集为 SLAKE-EN 1,061 与 VQA-RAD 451。主要比较为 SFT、MMedPO-style DPO、QC-MMedPO；DPO 预算固定为 500 个 optimizer step（grad_accum=4，即 2,000 个 preference pair）。诊断包括质量退化、缺图、图文不匹配、KG clean/conflict、MedEvo 修复、MoMKD 记忆与多智能体冲突/弃答。统计使用测试集 bootstrap（2,000 次）95% CI 与配对 bootstrap；由于算力限制，主实验为单个训练 seed。效率记录参数、GPU 小时、tokens/query、延迟与显存。")
para("实现环境：单张 RTX 4090 24GB；torch 2.8.0+cu128；transformers 4.57.6；peft 0.22.0；bitsandbytes 0.51.0。代码与运行记录见项目文件夹与附录 C。")

heading("5 结果与讨论", 1)
heading("5.1 主结果", 2)
para("表 1 与图 2 给出 SLAKE-EN/VQA-RAD 官方测试集的真实结果。SFT baseline 明显强于两个 DPO 模型；MMedPO-style DPO 在 Open recall 上损失较大（SLAKE -5.08、VQA-RAD -15.75），Closed accuracy 仅在 SLAKE 略升 0.24，在 VQA-RAD 下降 4.42。QC-MMedPO 相对 MMedPO-style 改善了 Open recall（SLAKE +0.30、VQA-RAD +2.42），但未超过 SFT baseline。")
add_table(
    ["Method", "SLAKE Open", "SLAKE Closed", "VQA-RAD Open", "VQA-RAD Closed"],
    [
        ["SFT baseline", "78.52", "81.01", "41.75", "83.46"],
        ["MMedPO-style DPO", "73.43", "81.25", "26.00", "79.04"],
        ["QC-MMedPO (ours)", "73.73", "81.25", "28.42", "79.41"],
        ["QC-MMedPO+MA", "74.13", "81.25", "28.42", "79.41"],
    ],
    caption="表 1  官方测试集主结果（Open = recall；Closed = yes/no accuracy；单位 %）",
)
figure(os.path.join(ROOT, "figures", "main_results.png"),
       "图 2  SFT、MMedPO-style 与 QC-MMedPO 的主结果；误差棒为测试集 bootstrap 95% CI。")
para("配对 bootstrap（2,000 次重采样；这里的 p 值只反映测试集抽样不确定性，不包含训练 seed 方差）显示：QC-MMedPO 对 MMedPO-style 的 VQA-RAD Open recall 提升 +2.42（95% CI +0.61~+4.84，p=0.004），SLAKE Open +0.30（p=0.582），两侧 Closed 差异均不显著（p=1.000/0.752）。SFT 对 QC-MMedPO 的 Open recall 优势为 SLAKE +4.78、VQA-RAD +13.33（p<0.001）；VQA-RAD Closed +4.04（p=0.057），SLAKE Closed -0.24（p=0.926）。因此，不能宣称 QC-MMedPO 超过了 SFT；它只在同源 MMedPO 对照上表现出质量加权的相对收益。")
para("补充消融：为检验 Open recall 下降是否主要来自“短 chosen / 长 rejected”的长度偏置，我们额外训练了按答案 token 数归一化 log-prob 的 DPO（beta=0.5，同样 500 步、2,000 对，输出见 dpo_*_len）。长度归一化没有恢复 Open recall：MMedPO-style 的 SLAKE/VQA Open 为 66.23/18.99，QC-MMedPO 为 67.26/21.04；Closed 为 81.97/78.68（MMedPO-style）与 80.53/75.37（QC-MMedPO）。因此，3B 上偏好数据/优化目标的不匹配不是单一长度归一化能解决的；本文主表仍使用标准 sum log-prob DPO（与 MMedPO 更一致）。")

heading("5.2 质量 agent 与质量加权", 2)
para("质量 agent 在 200 张训练图像的 1,000 条 clean/退化样本上训练，交叉验证 AUROC 为 0.801±0.023；测试时 clean-vs-corrupt AUROC 为噪声 0.967、低对比度 0.966、遮挡 0.795、模糊 0.599。模糊检测较弱，说明 8 维统计特征尚不能完全刻画空间模糊；这与图像退化后模型 Closed 仍有 86.00 的现象一致。质量加权只改变 DPO 权重，并不改变 Qwen2.5-VL 的输入，因此它的收益是“偏好样本选择”层面的，而不是直接的图像修复。")

heading("5.3 质量/冲突/缺失诊断", 2)
para("表 2 给出 100 条分层诊断样本（50 SLAKE + 50 VQA-RAD）在 QC-MMedPO 上的结果。缺图和图文不匹配造成最大的 Closed 下降（88.00→64.00），Open recall 降至 13.54/16.93；合成噪声/模糊/遮挡/低对比度的影响较小，且小样本下波动明显。")
add_table(
    ["Condition", "Closed accuracy", "Open recall"],
    [
        ["Clean", "88.00", "40.28"],
        ["Gaussian noise", "88.00", "44.61"],
        ["Gaussian blur", "86.00", "42.28"],
        ["Occlusion", "84.00", "38.28"],
        ["Low contrast", "90.00", "40.98"],
        ["Missing image", "64.00", "13.54"],
        ["Image-question mismatch", "64.00", "16.93"],
    ],
    caption="表 2  质量/缺失/图文冲突诊断（100 条样本；Closed/Open 单位 %）",
)
para("模块诊断见表 3。MedEvo 风格修复使 Open recall 从 40.28 提升到 44.68，但 Closed 从 88.00 降到 84.00；说明错误类型驱动的重答改善了开放题的部分召回，同时带来封闭题过度修正。MoMKD 记忆在没有图像时把 text-only 的 Closed/Open 从 48.00/18.78 提升到 68.00/29.55；有图像时记忆结果（80.00/53.51，100 条 clean 样本）相对 QC-MMedPO 原始 clean（88.00/40.28）呈现 Closed 下降、Open 上升的权衡。")
add_table(
    ["Module / condition", "Closed accuracy", "Open recall"],
    [
        ["MedEvo initial", "88.00", "40.28"],
        ["MedEvo repaired", "84.00", "44.68"],
        ["Text-only missing baseline", "48.00", "18.78"],
        ["Text-only + MoMKD memory", "68.00", "29.55"],
        ["KG clean final (SLAKE)", "77.97", "74.43"],
        ["KG conflicting final (SLAKE)", "77.97", "71.99"],
        ["KG conflict safe fallback (SLAKE)", "77.97", "74.24"],
    ],
    caption="表 3  模块与冲突诊断（MedEvo、缺失图像记忆、KG clean/conflict；各 100 条）",
)
para("KG 冲突诊断中，将检索三元组的尾实体替换为同关系另一尾实体后，SLAKE 的 final Open recall 从 74.43 降到 71.99；优先使用 image agent 的安全回退可恢复到 74.24。KG 冲突标记的 AUROC 仅 0.525（SLAKE）/0.495（VQA-RAD），说明“答案是否改变”不是可靠的冲突检测器，当前 KG 证据协调仍然薄弱。多智能体方面，SLAKE 的 final Open recall 从 single 的 73.73 升到 74.13，KG 子集从 70.02 升到 71.37，Closed 不变；VQA-RAD 无变化。整体 conflict rate 为 0.619/0.596（主要由 text-prior agent 引起，kg_conflict rate 仅 0.074/0.109）；selective no-conflict 的 coverage 为 0.381/0.404，接受样本的 Open recall 为 78.48/33.33，但 Closed 为 76.77/76.73。多智能体更适合作为冲突审计/弃答接口，而非当前配置下的精度提升器。")

heading("5.4 效率", 2)
para("表 4 与图 3 汇总效率。SFT 训练 59.3 min（996 个 optimizer step、7,961 QA），DPO 每个模型训练约 31.1–31.6 min（500 步、2,000 个 preference pair），均为 4-bit QLoRA，显存约 6.4 GB；DPO 的累计训练成本约为 SFT 的 1.5 倍。单 agent 推理延迟约 0.27–0.30 s/query，多智能体为 0.65–0.70 s/query（约 2.3–2.5 倍）；标准/ KG / text-only 的提示 token 均值分别为 249–268 / 346–355 / 28–29，多智能体平均约 419（按 KG 覆盖率加权；不含生成 token）。质量 agent 为 8 维特征 + 逻辑回归，CPU 推理，未增加 GPU 参数。")
add_table(
    ["Method", "Params", "Trainable", "Cumulative GPU h", "Latency (s/q)", "Prompt tokens/q"],
    [
        ["SFT", "3.79B", "37.15M", "0.99", "0.296", "259"],
        ["MMedPO-style", "3.79B", "37.15M", "1.52", "0.284", "259"],
        ["QC-MMedPO", "3.79B", "37.15M", "1.51", "0.270", "259"],
        ["QC-MMedPO+MA", "3.79B", "37.15M", "1.51", "0.676", "~419"],
    ],
    caption="表 4  训练/推理效率（累计 GPU 小时含 SFT；latency 为两测试集平均）",
)
figure(os.path.join(ROOT, "figures", "efficiency_bubble.png"),
       "图 3  效率气泡图；气泡大小为 prompt tokens/query，纵轴为两数据集平均 Open recall。")

heading("6 讨论与限制", 1)
para("主结果给出一个对 3B 医学 VLM 很重要的负结果：MMedPO 的偏好数据并不是“越训越好”。官方偏好数据用短 gold answer 作为 chosen、长幻觉文本作为 rejected；在较小 3B backbone 和 500 步预算下，DPO 会把输出分布推向更短答案，Closed accuracy 基本稳定，但 Open recall 明显下降（VQA-RAD -15.75）。QC-MMedPO 通过质量权重改善了同条件 MMedPO-style（VQA-RAD Open +2.42，p=0.004），但不足以逆转 SFT baseline 的优势。一个更稳妥的部署方式是：以 SFT 作为默认答案模型，把质量 agent、多智能体、MedEvo 与 MoMKD 当作“审计/修复/缺失模态回退”模块，而不是默认替代 SFT。")
para("冲突协调的不足也很明确：KG clean/conflict 的答案差异会降低 Open recall（74.43→71.99），但仅用“KG 与 image 答案不同”作为冲突标记的 AUROC 约 0.5；text-prior agent 的 conflict rate 很高，导致 selective 预测的覆盖率和 Closed 精度之间出现权衡。这说明冲突判定需要显式的语义/证据一致性模型，而不能只依赖两个生成答案是否相同。")
para("限制包括：（1）单训练 seed，主表只有测试集 bootstrap，不能估计训练方差；未复现 LLaVA-Med 7B 和多 seed 结果；（2）DPO 预算只有 500 个 optimizer step/2,000 对偏好，MMedPO 原设定更长且 7B；（3）MedEvo 与 MoMKD 是推理时轻量实现，未完成端到端训练闭环；MoMKD 的 EMA 原型仅作为代码选项，主实验使用检索记忆；（4）质量 agent 基于合成退化训练，模糊检测 AUROC 只有 0.599，且没有人工审查/κ；（5）只评估 SLAKE 英文子集，未使用官方语义掩码、病灶工具或 UMLS/RadLex 扩展；（6）KG 检索覆盖有限（SLAKE-EN 40.7%、VQA-RAD 34.6%）；（7）未引入物理/解剖一致性约束：质量 agent 使用的是图像统计特征而非成像物理模型，KG/文本冲突只基于答案字符串一致性，因此本文不能声称在物理约束或多模态物理一致性方面有创新。")
para("没有观察到相对 SFT 的整体显著提升；按课程要求，项目保留完整代码、配置、日志和结果压缩包，尚未发布公开 GitHub/HuggingFace 仓库。")

heading("7 结论", 1)
para("MedQConflict 在 SLAKE-EN/VQA-RAD 上完成了真实训练、评测和诊断，得到以下可复现结论：（1）Qwen2.5-VL-3B + QLoRA 的 SFT baseline 很强，是当前最佳默认答案模型；（2）MMedPO 官方偏好数据在 3B/500 步设定下会降低 Open recall，质量加权 QC-MMedPO 能显著改善同源 MMedPO-style 的 VQA-RAD Open recall，但不足以超过 SFT；（3）质量 agent 能识别噪声/低对比度/遮挡，MoMKD 记忆在缺图时带来明显收益，MedEvo 风格修复改善开放题 recall 但有 Closed 权衡；（4）KG 冲突检测和基于答案差异的冲突协调仍然较弱。后续应使用更长/更匹配 3B 的偏好数据、语义级冲突判定、端到端 MedEvo/MoMKD 训练，以及多 seed 复现。")

heading("参考文献", 1)
for ref in [
    "[1] Liu et al. SLAKE: A Semantically-Labeled Knowledge-Enhanced Dataset for Medical Visual Question Answering. MICCAI 2021.",
    "[2] Lau et al. A dataset of clinically generated visual questions and answers about radiology images. Scientific Data, 2018.",
    "[3] Zhu et al. MMedPO: Aligning Medical Vision-Language Models with Clinical-Aware Multimodal Preference Optimization. ICML 2025.",
    "[4] Wang et al. MedEvo: Medical Reasoning Evolution through Knowledge Navigation. arXiv:2610.17690, 2026.",
    "[5] Guo et al. Momentum Memory for Knowledge Distillation in Computational Pathology. CVPR 2026.",
    "[6] Li et al. LLaVA-Med: Training a Large Language-and-Vision Assistant for Biomedicine in One Day. NeurIPS 2023.",
    "[7] Rafailov et al. Direct Preference Optimization: Your Language Model is Secretly a Reward Model. NeurIPS 2023.",
]:
    para(ref, size=9.2, space_after=2)

heading("附录 A 数据审计", 1)
for txt in [
    "SLAKE 英文子集：4,919 / 1,053 / 1,061 QA；VQA-RAD：3,064 / 451，去重后 train 3,042；合并 SFT 7,961。",
    "VQA-RAD 官方 train/test 中存在 22 条精确 (image, question) 重叠训练行（14 个唯一 pair），已在训练/偏好数据中剔除。",
    "MMedPO 偏好对：6,716 对，剔除 1 条测试泄漏对后 6,715 对。",
    "KG：2,461 个英文三元组，407 个 head token keys；SLAKE-EN test KG 覆盖 432/1,061，VQA-RAD test 156/451。",
]:
    bullet(txt)

heading("附录 B 质量扰动示例", 1)
figure(os.path.join(ROOT, "figures", "MedQConflict_quality_examples.png"),
       "图 B1  SLAKE 测试图像质量扰动（真实图像，可编辑原生形状版本见 figures/MedQConflict_quality_examples.pptx）。",
       width=6.8)

heading("附录 C 复现与运行说明", 1)
para("代码在 code/ 下；数据、处理后 JSON、DPO 对、诊断 manifest 在 data/ 下；训练/评测日志、预测文件与指标在 experiments/ 下。实际运行使用的服务器目录为 /root/autodl-tmp/mml2026；主要命令见 notes/experiment_commands.md，原始日志与结果压缩包见 server_results_small.tar.gz，长度归一化消融的 metrics 见 server_results/experiments/dpo_*_len_*_metrics.json。最终提交前请填入姓名、学号、邮箱；报告中的主结果和诊断数字均来自该目录下实际产生的 metrics.json 与 predictions.jsonl。")
para("复现要点：数据准备见 code/prepare_data.py 与 code/normalize_paths.py；SFT 见 code/train_sft.py；DPO 见 code/train_dpo.py（主实验固定 500 optimizer step）；评测见 code/eval_model.py；诊断见 code/multiagent_eval.py、medevo_repair.py、memory_eval.py；统计见 code/bootstrap_metrics.py。所有原先的占位已在最终版本中替换为真实结果。")

heading("附录 D 统计细节", 1)
para("配对 bootstrap 使用 2,000 次重采样；表中的 Δ 为后者减前者的百分点差，区间为 95% CI。p 值只反映测试集抽样不确定性，没有训练 seed 方差（主实验为 1 个训练 seed）。")
add_table(
    ["Comparison", "Dataset", "Metric", "Δ (pp)", "95% CI", "p"],
    [
        ["QC vs MMedPO", "SLAKE", "Open", "+0.30", "-0.71, +1.31", "0.582"],
        ["QC vs MMedPO", "SLAKE", "Closed", "0.00", "-1.20, +1.20", "1.000"],
        ["QC vs MMedPO", "VQA-RAD", "Open", "+2.42", "+0.61, +4.84", "0.004"],
        ["QC vs MMedPO", "VQA-RAD", "Closed", "+0.37", "-0.74, +1.47", "0.752"],
        ["SFT vs QC", "SLAKE", "Open", "+4.78", "+2.13, +7.32", "<0.001"],
        ["SFT vs QC", "SLAKE", "Closed", "-0.24", "-3.37, +2.88", "0.926"],
        ["SFT vs QC", "VQA-RAD", "Open", "+13.33", "+8.03, +18.51", "<0.001"],
        ["SFT vs QC", "VQA-RAD", "Closed", "+4.04", "0.00, +8.09", "0.057"],
        ["SFT vs MMedPO", "SLAKE", "Open", "+5.08", "+2.56, +7.66", "<0.001"],
        ["SFT vs MMedPO", "VQA-RAD", "Open", "+15.75", "+10.78, +21.35", "<0.001"],
    ],
    caption="表 D1  主结果的关键配对比较（单位：百分点；主实验 1 个训练 seed）",
    font_size=8.0,
)

doc.save(OUT)
print("saved", OUT)
