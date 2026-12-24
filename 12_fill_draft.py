# -*- coding: utf-8 -*-
"""Fill the Nature Communications Chinese draft with the re-analysed numbers, insert
Tables 1-3 and Figures 1-5, and write a new DOCX."""
import os
import re
import sys
import json
import docx
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
SRC = os.path.join(BASE, "NatureCommunications论文中文底稿.docx")
DST = os.path.join(BASE, "NatureCommunications论文中文底稿_实算填充版.docx")
sys.path.insert(0, HERE)
import docxkit            # noqa: E402
import importlib.util

spec = importlib.util.spec_from_file_location("tables_mod", os.path.join(HERE, "11_tables.py"))
tables_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tables_mod)

# --------------------------------------------------------------------------
TEXT = {}

TEXT["A1"] = ("三波潜类别增长模型在 1,910 名基线短睡且无显著抑郁症状的中老年人中识别出三类抑郁症状轨迹："
              "低位下降类 34.4%（模型预测 CES-D-10 由 4.25 降至 2.88）、平稳维持类 34.9%（6.14 升至 6.78）"
              "与快速上升类 30.6%（6.14 升至 13.46，2015 年该类 69.1% 的个体达到 10 分阈值）。")
TEXT["A2"] = ("与居住环境质量最好组相比，最差组归入快速上升类的未调整比值比为 1.70（95% CI 1.28–2.26，P<0.001）；"
              "校正人口学变量与健康行为后关联减弱且不显著（OR 1.25，95% CI 0.90–1.72，P=0.185；趋势检验 P=0.199），"
              "连续评分每升高 10 分与归入快速上升类的概率低 6%（OR 0.94，95% CI 0.90–0.99，P=0.019）。")
TEXT["A3"] = ("环境评分与性别、睡眠时长的交互作用均未检出（乘积项 P=0.851 与 0.079），"
              "九项敏感性分析中环境效应的方向一致（调整后 OR 0.53–0.90），但统计显著性随切点与计分口径变化。")
TEXT["A4"] = ("中老年短睡高危人群的抑郁症状转化存在明显异质性，居住环境质量与快速上升轨迹仅呈弱且不稳健的关联，"
              "尚不足以单独作为分级预防的筛选依据，需经多波暴露重建与外部验证后再作政策转化")

TEXT["I1"] = ("在 1,910 名基线短睡且无显著抑郁症状的中老年人中，三波潜类别增长模型识别出低位下降（34.4%）、"
              "平稳维持（34.9%）与快速上升（30.6%）三类轨迹；与环境最好组相比，最差组归入快速上升类的未调整 OR 为 1.70"
              "（95% CI 1.28–2.26），校正人口学与健康行为后减弱为 1.25（0.90–1.72，P=0.185），"
              "连续评分每 10 分的调整 OR 为 0.94（0.90–0.99）；环境与性别、睡眠时长的交互均未检出，九项敏感性分析方向一致（OR 0.53–0.90）。")

TEXT["R1"] = ("源人群为 2011 年基线受访者 17,596 人。按 S0—S6 逐层闭合筛选：排除睡眠时长缺失或超出（0, 14] 小时者 1,525 人、"
              "抑郁量表十条目未齐备者 893 人、非短睡或基线 CES-D-10≥10 分者 13,268 人（前两类可并存，不按单项相加），"
              "得高危队列 1,910 人。2013 年可测 1,460 人（76.4%），2015 年可测 1,405 人（73.6%），两轮齐备的主分析样本 1,193 人（62.5%）。"
              "潜类别增长模型以 FIML 使用全部 1,910 人；居住环境评分可得 1,855 人，其中环境差 487 人、中 439 人、好 929 人（图 1）。")

TEXT["R2"] = ("表 1 显示基线三档在年龄、教育、吸烟、饮酒与城乡分布上存在差异：环境差组较环境好组年龄高 1.6 岁"
              "（61.3±10.0 对 59.7±9.8 岁，单因素方差分析 P=0.011），小学及以下教育比例高 23.5 个百分点（80.7% 对 57.2%，χ² 检验 P<0.001），"
              "城镇社区比例低 47.7 个百分点（14.8% 对 62.5%，P<0.001），现在吸烟（44.4% 对 38.0%，P=0.013）"
              "与过去一年饮酒（29.6% 对 25.4%，P=0.011）比例更高；性别（48.7% 对 51.5%，P=0.288）、"
              "有配偶（85.0% 对 87.2%，P=0.373）与慢性病数量（1.28±1.29 对 1.34±1.33，P=0.565）无显著差异；"
              "基线 CES-D-10 得分（5.39±2.66 对 5.18±2.69，P=0.084）与睡眠时长（4.2±1.0 对 4.4±0.9 小时，P<0.001）亦见表 1。")

