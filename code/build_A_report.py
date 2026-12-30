# -*- coding: utf-8 -*-
"""Build the A-line GATE-MedQ report (MML-2026 course project)."""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"D:\作业\MML\MML2026_Final_Delivery_20261226"
FIG = os.path.join(ROOT, "03_方案图_可编辑")
OUT = os.path.join(ROOT, "01_正文报告", "MML2026_A_GATE_MedQ_Report_可编辑.docx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.75); sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.85); sec.right_margin = Inches(0.85)
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(10.2)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
style.paragraph_format.space_after = Pt(3)
style.paragraph_format.line_spacing = 1.08

def run_font(r, size=10.2, bold=False, color=None):
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.font.bold = bold
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    if color:
        r.font.color.rgb = color

def para(text, size=10.2, bold=False, space_after=3, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text); run_font(r, size, bold); r.font.italic = italic
    return p

def heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8 if level == 1 else 5)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text); run_font(r, 14 if level == 1 else 11.5, True,
                                   RGBColor(35, 65, 120))
    return p

def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(1.5)
    r = p.add_run(text); run_font(r, 9.8)

def figure(path, caption, width=6.4):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    c = doc.add_paragraph(caption); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in c.runs:
        run_font(r, 8.8); r.font.italic = True; r.font.color.rgb = RGBColor(80, 80, 80)