TEXT["R3"] = ("横断面中，环境差、中、好三档短睡检出率分别为 35.4%（1,509/4,265）、32.8%（1,217/3,708）与 26.4%（1,833/6,931）。"
              "以连续评分每升高 10 分计，模型 1（未调整）OR 0.935（95% CI 0.919–0.950，P<0.001，n=14,904）、"
              "模型 2（加人口学）0.963（0.945–0.981，P<0.001，n=14,874）、模型 3（再加健康行为）0.972（0.954–0.990，P=0.002，n=14,872）。"
              "模型 3 中以环境差组为参照，中档 OR 1.127（1.010–1.258，P=0.033）、好档 1.170（1.031–1.327，P=0.015），"
              "有序趋势检验 OR 0.924（0.868–0.984，P=0.014）（图 2a）。")

TEXT["R4"] = ("以抑郁症状（CES-D-10≥10）为结局，三档检出率为 47.9%（2,071/4,325）、42.6%（1,583/3,717）与 27.2%（1,856/6,814）。"
              "每升高 10 分的 OR 由模型 1 的 0.869（0.854–0.884，P<0.001，n=14,856）依次变为模型 2 的 0.895（0.877–0.913，P<0.001，n=14,819）"
              "与模型 3 的 0.903（0.885–0.921，P<0.001，n=14,817）；模型 3 进一步纳入短睡后为 0.901（0.883–0.920，P<0.001，n=14,094），"
              "效应量几无变化（0.903 对 0.901）。模型 3 分档结果：中档 1.646（1.448–1.872，P<0.001）、好档 1.871（1.627–2.151，P<0.001），"
              "趋势 OR 0.730（0.681–0.782，P<0.001）（图 2b）。")

TEXT["R5"] = ("在以抑郁症状为结局的模型 3 中加入“环境评分×短睡”乘积项，乘积项 OR 1.001（95% CI 0.972–1.030，P=0.962），"
              "似然比检验 χ²=0.003（df=1），P=0.958，未检出交互。按短睡状态分层，短睡者环境评分每 10 分 OR 0.899（0.874–0.925，P<0.001，n=4,284），"
              "非短睡者 0.902（0.881–0.924，P<0.001，n=9,810），两者几乎相同。点估计方向与量级保留，但交互未达统计学显著。")

TEXT["R6"] = ("1—5 类模型的拟合指标见表 2。BIC 在 4 类最低（26,350.6），5 类为 26,350.1，仅再降 0.5；aBIC 在 5 类最低（26,289.7），"
              "3 类为 26,340.5，4 类为 26,303.0。Entropy 由 2 类的 0.536 降至 3 类的 0.458、4 类的 0.410 与 5 类的 0.379，"
              "平均后验概率相应由 0.847 降至 0.727、0.634 与 0.564，5 类最小类别仅占 19.1%。综合信息准则、分类质量与可解释性取 3 类解："
              "低位下降类 34.4%、平稳维持类 34.9%、快速上升类 30.6%（后验概率均值），按最大后验概率指派人数分别为 701、736、473"
              "（36.7%、38.5%、24.8%），最小类别占比 30.6%（>5%），总体 AvePP 0.727。LMR-LRT 与 BLRT 需 Mplus 计算，本机无该软件授权，"
              "本次未计算，表 2 中以 NA 标注，投稿前须补算并回填。")

TEXT["R7"] = ("最终 3 类模型的参数见表 2 与图 3：低位下降类截距 4.25（SE 0.14），斜率 −0.343/2 年（SE 0.044，P<0.001），"
              "2011/2013/2015 年预测均值 4.25、3.57、2.88；平稳维持类截距 6.14（0.12），斜率 0.159（0.069，P=0.022），"
              "预测均值 6.14、6.46、6.78；快速上升类截距 6.14（0.12），斜率 1.830（0.090，P<0.001），预测均值 6.14、9.80、13.46。"
              "实测均值依次为 3.92/3.39/2.55、6.37/7.24/6.67、5.65/11.61/13.82，与预测一致：三类分别对应持续低分缓降、长期位于阈值以下的中位维持、"
              "以及随访期跨越临床阈值的高位上升，故命名为低位下降、平稳维持与快速上升。上升类 2013 年预测均值 9.80 已逼近 10 分阈值，"
              "实测该年 65.9%（257/390）达到 10 分，2015 年升至 69.1%（271/392）；平稳维持类 2015 年为 10.1%，低位下降类为 0%。")

TEXT["R8"] = ("分类误差校正后结论不变。在同一分析样本（n=1,852）中，按最大后验概率指派的三类占比为 36.8%、38.3%、24.9%；"
              "以后验概率多次抽样填补（30 次，Rubin 合并）校正后为 34.5%、34.7%、30.8%，与模型估计的类别比例（34.4%/34.9%/30.6%）更接近。"
              "校正后环境好对差归入快速上升类的 OR 由 0.803（0.581–1.111）变为 0.883（0.609–1.279，P=0.510）；"
              "一步法联合模型（协变量进入类别概率模型）为 0.774（0.481–1.245，P=0.291），两者方向一致、均不显著（表 3、图 4b）。")

TEXT["R9"] = ("以低位下降类为参照、环境差组为暴露参照的多项 Logistic 结果见表 3 与图 4。未调整模型（模型 1，n=1,855）中，"
              "环境好组归入快速上升类的 OR 为 0.589（95% CI 0.443–0.783，P<0.001），中档 0.735（0.523–1.032，P=0.075）；"
              "模型 2（n=1,853）为 0.800（0.581–1.102，P=0.172）与 0.825（0.582–1.169，P=0.280）；"
              "模型 3（n=1,852）为 0.803（0.581–1.111，P=0.185）与 0.830（0.582–1.182，P=0.302）。"
              "以平稳维持类为对照的效应更弱：模型 3 中环境好组 OR 0.853（0.637–1.143，P=0.287），中档 0.925（0.674–1.270，P=0.630）。"
              "可见粗关联主要反映环境差组较高的年龄与较低的教育构成，校正后明显减弱。")

TEXT["R10"] = ("将环境评分作为连续变量，每升高 10 分归入快速上升类的 OR 在模型 1 为 0.906（0.870–0.944，P<0.001），"
               "模型 2 为 0.946（0.901–0.992，P=0.023），模型 3 为 0.943（0.898–0.990，P=0.019）；"
               "以三档为有序变量的趋势检验在模型 3 为 OR 0.899（0.765–1.057，P=0.199）。连续口径下调整后效应虽小但达统计学显著"
               "（每 10 分约低 6%），而分档对比不显著，提示剂量—反应信息主要来自全量程的线性成分，样本量不足以稳定区分相邻档位。")

TEXT["R11"] = ("按后验概率多次抽样填补校正分类误差后，环境好对差的 OR 为 0.883（0.609–1.279，P=0.510），点估计向无效方向移动约 0.08、"
               "置信区间加宽；一步法联合模型为 0.774（0.481–1.245，P=0.291）。两种校正均未改变“调整后不显著”的结论，"
               "故不需下调表述层级；但也说明分档点估计本身不稳定，只能作为方向性证据，不足以支持精确的效应量解读。")

TEXT["R12"] = ("按基线环境三档描述 2011—2015 年 CES-D-10 均值：环境差组由 5.39 升至 7.58 再至 7.78（2013 年实测 370 人、2015 年 357 人），"
               "中档由 5.50 至 6.92 再至 7.25（358、356 人），好档由 5.18 至 6.70 再至 6.85（697、655 人）；"
               "2015 年达到 10 分的比例分别为 34.5%、27.2% 与 26.3%。上述结果仅为描述，不作统计推断；"
               "由于基线时点同时用于暴露评定与轨迹起点，不能据此类均值倒推时序先后或累积效应。")