def table(headers, rows, caption=None, font_size=8.2):
    if caption:
        cp = doc.add_paragraph(caption); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in cp.runs:
            run_font(r, 8.8); r.font.italic = True; r.font.color.rgb = RGBColor(80, 80, 80)
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ""
        r = c.paragraphs[0].add_run(str(h)); run_font(r, font_size, True)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            r = cells[j].paragraphs[0].add_run(str(v)); run_font(r, font_size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

# Title
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("GATE-MedQ：门控领域自适应 LoRA 专家的医学视觉问答"); run_font(r, 20, True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("——MML-2026 第三组 A 线真实实验报告"); run_font(r, 12, False, RGBColor(75, 75, 75))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("MML-2026 多模态学习课程大作业 · 第 3 组（自选模块）\n姓名：项骐    学号：2024337621162    班级：智能科学与技术（2）班")
run_font(r, 9.2, False, RGBColor(95, 95, 95))

heading("摘要", 1)
para("本报告记录第三组 A 线的真实实验。项目从 NODAL 风格的图先验/结构约束迁移出发，最终发现一个更强也更简单的基线：在共享 Qwen2.5-VL-7B SFT 底座上，分别继续训练 SLAKE-EN 与 VQA-RAD 的领域专用 LoRA 专家，并用问题文本域门控路由；VQA 专家再用 KG+OPEN evidence gate 做一次小修复。SLAKE-EN 达到 Closed/Open 81.73/80.46，VQA-RAD 达到 84.93/55.74；若不考虑域门控误差，双域专家上界为 81.97/80.20 与 84.93/55.93。VQA-RAD 仅域适配相对 7B 全量 SFT 的提升为 +5.88/+11.54（配对 bootstrap p=0.001/<0.001），evidence gate 再给 VQA Open +1.12 且 Closed 不变。NODAL 风格 KG 图/PPR、学习式约束 verifier、7B MedEvo 修复、closed prompt 和硬物理约束没有提供可靠额外增益，报告如实给出这些负结果与限制。")

heading("1 引言", 1)
para("MML-2026 第三组为自选模块、开式选题，要求覆盖 SLAKE 与 VQA-RAD、至少两类以上模态，并优先依托 MMoKD、MedEvo、MMedPO 做二次开发，以数据质量评估和模态冲突协调为切入点。A 线的起始问题是：能否把原 NODAL 项目的记录空间图先验、Laplacian 结构与物理约束迁移到医学 VQA？在完成数据审计、7B/3B SFT、域适配器、KG 图/证据模块与诊断实验后，结论是：NODAL 图/物理先验的迁移没有带来稳定增益；真正带来显著增益的是领域专用 LoRA 适配器与 VQA-RAD 定向继续训练。")
para("本报告不把负结果藏起来：它把 7B MedEvo、规则 KG 图、学习式 verifier、closed prompt 等列入消融，并把没有实现的硬物理约束写入限制。最终主方法为 GATE-MedQ：共享底座 + 两个领域 LoRA 专家 + 问题文本域门控 + VQA KG+OPEN evidence gate；evidence gate 只贡献 VQA Open +1.12，远小于领域适配本身的增益，但它是本次唯一可复现的 KG 正向增益。")

heading("2 数据与评测", 1)
para("数据使用课程指定的 SLAKE-EN 与 VQA-RAD 官方划分。SLAKE-EN 为 train 4,919 / val 1,053 / test 1,061；VQA-RAD 为 train 3,064 / test 451，去除与测试集精确 (image, question) 重叠的 22 条训练行后为 3,042。合并 7B SFT 训练集 7,961。SLAKE KG 去占位 head/tail 后 2,461 个英文三元组；检索只匹配问题中显式出现的 head，不使用 QA gold triple。测试集不参与训练、偏好或阈值选择。")
para("评测沿用 MMedPO 的 eval_vqa.py 口径：CLOSED 为 gt-in-pred yes/no accuracy，OPEN 为 token recall；同时报告 F1/EM/BLEU。统计使用测试集配对 bootstrap（2,000 次），只估计测试抽样不确定性，不包含训练 seed 方差。")
para("需要额外说明一个数据层面的限制：VQA-RAD 的 203 张测试图像全部在训练集中出现过（图像级有重叠，但问题/答案组合不重叠）。我们把 179 道 OPEN 测试题按“图像与归一化答案组合是否在训练集中出现过”分组：出现过的 99 题，7B SFT 与 VQA 专家 Open 为 46.47 对 66.04（+19.56）；未出现过的 80 题，为 39.31 对 40.92（+1.60）。这说明当前增益主要来自已见图像上的同答案类型迁移，对未见过组合的泛化增益有限。该现象作为限制如实报告，后续需补充图像完全隔离的训练/测试划分实验。")
figure(os.path.join(FIG, "dataset_overview.png"),
       "图 1  数据集示例与用途：SLAKE-EN/VQA-RAD 的真实样例、官方划分、KG 以及训练/评测用途。左侧 SLAKE 示例为 CT；右侧 VQA-RAD 示例为胸部放射图像。")

heading("3 方法", 1)
figure(os.path.join(FIG, "方案图附图_GATE_MedQ_framework.png"),
       "图 2  GATE-MedQ 方案框架（附图）：A 数据与评测 → B 训练 → C 推理 → D 结果与代价。可编辑原生形状版本见 03_方案图_可编辑/方案图附图_GATE_MedQ_framework_可编辑.pptx。", width=6.4)
figure(os.path.join(FIG, "方案图主图_GATE_MedQ_pipeline.png"),
       "图 3  GATE-MedQ 的训练和推理流程（主图）：共享 7B SFT → 两个领域 LoRA 专家 → 问题文本域门控 → VQA KG+OPEN evidence gate。可编辑原生形状版本见 03_方案图_可编辑/方案图主图_GATE_MedQ_pipeline_可编辑.pptx。")
heading("3.1 共享 7B SFT 底座", 2)
para("共享底座为 Qwen2.5-VL-7B-Instruct，4-bit NF4 + LoRA（r=16, alpha=32，语言层 q/k/v/o/gate/up/down）。在 7,961 条 QA 上做 1 epoch SFT：batch=1、grad_accum=8、lr=1e-4、max_pixels=448×448；训练 3,159 s，8.34B 总参数、47.59M 可训练参数（0.57%）。该底座用于两个领域专家的初始化。")
heading("3.2 领域专用 LoRA 专家", 2)
para("从 7B SFT final 出发，分别在 SLAKE-EN train（4,919 QA，1,861 s）和 VQA-RAD train（3,042 QA，1,157 s）上继续训练 1 epoch，得到 SLAKE 专家与 VQA 专家。两者共享底座，但各有一个 47.59M 的 LoRA；因此双域系统只有 95.18M 可训练参数（1.14%）。这一步是报告中最主要的实际增益来源。")
heading("3.3 GATE 域门控", 2)
para("在部署时不能假定知道输入属于哪个 benchmark，因此用问题文本训练一个轻量 TF-IDF + LogisticRegression 域门控（训练集按 dataset 标签），将输入路由到 SLAKE 或 VQA 专家。门控在 SLAKE test 上 1,039/1,061 路由正确（97.9%），VQA-RAD test 上 425/451 路由正确（94.2%）。主表报告门控后的真实结果；同时给出不经过门控误差的双域专家上界，作为对照。")
heading("3.4 Evidence gate 与 NODAL 迁移", 2)
para("Evidence gate 使用检索到的 kg_text，仅在 KG 覆盖且为 OPEN 的样本上生成一次修复回答；不使用 gold triple。NODAL 迁移尝试了：（i）KG 实体图 + 个性化 PageRank 的规则 rerank；（ii）50 维 KG 图/关系/答案先验特征训练的学习式约束 verifier；（iii）7B 全量 open-gated MedEvo；（iv）closed prompt；（v）KG+open gated repair。前四项没有成为主增益；KG+open 在 VQA 专家上给出 Closed 不变、Open +1.12 的小幅正向增益，因此保留为 GATE 的 evidence gate。硬物理约束（lead-field、成像物理残差等）未实现；本报告不声称有物理约束创新。")
heading("3.5 与 MMoKD/MedEvo/MMedPO 的关系", 2)
para("前序 MedQConflict 阶段已实际完成 MMedPO-style DPO、QC-MMedPO、MedEvo 轻量修复、MoMKD 检索记忆与质量 agent 的实验；A 线在此基础上发现：7B 全量 SFT 的 Open 更好，但 VQA-RAD Closed 低于 3B；VQA 专用 LoRA 适配把 VQA 两个指标同时显著提高。旧阶段的 MMedPO/MedEvo/MoMKD 数字作为附录 D 的历史消融；A 线主表不再把它们当作主模型。")

heading("4 实验设置", 1)
para("硬件为单张 RTX 4090 24GB。7B 训练/推理使用 4-bit QLoRA；7B SFT 训练 52.7 min，VQA 专家继续训练 19.3 min，SLAKE 专家 31.0 min；3B SFT 59.2 min。所有模型使用相同 SLAKE-EN/VQA-RAD 官方 test 和 MMedPO eval_vqa 协议。")

heading("5 结果", 1)
heading("5.1 主结果", 2)
table(
    ["Method", "SLAKE Closed", "SLAKE Open", "VQA Closed", "VQA Open"],
    [
        ["3B SFT", "81.73", "79.28", "80.88", "41.98"],
        ["7B SFT", "82.21", "79.55", "79.04", "43.27"],
        ["7B SLAKE expert", "81.97", "80.20", "81.62", "41.99"],
        ["7B VQA expert", "81.25", "79.93", "84.93", "54.81"],
        ["GATE dual (门控+evidence)", "81.73", "80.46", "84.93", "55.74"],
        ["Dual experts 上界 (真实域+KG)", "81.97", "80.20", "84.93", "55.93"],
    ],
    caption="表 1  官方测试集主结果（Closed/Open，单位 %；Open 为 recall）",
)
para("GATE dual 使用问题文本域门控和 VQA evidence gate，真实部署路径得到 SLAKE 81.73/80.46、VQA 84.93/55.74；真实域上界为 81.97/80.20、84.93/55.93。VQA 专用适配器（尚未加 evidence gate）相对 7B 全量 SFT 的 Closed +5.88、Open +11.54（配对 bootstrap p=0.001/<0.001）；相对 3B SFT，Open +12.83（p<0.001），Closed +4.04（p=0.099）。evidence gate 在 VQA 专家上把 Closed 保持 84.93、Open 从 54.81 提到 55.93；经过 94.2% 域门控后为 55.74。SLAKE 专家相对 7B 全量的 Closed -0.24、Open +0.65 均不显著（p=0.927/0.495）。")
figure(os.path.join(FIG, "results_main.png"),
       "图 4  内部同协议主结果对比：VQA-RAD 提升明显，SLAKE-EN 基本持平。该图只对比本项目的 3B/7B/领域专家/GATE+KG，没有官方 MMedPO/MedEvo 同条件复现。")
heading("5.2 消融与负结果", 2)
table(
    ["Experiment", "Result", "Conclusion"],
    [
        ["7B full + open-gated MedEvo", "SLAKE Open 79.55→71.54; VQA Open 43.27→39.97", "7B 上明显变差，不采用"],
        ["7B full + KG+open gated", "SLAKE Open 78.48; VQA Open 43.83", "VQA Open +0.56；SLAKE 变差，非主增益"],
        ["7B VQA expert + KG+open", "VQA 84.93/54.81→84.93/55.93", "Closed 不变、Open +1.12；保留为 evidence gate"],
        ["7B closed-only prompt", "VQA Closed 79.04→79.41", "+0.37，未解决 7B VQA Closed 问题"],
        ["Rule KG graph + PPR rerank", "0/100 answers changed", "规则图不能直接当 verifier"],
        ["Learned KG/constraint verifier", "Open 41.28 vs 44.68", "50 维特征不足以选择候选"],
        ["3B MMedPO-style DPO (历史)", "SLAKE 81.25/73.43; VQA 79.04/26.00", "旧阶段 DPO 明显降 Open recall"],
        ["3B QC-MMedPO (历史)", "SLAKE 81.25/73.73; VQA 79.41/28.42", "相对 MMedPO 有改善，但不及 7B/专家"],
        ["3B MedEvo gated (100)", "Closed 88.00/Open 44.68 vs 88.00/40.28", "3B 100 样本有 Open 增益；7B 未复现"],
        ["MoMKD memory (missing, 历史)", "48.00/18.78 → 68.00/29.55", "缺图有效，不是干净主指标增益"],
    ],
    caption="表 2  消融、历史 MedQConflict 组件与负结果",
    font_size=8.0,
)
heading("5.3 题型级表现", 2)
table(
    ["SLAKE question type", "n", "CLOSED n", "OPEN n", "Closed %", "Open %"],
    [
        ["Organ", "253", "154", "99", "85.7", "89.6"],
        ["Position", "186", "23", "163", "69.6", "73.7"],
        ["Abnormality", "150", "109", "41", "78.0", "41.1"],
        ["Knowledge graph", "148", "39", "109", "71.8", "76.6"],
        ["Modality", "108", "33", "75", "87.9", "96.0"],
        ["Size", "65", "26", "39", "80.8", "94.9"],
        ["Plane", "58", "28", "30", "100.0", "100.0"],
        ["Quantity", "52", "0", "52", "-", "73.1"],
        ["Color", "34", "4", "30", "25.0", "100.0"],
        ["Shape", "7", "0", "7", "-", "28.6"],
    ],
    caption="表 3  GATE-MedQ 在 SLAKE-EN 各题型上的表现（测试集，n=1,061）",
    font_size=8.0,
)
table(
    ["VQA-RAD question type", "n", "CLOSED n", "OPEN n", "Closed %", "Open %"],
    [
        ["PRES", "163", "119", "44", "89.1", "61.6"],
        ["POS", "58", "8", "50", "62.5", "48.9"],
        ["ABN", "56", "38", "18", "68.4", "61.1"],
        ["SIZE", "45", "40", "5", "90.0", "48.5"],
        ["MODALITY", "33", "17", "16", "94.1", "64.6"],
        ["PLANE", "26", "12", "14", "100.0", "82.1"],
        ["OTHER", "26", "11", "15", "45.5", "12.0"],
        ["ATTRIB", "17", "13", "4", "92.3", "50.0"],
        ["ORGAN", "10", "2", "8", "100.0", "62.5"],
        ["COUNT", "6", "4", "2", "75.0", "50.0"],
        ["COLOR", "3", "3", "0", "100.0", "-"],
    ],
    caption="表 4  GATE-MedQ 在 VQA-RAD 各题型上的表现（主要题型 n=443/451；8 条复合题型从略）",
    font_size=8.0,
)
para("题型结果与总表一致：SLAKE 的 Shape（Open 28.6）、Abnormality（Open 41.1）、Quantity（Open 73.1）较弱；VQA-RAD 的 OTHER（Open 12.0）、PRES 的 Open（61.6）和 SIZE 的 Open（48.5）较弱。CLOSED/OPEN 分组显示，短答/判断类问题总体强于病理描述与位置/形状类问题。")

heading("5.4 质量/冲突/缺失诊断", 2)
table(
    ["Condition (7B VQA expert)", "Closed", "Open"],
    [
        ["Clean", "88.00", "54.16"],
        ["Gaussian noise", "90.00", "54.34"],
        ["Gaussian blur", "84.00", "55.36"],
        ["Occlusion", "86.00", "45.77"],
        ["Low contrast", "92.00", "52.58"],
        ["Missing image", "56.00", "16.53"],
        ["Image-question mismatch", "70.00", "19.30"],
        ["KG clean (SLAKE/VQA)", "81.36 / 77.46", "74.39 / 53.94"],
        ["KG conflict (SLAKE/VQA)", "81.36 / 77.46", "74.39 / 53.94"],
    ],
    caption="表 5  质量/缺失/冲突诊断（每条件 100 样本，7B VQA expert）",
    font_size=8.2,
)
para("质量降级与缺图/图文不匹配仍是主要风险；缺图 Closed 从 88 降到 56，Open 从 54.16 降到 16.53。KG clean/conflict 输出相同，因为主方法未使用 KG 进行答案仲裁；这也解释了为何 KG 冲突协调没有形成有效主贡献。")
heading("5.5 错误分析", 2)
para("VQA 专家在 250 条 yes/no CLOSED 上的混淆矩阵为 TP=100、FP=14、FN=17、TN=119（yes/no 子集准确率 87.6%；总体 CLOSED 84.93% 还包含 22 条 one/left/smaller 等非 yes/no 短答）。错误更偏漏判（FN=17 高于 FP=14），与 VQA-RAD 中“有证据/无证据”边界模糊、图像分辨率/切面不完整有关。GATE 的 26 条误路由集中在 SLAKE 专家被用于少量 VQA 题：带 evidence gate 后 VQA Open 为 55.74，而真实域上界为 55.93，约 0.19 个点来自域门控误差。")
heading("5.6 效率", 2)
table(
    ["Method", "Params", "Trainable", "Cumulative Train", "Latency", "Tokens/q"],
    [
        ["3B SFT", "3.79B", "37.15M", "0.99 h", "0.29/0.27 s", "249/268"],
        ["7B SFT", "8.34B", "47.59M", "0.88 h", "0.256 s", "249/268"],
        ["7B SLAKE expert", "8.34B", "47.59M", "1.40 h", "0.245/0.273 s", "249/268"],
        ["7B VQA expert", "8.34B", "47.59M", "1.20 h", "0.256 s", "249/268"],
        ["GATE dual", "8.34B", "95.18M", "1.72 h", "0.25–0.27 s", "249/268"],
    ],
    caption="表 6  参数、训练与推理效率（GPU 为 RTX 4090；延迟为测试集平均）",
    font_size=8.0,
)
figure(os.path.join(FIG, "a_efficiency_bubble.png"),
       "图 5  A 线效率气泡图；x 为累计训练 GPU 小时，y 为两数据集平均 Open recall，气泡大小为可训练参数。")

heading("6 讨论与限制", 1)
para("A 线得到的最强事实是：VQA-RAD 专用 LoRA 专家把 VQA-RAD Closed/Open 从 79.04/43.27 提升到 84.93/54.81；共享 7B 底座、每个领域一个 47.59M LoRA、继续训练 1 epoch 是这个增益的直接来源。evidence gate 再给 VQA Open +1.12（54.81→55.93，Closed 不变）。GATE 域门控在问题文本上准确率为 97.9%/94.2%，门控后仍为 81.73/80.46 与 84.93/55.74。")
para("负结果同样重要：NODAL 风格的 KG 实体图/PPR、50 维学习式约束 verifier、7B MedEvo 修复、closed prompt 都没有提供可靠增量；KG+open 只在 VQA 专家上是小幅正向（+1.12 Open），不能解释主增益；硬物理约束未实现。因此本报告没有宣称“NODAL 图/物理约束带来了主要增益”。主方法是一个领域自适应 PEFT 方案，而不是一个新的多模态融合架构。")
para("限制包括：域门控是问题文本分类器，存在 2.1%/5.8% 的误路由；双域系统需要两个 LoRA（95.18M），不是单一 adapter；主结果只有一个训练 seed，无法估计训练方差；VQA-RAD 测试图像全部在训练集中出现过，图像级泛化证据不足；只评测 SLAKE-EN/VQA-RAD，没有中文 SLAKE、PathVQA 等；没有与全部最新 2026 SOTA 做统一协议复现；MedEvo/MoMKD/MMedPO 主要是前序阶段的历史消融，未与 7B 专家做完整端到端合流；物理/解剖硬约束没有实现。")

heading("7 结论", 1)
para("A 线最可靠的结论是：在单卡 4090 上，Qwen2.5-VL-7B 共享 SFT 底座 + SLAKE/VQA 领域专用 LoRA 专家 + 轻量域门控 + VQA KG+OPEN evidence gate，可以在 MMedPO eval_vqa 协议下达到 VQA-RAD 84.93/55.74（真实域上界 84.93/55.93）与 SLAKE-EN 81.73/80.46（真实域上界 81.97/80.20）；VQA 相对 7B 全量 SFT 的提升统计显著。NODAL 图先验/约束迁移与硬物理约束目前没有产生可靠增益，仍需新的表示级方法或真实物理元数据。")

heading("8 后续实验计划（待补）", 1)
para("基于当前结果和评审建议，后续优先补三类实验，用于区分“领域适配”与“额外训练步数”、检验图像级泛化，并检验 KG 冲突协调是否真正生效：")
bullet("等训练预算对照：从同一 7B SFT 检查点出发，分别用混合数据 3,042 条与 VQA-RAD 3,042 条继续训练，学习率、步数、batch 完全一致，比较 VQA-RAD 指标，回答增益来自领域适配还是额外训练。")
bullet("图像完全隔离的泛化实验：按图像而非问题划分 train/test，重新训练 VQA 专家并在未见图像上评测；同时报告已见/未见（图像，答案）组合的 OPEN 分层结果。")
bullet("KG 冲突与多模态协作实验：把冲突后的 kg_text 真正输入模型，比较 clean/conflict/缺失三种条件，并加入图像 agent、KG agent、文本先验 agent 的分歧率与选择性准确率。")
para("以上为待补计划，未计入当前主表结果；当前报告只报告已完成的实验。")
heading("参考文献", 1)
for ref in [
    "[1] Liu et al. SLAKE: A Semantically-Labeled Knowledge-Enhanced Dataset for Medical Visual Question Answering. MICCAI 2021.",
    "[2] Lau et al. A dataset of clinically generated visual questions and answers about radiology images. Scientific Data, 2018.",
    "[3] Zhu et al. MMedPO: Aligning Medical Vision-Language Models with Clinical-Aware Multimodal Preference Optimization. ICML 2025.",
    "[4] Wang et al. MedEvo: Medical Reasoning Evolution through Knowledge Navigation. arXiv:2610.17690, 2026.",
    "[5] Guo et al. Momentum Memory for Knowledge Distillation in Computational Pathology. CVPR 2026.",
    "[6] Du et al. Decoding Visual Neural Representations by Multimodal Learning of Brain-Visual-Linguistic Features. IEEE TPAMI, 2023.",
    "[7] Chen et al. NODAL: A Node-Level Spatial Coupling Framework with Dual Graph Operators for Multimodal Neural Visual Decoding. TNSRE manuscript, 2026.",
    "[8] Rafailov et al. Direct Preference Optimization. NeurIPS 2023.",
    "[9] Qwen Team. Qwen2.5-VL Technical Report, 2025.",
    "[10] Karniadakis et al. Physics-informed machine learning. Nature Reviews Physics, 2021.",
]:
    para(ref, size=8.6, space_after=1.5)

heading("附录 A 数据审计", 1)
for t in [
    "SLAKE 英文子集：train 4,919 / val 1,053 / test 1,061；VQA-RAD：3,064 / 451，去重后 train 3,042；合并 SFT 7,961。",
    "VQA-RAD 官方 train/test 精确 (image, question) 重叠训练行 22 条（14 个唯一 pair）已从训练中剔除。",
    "MMedPO 偏好对：6,716 → 6,715（去掉 1 条测试泄漏）。",
    "KG：2,461 个英文三元组，407 个 head token keys；SLAKE-EN test 覆盖 432/1,061，VQA-RAD test 156/451。",
    "VQA-RAD 图像级重叠：203/203 张测试图像在训练集中出现过；179 道 OPEN 题中 99 道（55.3%）的（图像，归一化答案）组合在训练集中出现过；按该组合分组，7B SFT/VQA 专家 Open 分别为 46.47/66.04（已见）与 39.31/40.92（未见）。",
]:
    bullet(t)
heading("附录 B 质量扰动示例", 1)
figure(os.path.join(FIG, "MedQConflict_quality_examples.png"),
       "图 B1  SLAKE 测试图像的真实质量扰动；可编辑原生形状版本见 03_方案图_可编辑/MedQConflict_quality_examples.pptx。",
       width=6.5)
heading("附录 C 训练/诊断记录", 1)
for t in [
    "7B SFT: experiments/a_sft_7b; 3,159 s; SLAKE 82.21/79.55; VQA 79.04/43.27.",
    "7B VQA expert: experiments/a_sft_7b_vqa; 1,157 s; VQA 84.93/54.81; SLAKE 81.25/79.93.",
    "7B VQA expert + KG+open: experiments/a_kg_vqaex_vqarad; VQA 84.93/55.93 (KG+OPEN 修复 49 条；Closed 不变).",
    "7B SLAKE expert: experiments/a_sft_7b_slake; 1,862 s; SLAKE 81.97/80.20; VQA 81.62/41.99.",
    "3B SFT: experiments/a_sft_3b; 3,554 s; SLAKE 81.73/79.28; VQA 80.88/41.98.",
    "诊断: experiments/a_diag_*; 7B VQA expert 的 clean/noise/blur/occlusion/low-contrast/missing/mismatch 与 KG clean/conflict.",
    "代码/脚本: /root/autodl-tmp/mml2026/code (服务器) 与 D:\\论文\\MML2026_V2\\code (本地)。",
]:
    bullet(t)
heading("附录 D 旧阶段 MedQConflict 结果", 1)
table(
    ["Method (3B, old stage)", "SLAKE Closed/Open", "VQA Closed/Open"],
    [
        ["SFT", "81.01/78.52", "83.46/41.75"],
        ["MMedPO-style DPO", "81.25/73.43", "79.04/26.00"],
        ["QC-MMedPO", "81.25/73.73", "79.41/28.42"],
        ["Summary", "DPO 降 Open；QC 相对 MMedPO 有改善，但未超 SFT", ""],
    ],
    caption="表 D1  前序 MedQConflict 阶段的历史对照（旧服务器，3B）",
    font_size=8.0,
)

doc.save(OUT)
print("saved", OUT)