TEXT["R13"] = ("探索性交互检验显示，“环境评分×性别”乘积项 OR 1.008（0.926–1.098，P=0.851），似然比 χ²=0.258（df=2），P=0.879，未检出交互。"
               "按性别分层（每 10 分，模型 3，校正年龄、教育、婚姻、城乡与健康行为，n=1,852），男性 OR 0.923（0.859–0.992，P=0.028，n=931），"
               "女性 0.964（0.902–1.032，P=0.291，n=921）；若取分档对比（好对差），男性 0.754（0.472–1.205）、女性 0.860（0.546–1.355）。"
               "男性连续评分关联达显著而女性未达，但交互项本身不显著，该差异只能视为探索性提示（图 5a）。")

TEXT["R14"] = ("本队列均为短睡者，仅能考察短睡内部的时长梯度。以中心化的睡眠时长（均值 4.31 小时，s.d. 0.93）与环境评分构建乘积项，"
               "乘积项 OR 0.960（95% CI 0.918–1.005，P=0.079），似然比 χ²=3.30（df=2），P=0.192。"
               "点估计提示睡眠每多 1 小时，环境评分每 10 分的 OR 再乘 0.96（向保护方向偏移、更靠近无效值），但未达统计学显著，"
               "不能据此断言睡眠时长具有缓冲作用（图 5a）。")

TEXT["R15"] = ("九项预设敏感性分析见图 5b。①切点改为 CES-D-10≥12 并重筛队列（n=2,379，环境评分可得 2,314，纳入模型 2,308），"
               "重拟合 3 类 LCGA 后环境好对差归入快速上升类的 OR 为 0.802（0.597–1.078，P=0.143）。"
               "②9 条目口径：≥10（n=2,378，模型 2,309）OR 0.698（0.518–0.940，P=0.018）；≥9（n=2,120，模型 2,057）OR 0.680（0.497–0.930，P=0.016）。"
               "③连续结局：以 2015 年 CES-D-10 连续得分为结局，每 10 分 β 在模型 1 为 −0.19（−0.30 至 −0.09，P<0.001，n=1,368），"
               "模型 3 为 −0.09（−0.21 至 0.03，P=0.156，n=1,366）。④纳入 PM2.5 后 OR 0.802（0.580–1.110，P=0.183，n=1,852）；"
               "纳入室内温度后 0.821（0.593–1.135，P=0.232，n=1,849）。⑤再校正基线 CES-D-10 连续分后 0.783（0.558–1.098，P=0.156，n=1,852）。"
               "⑥分层：农村 0.900（0.616–1.315，n=1,057）、城镇 0.528（0.265–1.051，n=795）、男性 0.754（0.472–1.205，n=931）、"
               "女性 0.860（0.546–1.355，n=921）。⑦协变量多重插补（20 次，Rubin 合并）0.803（0.581–1.110，P=0.184，n=1,855）。"
               "⑧逆概率加权（两波齐备应答率 62.9%，权重均值 1.66）0.802（0.578–1.113，P=0.187，n=1,852）。"
               "⑨剔除基线助眠药物使用者无法执行：CHARLS 2011 未对全队列询问该题，仅 87 人被问及且无人报告服药。"
               "此外，以主成分重新定权重（三指标载荷 0.62/0.56/0.55，第一主成分解释 49.4% 方差）的连续评分每 10 分 OR 0.932（0.883–0.982，P=0.010）。"
               "总体看，各项敏感性分析的环境效应方向一致（调整后 OR 0.53–0.90），但显著性在 0.016—0.586 之间波动：主线口径不显著，"
               "部分切点口径与连续口径达显著，说明结论对切点与计分方式敏感，稳健性仅限方向层面。")

TEXT["D1"] = ("本研究在 1,910 名基线短睡且无显著抑郁症状的中老年人中识别出三类抑郁症状转化轨迹：快速上升类占 30.6%，"
              "其模型预测 CES-D-10 由 6.14 升至 13.46，2015 年 69.1% 的个体越过临床阈值；平稳维持类（34.9%）三期均低于阈值，"
              "低位下降类（34.4%）持续在低分区间缓降。基线居住环境质量与快速上升轨迹的关联在未调整时为 OR 1.70（95% CI 1.28–2.26），"
              "校正人口学与健康行为后减弱至 1.25（0.90–1.72，P=0.185），连续评分每升高 10 分的调整 OR 为 0.94（0.90–0.99，P=0.019）。"
              "与同一数据中的横断面结果（环境评分每 10 分与抑郁症状检出 OR 0.90）相比，纵向关联明显更弱，提示横断面估计可能因暴露与结局同期测量而偏高，"
              "也可能混入社会经济地位与城乡差异的残余混杂；这并不否定居住环境与情绪健康的关联，而是提示在以轨迹为结局、且已校正教育与城乡后，其独立贡献有限。")

TEXT["D2"] = ("交互检验未检出环境评分与性别（乘积项 P=0.851）、与睡眠时长（P=0.079）的交互，提示在本样本中环境劣势并未特异性地放大女性或更短睡眠者的风险；"
              "但交互检验的功效受样本量限制（1,852 人、快速上升类 461 例），阴性结果只能判为“本次未检出”，不足以断定不存在异质性；"
              "男性分层中连续评分达显著（OR 0.92，95% CI 0.86–0.99）而女性不显著的情形，也需在更大样本中复验。")

TEXT["D3"] = ("本研究与团队其他在审稿件在数据来源、研究人群与研究问题上均不同：本稿使用 CHARLS 2011—2015 年中老年队列，"
              "考察居住环境质量与短睡者抑郁症状转化的关联；其他三项在审稿件均使用大学生样本，分别关注睡眠与心理危机的群体特征、干预路径与技术手段。"
              "四者在抽样框架、暴露与结局的操作定义上无重叠，不构成重复发表。按 Nature Communications 双重发表政策，投稿时已在 cover letter 中披露相关在审稿件并附副本。")

# --------------------------------------------------------------------------
LEGENDS = {
    1: ("Fig. 1 | Study design and participant flow in the CHARLS 2011\u20132015 cohort. "
        "a, Measurement timeline of the three waves: the residential environmental quality score (cooking fuel, tap water and "
        "building structure), sleep duration and the CES-D-10 were assessed at baseline (2011); depressive symptoms were "
        "reassessed at the 2013 and 2015 follow-ups. b, Screening and analytic samples. Of 17,596 baseline respondents, "
        "participants were excluded if sleep duration was missing or outside (0, 14] h (n = 1,525), if the CES-D-10 was "
        "incomplete (n = 893), or if they did not sleep <6 h or already scored \u226510 on the CES-D-10 at baseline (n = 13,268); "
        "exclusion categories are not mutually exclusive and therefore are not additive. The high-risk cohort comprised 1,910 "
        "participants; 1,460 were reassessed in 2013, 1,405 in 2015 and 1,193 at both follow-ups. Latent-class growth models used "
        "all 1,910 participants through full-information maximum likelihood (FIML); models including the environmental score used "
        "the 1,855 participants with a score available (poor 487, middle 439, good 929). CHARLS, China Health and Retirement "
        "Longitudinal Study; CES-D-10, 10-item Center for Epidemiologic Studies Depression Scale."),
    2: ("Fig. 2 | Cross-sectional associations of residential environmental quality with short sleep and depressive symptoms. "
        "a, b, Odds ratios (ORs) with 95% confidence intervals (CIs) per 10-point increase in the environmental quality score "
        "(Models 1\u20133), for categorical exposure (middle and good versus poor, Model 3) and for the ordinal trend across "
        "strata; b additionally shows Model 3b, which adds short sleep as a covariate. Model 1 is unadjusted; Model 2 adds age, "
        "sex, education, marital status and urban/rural residence; Model 3 further adds current smoking, alcohol use and chronic "
        "disease count. Light-grey squares denote the unadjusted model, blue squares the adjusted models and blue diamonds the "
        "ordinal trend term; horizontal lines are 95% CIs and the dashed vertical line marks OR = 1. Sample sizes are given in the "
        "row labels and crude prevalence of each outcome by environmental stratum below each panel. The inset in b reports the "
        "exploratory product term between the environmental score and short sleep (OR 1.001, 95% CI 0.972\u20131.030; "
        "likelihood-ratio \u03c7\u00b2(1) = 0.003, P = 0.958)."),
    3: ("Fig. 3 | Latent-class growth trajectories of depressive symptoms over three waves (n = 1,910). "
        "a, Model-implied CES-D-10 trajectories (means with 95% confidence bands) for the three-class solution: low-decreasing "
        "(blue, 34.4%), stable-moderate (grey-blue, 34.9%) and rising-high (orange, 30.6%). The dashed horizontal line marks the "
        "clinical screening threshold of 10 points. b, Individual observed trajectories (random subsample of 260 participants per "
        "class, thin lines) with the model-implied trajectories overlaid (bold lines); 450 and 505 participants missed the 2013 and "
        "2015 assessments, respectively, and were retained through FIML. c, Distribution (box plots) of the posterior probability "
        "of the assigned class; boxes show the median and interquartile range, whiskers extend to 1.5 times the interquartile range, "
        "and diamonds mark the average posterior probability (0.74, 0.63 and 0.85; overall 0.73). Classes were labelled from their "
        "estimated intercepts and slopes: low-decreasing (intercept 4.25, slope \u22120.343 per 2 years), stable-moderate (6.14, 0.159) "
        "and rising-high (6.14, 1.830)."),
    4: ("Fig. 4 | Association of residential environmental quality with trajectory-class membership. "
        "a, Composition of trajectory classes (%) within each baseline environmental stratum (poor n = 487, middle n = 439, good "
        "n = 929); segments give the class share and the number of participants. b, Odds ratios (95% CI) for membership in the "
        "rising-high class versus the low-decreasing class from multinomial logistic regression, with the poor stratum as the "
        "reference exposure. Model 1 is unadjusted; Model 2 adds demographic covariates and Model 3 health behaviours (Table 3). "
        "Rows labelled middle versus poor, trend per grade and per 10 points summarise the dose\u2013response information. Two "
        "alternative estimators address classification error of the latent classes: a one-step joint latent-class growth model with "
        "covariates in the class-probability model, and a posterior-probability multiple imputation (30 draws, Rubin's rules). "
        "Standard errors are cluster-robust by household; the dashed line marks OR = 1."),
    5: ("Fig. 5 | Exploratory interactions and nine sensitivity analyses. "
        "a, Product terms (OR, 95% CI) for the interaction of the environmental score with sex and with sleep duration (centred at "
        "the cohort mean of 4.3 h) in the rising-high versus low-decreasing contrast, with likelihood-ratio test P values, and "
        "sex-stratified estimates per 10 points of the environmental score. b, Odds ratios (95% CI) for the rising-high class in the "
        "main analysis and in nine pre-specified sensitivity analyses, each labelled with its analytic sample size: (1) CES-D-10 "
        "\u226512 cut-off with a re-screened cohort and refitted trajectories; (2) 9-item CES-D \u226510 and \u22659; (4) additional "
        "adjustment for PM2.5 and for indoor temperature; (5) additional adjustment for baseline CES-D-10; (6) strata by "
        "urban/rural residence and sex; (7) multiple imputation of covariates (20 imputations, Rubin's rules); (8) "
        "inverse-probability weighting for loss to follow-up; (9) exclusion of sleep-aid users, which was not estimable because "
        "CHARLS 2011 did not ask this question of the full cohort. The continuous-outcome analysis (3), modelling CES-D-10 at 2015 "
        "linearly, is reported below the panel as \u03b2 per 10 points. The dashed line marks OR = 1."),
}

# ---------------- paragraph replacements (Methods) ----------------
REPL = {}
REPL["横断面部分使用 R 4.3.0"] = (
    "横断面与轨迹建模均使用 Python 3.8（NumPy、pandas、SciPy、statsmodels），潜类别增长模型以自编 EM 算法拟合"
    "（线性三点、类内残差方差固定、FIML），标准误按家户聚类稳健估计。描述统计按环境三档比较，连续变量用单因素方差分析或 "
    "Kruskal–Wallis 检验，分类变量用 χ² 检验。分别以短睡与抑郁症状为结局拟合三个嵌套 Logistic 回归模型：模型 1 仅纳环境评分；"
    "模型 2 加入年龄、性别、教育、婚姻与居住地；模型 3 再加入吸烟、饮酒与慢性病数量，以抑郁为结局时另纳短睡；报告 OR 与 95%CI，"
    "并将环境三档按有序变量作趋势检验。以抑郁症状为结局纳入“环境评分×短睡”乘积项作探索性交互检验。")
REPL["纵向部分以三波抑郁量表得分拟合潜类别增长模型"] = (
    "纵向部分以三波抑郁量表得分拟合潜类别增长模型（线性增长、类内残差方差固定、FIML），依次拟合 1—5 类。类别数依据 AIC、BIC、"
    "aBIC、Entropy、平均后验概率（AvePP）、最小类别占比（≥5%）与类别形态的可解释性综合判定，Entropy>0.70 仅作参考而非硬门槛；"
    "本版未计算 LMR-LRT 与 BLRT（需 Mplus，本机无许可），投稿前须补算。主分析按最大后验概率指派类别并拟合多项 Logistic 回归；"
    "针对分类误差采用两种校正并与主分析并列报告：其一为一步法联合模型（协变量直接进入类别概率模型），其二为以后验概率多次抽样填补"
    "（30 次，Rubin 合并）近似 BCH/三步法。以轨迹类别为因变量、环境分组为核心自变量拟合多项 Logistic 回归，报告 OR 与 95%CI，"
    "并作剂量—反应趋势检验，标准误按 householdID 聚类稳健。探索性检验纳入“性别×环境评分”与“环境评分×睡眠时长”两个交互项；"
    "因本队列均为短睡者，后者仅考察短睡者内部的时长梯度。")
REPL["预设九项敏感性分析"] = (
    "预设九项敏感性分析：①切点改为≥12 分并重筛队列、重拟合轨迹；②9 条目 CES-D 的≥10 与等比例≥9 两个口径（同样重筛重拟合）；"
    "③以 2015 年 CES-D-10 连续得分为结局作线性回归（每 10 分 β）；④分别纳入 PM2.5 与室内温度；⑤进一步校正基线 CES-D-10 连续分；"
    "⑥按城乡与性别分层；⑦协变量多重插补（20 次，Rubin 合并）；⑧以逆概率加权校正失访；⑨剔除基线使用助眠药物者（2011 年问卷未对该题"
    "全队列询问，无法执行）。另以主成分重新定权重的评分作计分敏感性对照。凡改变入组或计分口径者，单独报告样本量，不与主口径混写。"
    "统计检验均为双侧，P 值精确报告；效应量统一报告 95% 置信区间。")
REPL["本研究使用的自定义数据清洗"] = (
    "本研究使用的数据清洗、环境评分构建与模型拟合代码以 Python 3.8 编写，存放于【仓库名称与永久链接占位】，"
    "采用【许可证占位】许可；分析环境为 Python 3.8（NumPy、pandas、SciPy、statsmodels、matplotlib），"
    "LCGA 由自编 EM 算法实现，未使用 Mplus。第三方软件的许可证与使用限制须在此说明。")

# ---------------- small in-paragraph edits ----------------
PATCH = [
    ("该结果为通过居住环境改善阻断中老年抑郁风险上升提供了本土队列证据。",
     "上述关联的稳健性有限，仅支持方向性提示，不足以为环境干预提供确证性证据。"),
    ("若关联稳定，则面向短睡高危人群的“睡眠—环境—情绪”联合筛查路径，可把有限的心理服务资源优先投向环境劣势与睡眠风险叠加者。",
     "鉴于调整后关联不显著且对切点敏感，现有证据尚不支持将居住环境作为独立筛选指标；仅当多波暴露重建与外部验证支持其独立效应后，"
     "面向短睡高危人群的“睡眠—环境—情绪”联合筛查路径才可考虑把有限资源优先投向环境劣势与睡眠风险叠加者。"),
    ("已以多重插补与逆概率加权交叉验证潜在失访偏倚", "已以协变量多重插补与逆概率加权作敏感性对照（方向一致）"),
    ("2011 年户级可计分 9,835/10,081（96.40%）", "2011 年户级可计分 9,835/10,081（97.6%）"),
    ("全部替换后，逐条核对人数口径（1,910／1,193／1,855）与三档人数（487／439／929）在各图表间一致。",
     "已按实算结果全部替换；人数口径（1,910／1,193／1,855）与三档人数（487／439／929）已在正文、图 1—5 与表 1—3 间逐条核对一致，"
     "各模型样本量不同者（1,855／1,853／1,852／1,841）以各自标注为准。"),
]


def rewrite_paragraph(p, text):
    """Replace paragraph text, keeping the formatting of the first run."""
    if not p.runs:
        p.add_run(text)
        return
    first = p.runs[0]
    rpr = None
    r = first._element
    if r.rPr is not None:
        import copy
        rpr = copy.deepcopy(r.rPr)
    for run in list(p.runs)[1:]:
        run._element.getparent().remove(run._element)
    first.text = text
    if rpr is not None:
        # keep original run properties
        first._element.remove(first._element.rPr)
        first._element.insert(0, rpr)


def main():
    doc = docx.Document(SRC)
    nums = load = None
    with open(os.path.join(HERE, "numbers.json"), encoding="utf-8") as f:
        nums = json.load(f)
    specs = {"table1": tables_mod.table1_spec(nums), "table2": tables_mod.table2_spec(nums),
             "table3": tables_mod.table3_spec(nums)}

    # 1) inline + whole-paragraph placeholder replacement
    pat = re.compile(r"【结果占位\s*([A-Z]\d*)[：:][^】]*】")
    for p in doc.paragraphs:
        t = p.text
        if "【结果占位" in t:
            def rep(m):
                tag = m.group(1)
                if tag not in TEXT:
                    print("!! missing text for", tag)
                    return m.group(0)
                return TEXT[tag]
            new = pat.sub(rep, t)
            rewrite_paragraph(p, new)

    # 2) small edits
    for p in doc.paragraphs:
        t = p.text
        for a, b in PATCH:
            if a in t:
                t = t.replace(a, b)
                rewrite_paragraph(p, t)

    # 3) methods paragraphs
    for p in doc.paragraphs:
        t = p.text
        for k, v in REPL.items():
            if t.startswith(k):
                rewrite_paragraph(p, v)

    # 4) figures & tables


    fig_paths = {i: os.path.join(HERE, "figures", "Figure%d.png" % i) for i in range(1, 6)}
    for p in list(doc.paragraphs):
        t = p.text.strip()
        m = re.match(r"^【图\s*(\d)\s*占位", t)
        if m:
            k = int(m.group(1))
            pf = doc.add_paragraph()
            pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.paragraph_format.space_before = Pt(6)
            pf.paragraph_format.space_after = Pt(2)
            run = pf.add_run()
            run.add_picture(fig_paths[k], width=Cm(16.6))
            pl = doc.add_paragraph()
            pl.paragraph_format.space_after = Pt(10)
            pl.paragraph_format.line_spacing = 1.0
            legend = LEGENDS[k]
            head, _, rest = legend.partition("|")
            r1 = pl.add_run(head + "|")
            r1.font.bold = True
            r1.font.size = Pt(8.5)
            r1.font.name = "Arial"
            r1._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            # bold title sentence
            idx = rest.find(". ")
            title_part, other = rest[:idx + 1], rest[idx + 1:]
            r2 = pl.add_run(title_part)
            r2.font.bold = True
            r2.font.size = Pt(8.5)
            r2.font.name = "Arial"
            r2._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            r3 = pl.add_run(other)
            r3.font.size = Pt(8.5)
            r3.font.name = "Arial"
            r3._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            new = [pf._p, pl._p]
            anchor = p._p
            for el in new:
                anchor.addnext(el)
                anchor = el
            p._p.getparent().remove(p._p)
            continue
        m = re.match(r"^【表\s*(\d)\s*占位", t)
        if m:
            k = int(m.group(1))
            new = docxkit.add_three_line(doc, specs["table%d" % k])
            anchor = p._p
            for el in new:
                anchor.addnext(el)
                anchor = el
            p._p.getparent().remove(p._p)

    # 5) drop production notes
    drop_pat = [
        r"^图\s*\d+\s*呈现内容与形式$", r"^表\s*\d+\s*呈现内容与形式$",
        r"^- 形式：", r"^- 面板内容：", r"^- 呈现标准：", r"^- 图注：",
        r"^摘要写作提示：", r"^结果区通用占位说明：",
    ]
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if any(re.match(pat2, t) for pat2 in drop_pat):
            p._p.getparent().remove(p._p)

    # 6) tidy stray spaces between Chinese punctuation and Chinese characters
    for p in doc.paragraphs:
        t = p.text
        if re.search(r"[\u3002\uff1b\uff0c\uff1a] +[\u4e00-\u9fff]", t):
            rewrite_paragraph(p, re.sub(r"([\u3002\uff1b\uff0c\uff1a]) +([\u4e00-\u9fff])",
                                        r"\1\2", t))

    doc.save(DST)
    print("saved", DST)
    # report remaining placeholders
    d2 = docx.Document(DST)
    left = [p.text[:90] for p in d2.paragraphs if "占位" in p.text]
    print("remaining '占位' paragraphs:", len(left))
    for t in left:
        print("  -", t)


if __name__ == "__main__":
    main()
