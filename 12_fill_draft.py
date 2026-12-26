# -*- coding: utf-8 -*-
"""Build the 1225 revision of the Nature Communications Chinese draft (subset of the
manuscript) from the original placeholder draft:

  * whole-paragraph rewrites (abstract, Introduction, Discussion, Methods)
  * remaining result placeholders (I1, R1-R15) filled from the analysis outputs
  * Tables 1-3 and Figures 1-5 inserted, with alt text for every figure
  * in-text numeric citations inserted as superscripts; reference list renumbered
    by first appearance and verified entries only
  * internal working appendices removed
"""
import copy
import os
import re
import sys
import json
import docx
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
SRC = os.path.join(BASE, "NatureCommunications论文中文底稿.docx")
DST = os.path.join(BASE, "NatureCommunications论文中文底稿_1226K4主模型修订版.docx")
sys.path.insert(0, HERE)
import docxkit            # noqa: E402
import importlib.util

spec = importlib.util.spec_from_file_location("tables_mod", os.path.join(HERE, "11_tables.py"))
tables_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tables_mod)

# ==========================================================================
# Whole-paragraph replacements.  Keys are paragraph prefixes; value None
# deletes the paragraph.  Text may contain {{n}} citation markers, where n
# is the ORIGINAL reference number (renumbering is done at the end).
# ==========================================================================

ABSTRACT = (
    "中老年人睡眠问题与抑郁症状的关联已获广泛证实，但不利居住环境是否与短睡高危人群的抑郁症状转化轨迹相关，"
    "尚缺乏前瞻队列证据。本研究利用中国健康与养老追踪调查（CHARLS）2011、2013 与 2015 年三波数据，"
    "以做饭燃料、饮用水与建筑结构三项家户指标构建百分制居住环境质量评分，在基线短睡（每晚不足 6 小时）"
    "且抑郁筛查未达阈值的 1,910 名中老年人中，以自由比例（free mixing proportions）线性潜类别增长模型识别抑郁症状转化轨迹，"
    "并检验基线环境质量与轨迹归属的关联。模型估计四类轨迹：中低起点下降类 43.7%、极低起点缓慢下降类 8.9%、"
    "较高起点上升类 35.3% 与较高起点快速上升类 12.1%（按最大后验概率指派分别为 999、146、596、169 人）；"
    "以中低起点下降类为参照，较高起点快速上升类模型预测 CES-D-10 由 6.26 升至 17.09，"
    "在 2015 年可观测的该指派类参与者中 92.3%（131/142）达到 10 分阈值。与居住环境质量最差组相比，"
    "最好组归入较高起点快速上升类的未调整比值比为 0.58（95% CI 0.39–0.85，P=0.005）；校正人口学变量与健康行为后"
    "减弱且不显著（OR 0.87，95% CI 0.56–1.35，P=0.531；趋势检验 P=0.531），连续评分每升高 10 分的调整 OR 为 0.95"
    "（95% CI 0.89–1.02，P=0.166）。环境评分与性别、睡眠时长的交互均未检出（似然比检验 P=0.941 与 0.719）；"
    "十二项敏感性分析（含以自由比例 K=4 模型重拟合的三项切点队列）调整后 OR 为 0.46–1.11，均不显著；"
    "第⑨项因 2011 年未对全队列询问助眠药物使用而无法执行。上述结果表明，基线居住环境质量与短睡中老年人快速上升的"
    "抑郁症状轨迹之间的关联在未调整时为保护方向，校正后减弱且不显著，多数敏感性分析方向一致但均不显著，"
    "尚不足以单独作为分级预防的筛选依据，需经多波暴露重建与外部验证后再评估其政策价值。"
)

INTRO1 = (
    "全球人口老龄化持续加速，带病生存与心理健康问题日益突出，家庭照护压力与社会经济成本不断攀升。"
    "中国老龄化规模更大、进程更快，截至 2025 年末 60 岁及以上人口已达 3.23 亿。抑郁症状在中老年人群中负担沉重{{21}}，"
    "并与睡眠障碍、认知衰退、自杀风险及全因死亡风险升高相关，也与心血管—肾脏—代谢综合征的进展相关{{26}}。"
    "鉴于抑郁症状的病因复杂且临床表现常在晚期才显形，"
    "识别可干预的上游因素、阻断症状由风险状态向临床显著水平转化，成为公共卫生优先事项。"
)

INTRO2 = (
    "睡眠是极具吸引力的上游靶点。睡眠特征与多种生物学衰老时钟相关{{8}}；系统综述与前瞻队列研究表明，"
    "存在睡眠困扰的中老年人抑郁发生风险显著升高{{4}}，且这一关联难以用反向因果解释{{5}}；睡眠与情绪在日常水平"
    "呈双向关联{{6}}，失眠与抑郁症状的共病亦受心理社会与文化因素修饰{{23}}。机制研究提示睡眠障碍可通过"
    "下丘脑—垂体—肾上腺轴持续激活、炎症水平升高与类淋巴清除效率下降等途径损害情绪调节{{7}}。然而，同为短睡者，"
    "后续是否出现抑郁症状及症状严重程度存在明显差异；睡眠时长与生活方式、共病对抑郁症状的交互效应{{18}}提示，"
    "高危只意味着群体层面的概率升高，个体转化轨迹的异质性要求进一步识别促进或缓冲这一风险转化的外部条件。"
    "单一时点的量表得分仅反映筛查当时的症状水平，无法区分持续低分者与随访期内上升者。因此，以重复测量刻画轨迹、"
    "再检验暴露与轨迹归属的关系，是识别“需要干预的上升亚群”的关键方法。"
)

INTRO3 = (
    "居住环境是中老年人停留时间最长、且可通过政策与家庭改造加以改善的背景性暴露。既有中国研究已发现住房物理环境"
    "与居住安排同老年抑郁症状相关{{9}}，但多为横断面、单一暴露、一般人群设计，无法回答环境是否与短睡高危人群的"
    "抑郁转化轨迹相关。将燃料、饮水、住房等多维指标合成为累积评分已有方法学先例，但既往评分多用于肌少症等躯体结局{{10}}，"
    "尚未迁移到心理结局与高危人群的转化过程。理论上，生命历程的累积暴露观、外暴露组共识对“个体实际经历”的强调{{12}}，"
    "以及环境健康韧性框架中保护性效应修饰的概念{{11}}，均提示家户层面的基础居住条件可作为长期累积暴露的代理锚点，"
    "并在高危窗口中检验其效应。"
)

INTRO4 = (
    "在本研究中，我们利用 CHARLS 2011—2015 年三波数据{{17}}，在基线短睡且无显著抑郁症状的队列中刻画抑郁症状转化轨迹，"
    "并检验基线居住环境质量与轨迹归属的关联。在 1,910 名基线短睡且无显著抑郁症状的中老年人中，自由比例潜类别增长模型估计出"
    "四类轨迹（模型估计份额：中低起点下降 43.7%、极低起点缓慢下降 8.9%、较高起点上升 35.3%、较高起点快速上升 12.1%）；"
    "以中低起点下降类为参照，较高起点快速上升类在 2015 年可观测的该指派类参与者中 92.3%（131/142）达到 10 分阈值。"
    "与居住环境质量最差组相比，最好组归入较高起点快速上升类的未调整 OR 为 0.58（95% CI 0.39–0.85），"
    "校正人口学与健康行为后为 0.87（0.56–1.35，P=0.531），连续评分每 10 分的调整 OR 为 0.95（0.89–1.02，P=0.166）；"
    "环境与性别、睡眠时长的交互均未检出（似然比检验 P=0.941 与 0.719）；十二项敏感性分析（含以自由比例 K=4 模型"
    "重拟合的三项切点队列）调整后 OR 为 0.46–1.11，均不显著；第⑨项因 2011 年未对全队列询问助眠药物使用而无法执行。"
)

DISC1 = (
    "本研究在基线短睡且无显著抑郁症状的中老年队列中，以三波重复测量刻画抑郁症状转化轨迹，并检验基线居住环境质量"
    "与轨迹归属的关联。四类自由比例潜类别增长模型在 1,910 名参与者中估计出四类轨迹（模型估计份额）：中低起点下降类 43.7%"
    "（按最大后验概率指派 999 人，占 52.3%），预测 CES-D-10 由 5.41 缓降至 4.18；极低起点缓慢下降类 8.9%（146 人，7.6%），"
    "预测由 2.40 降至 1.69，两期预测均在阈值以下；较高起点上升类 35.3%（596 人，31.2%），预测由 6.10 升至 9.68，"
    "2015 年该指派类可观测者中 56.0%（270/482）已达 10 分阈值；较高起点快速上升类 12.1%（169 人，8.8%），其模型预测 "
    "CES-D-10 由 6.26 升至 17.09，2013 年该指派类可观测者中 72.1%（106/147）、2015 年 92.3%（131/142）达到 10 分阈值。"
    "与最差组相比，基线居住环境质量最好组归入较高起点快速上升类的未调整 OR 为 0.58（95% CI 0.39–0.85），校正人口学与健康行为后减弱至 "
    "0.87（0.56–1.35，P=0.531），连续评分每升高 10 分的调整 OR 为 0.95（0.89–1.02，P=0.166）；其余类别对参照类的对比"
    "均不显著（较高起点上升类调整 OR 1.05，95% CI 0.79–1.38；极低起点缓慢下降类 1.19，0.72–1.96）。"
    "与同一数据中的横断面结果（环境评分每 10 分与抑郁症状检出 OR 0.90）相比，纵向关联在粗模型中方向一致但校正后不显著，"
    "提示横断面估计可能因暴露与结局同期测量而偏高，也可能混入社会经济地位与城乡差异的残余混杂；"
    "这并不否定居住环境与情绪健康的关联，而是提示在以轨迹为结局、且已校正教育与城乡后，其独立贡献有限。"
)

DISC2 = (
    "若环境劣势与上升轨迹的关联得到支持，其解释需谨慎。本研究以家户燃料、饮水与建筑结构三项等权评分作为长期累积暴露"
    "的代理锚点，更接近外暴露组共识所称的“特定外暴露组”{{12}}，即个体实际经历的居住条件，而非地区平均污染浓度{{20}}。"
    "既有机制研究提示，不利居住条件可能通过氧化应激、慢性炎症、下丘脑—垂体—肾上腺轴激活、躯体共病加重与户外活动受限"
    "等路径削弱情绪调节储备；睡眠问题可能在这一链条中同时作为环境效应的靶点与抑郁转化的前驱信号。然而本研究未测量炎症、"
    "激素或神经影像指标，也未纳入绿地可达性与社会连接等保护性维度，因而不能对上述路径作机制检验。交互检验未检出环境评分"
    "与性别（似然比检验 P=0.941）、与睡眠时长（P=0.719）的交互，提示在本样本中环境劣势并未特异性地放大女性或更短睡眠者的风险；"
    "但交互检验的功效受样本量限制（1,852 人、较高起点快速上升类约 167 例），阴性结果只能判为“本次未检出”，不足以断定"
    "不存在异质性；性别分层中男性（OR 0.94，95% CI 0.84–1.04）与女性（0.97，0.89–1.06）连续评分均不显著，"
    "亦未见一个亚组显著而另一个不显著的格局。"
)

DISC3 = (
    "实践层面，做饭燃料清洁化、饮水安全工程与住房稳固性改善均为可操作的公共政策靶点{{13}}。鉴于调整后关联不显著"
    "且在不同敏感性分析间效应量不稳定，现有证据尚不支持将居住环境作为独立筛选指标；仅当多波暴露重建与外部验证支持其"
    "独立效应后，面向短睡高危人群的“睡眠—环境—情绪”联合筛查路径才可考虑把有限资源优先投向环境劣势与睡眠风险叠加者。"
    "需要强调的是，本研究为观察性关联，且基线环境评分与含基线在内的轨迹同期测量，不构成“暴露先于结局”的时序证据；"
    "结论应表述为“与抑郁症状上升轨迹相关”，不写成“导致临床抑郁发病”。"
)

DISC4 = (
    "本研究有若干局限。第一，环境评分仅在基线测量一次，搬家、燃料替换或房屋结构变化无法记录，不能刻画暴露动态与敏感窗口。"
    "第二，三项指标等权合成，虽算法公开、可逐步验算，却无法反映维度相对权重与维度间交互，也未覆盖居住舒适度与主观环境体验。"
    "第三，短睡由单条目自评时长界定{{25}}，时长充足不等于睡眠质量良好，且抑郁筛查量表中的睡眠条目与暴露存在语义重叠，"
    "残余准则污染不能完全排除；已以剔除该条目的九条目口径作敏感性对照。第四，基线排除抑郁并控制基线连续得分，"
    "仅能切断基线时点的回溯路径，每 2—4 年一次的测量无法捕捉睡眠与情绪的日间双向循环{{6}}。第五，交互检验的统计效力"
    "受样本量限制（1,852 人、较高起点快速上升类约 167 例），阴性结果只能判为本次未检出。第六，队列仅保留随访可测者，"
    "已以协变量多重插补与逆概率加权作敏感性对照（方向一致）。第七，童年逆境与生命历程应激暴露在数据中无相应测量{{14}}，"
    "未能纳入模型。第八，四类轨迹的分类分离度有限（Entropy 0.556，平均后验概率 0.727，各类平均后验概率 0.70–0.82，"
    "最小类占 8.9%），后验指派本身包含不确定性；虽以一步法联合模型与后验概率抽样填补（100 次）作近似校正，"
    "类别归属仍应视为近似刻画，需在独立样本中验证类别结构。此外，五类解的最小类仅 3.7%（n=69）且自助抽样中出现大量局部极大警告，"
    "四类选择虽获 K=4 对 K=3 的正式似然比检验支持，但并非所有拟合指标一致最优（BIC 在 5 类最低、Entropy 在 5 类最高），"
    "类别数的最终确定依赖稳定性与可识别性的综合判断。"
)

DISC5 = (
    "未来研究可接入 CHARLS 后续波次的环境信息重建暴露轨迹，以交叉滞后或自然实验设计检验时序与因果，并在暴露或结局存在"
    "缺失时采用相应的因果推断方法{{19}}，同时以主成分分析、贝叶斯核机器回归等方法处理维度权重与混合暴露。结合可穿戴设备"
    "与多组学指标，则有望把“环境—睡眠—情绪”的关联推进到机制层面。"
)

D3P = (
    "本研究与团队其他在审稿件在数据来源、研究人群与研究问题上均不同：本稿使用 CHARLS 2011—2015 年中老年队列，"
    "考察居住环境质量与短睡者抑郁症状转化的关联；其他三项在审稿件均使用大学生样本，分别关注睡眠与心理危机的群体特征、"
    "干预路径与技术手段。四者在抽样框架、暴露与结局的操作定义上无重叠，不构成重复发表。按 Nature Communications "
    "双重发表政策，投稿时已在 cover letter 中披露相关在审稿件并附副本。"
)

M_DESIGN = (
    "本研究采用横断面与前瞻队列联合设计。数据来自中国健康与养老追踪调查（CHARLS）2011 年全国基线及其 2013、2015 年"
    "两轮随访{{17}}。CHARLS 覆盖 28 个省（自治区、直辖市）的 150 个县级单位，采用按人口规模成比例的多阶段分层概率抽样，"
    "基线受访者 17,596 人，对象为 45 岁及以上中老年人。CHARLS 项目经北京大学伦理委员会批准，所有受访者签署知情同意；"
    "本研究使用公开去标识化数据，不新增人体受试者干预、不接触可识别个人信息，并按所在学校与学院要求办理伦理审查豁免或备案。"
)

M_POP = (
    "源人群为 2011 年基线全部受访者 17,596 人（S0）。高危队列的定义为：基线（2011 年）平均每晚睡眠时长"
    "在 (0, 14] 小时内且 <6 小时（短睡），同时 10 条目 CES-D-10 十条目齐备且总分 <10 分（未达抑郁筛查阈值）。睡眠时长缺失或"
    "超出 (0, 14] 小时者、CES-D-10 未齐备者无法判定入组条件，按以下顺序逐层排除：S0→S1 排除睡眠时长缺失或超出 (0, 14] 小时者"
    " 1,525 人，余 16,071 人；S1→S2 排除 CES-D-10 十条目未齐备者 893 人，余 15,178 人；S2→S3 排除非短睡或基线 CES-D-10≥10 分者"
    " 13,268 人，得高危队列 S3 1,910 人。三步均以前一层存活者为分母逐层相减：17,596−1,525=16,071，16,071−893=15,178，"
    "15,178−13,268=1,910。随访可测者：2013 年 1,460 人（S4）、2015 年 1,405 人（S5），两轮均齐备 1,193 人（S6，62.5%）。"
    "S6 的 1,193 人仅为三轮齐备的描述性完整案例样本，不是潜类别增长模型的入选条件；模型以全信息最大似然（FIML）使用"
    "全部 1,910 名至少有一波结局者，不要求三轮齐备。环境评分及其协变量模型的样本按各模型变量齐备性确定：居住环境评分可得"
    " 1,855 人（环境差 487、中 439、好 929）；轨迹多项 Logistic 模型 1 为 1,855 人，模型 2 为 1,853 人，模型 3 及额外纳入"
    "焦虑代理的模型为 1,852 与 1,841 人。"
)

M_SCORE2 = (
    "三项须齐备方计分，得分范围 0—100，分值越高表示环境越好；按≤33.33 为差、33.34—66.66 为中、≥66.67 为好分档"
    "（分值以 1/12 为步长，33.33 归差、66.67 归好）。2011 年户级可计分 9,835/10,081（97.6%）；高危队列中三档人数为"
    " 487／439／929。厕所类型因未有效记录类型且缺失率 17%—82% 未纳入；冬季供暖因与研究设计中的处理变量同源且 2015 年"
    "缺失 88.20% 未纳入；室内温度感受因跨期相关系数仅 0.03 未纳入。PM2.5 为按城市匹配的外部栅格数据，性质不同，单列为"
    "敏感性指标。主成分分析重新定权重的评分作为敏感性对照。"
)

M_SLEEP = (
    "短睡。以平均每晚睡眠时长（da049）条目界定，有效取值范围（0, 14] 小时，<6 小时编码为短睡{{25}}。未采用主观睡眠困难"
    "自评，以降低与抑郁量表睡眠条目共享“主观睡眠感受”方法因子导致的同源偏差。短睡为操作性行为指标，不构成临床失眠障碍诊断。"
)

M_DEP = (
    "抑郁症状。采用 10 条目流调中心抑郁量表中文版（10 个条目各 0—3 分，其中两题反向计分，总分 0—30 分）{{1,3,24}}，"
    "≥10 分定义为存在临床显著抑郁症状{{2}}；Cronbach α=0.81。主分析采用该标准口径；预设敏感性口径包括剔除睡眠条目的"
    " 9 条目版（0—27 分，取 ≥10 分与 ≥9 分两个切点）、10 条目≥12 分以及连续得分。切点变化会改变入组条件，须重新筛选队列"
    "并重算样本量后重跑模型。"
)

M_STAT1 = (
    "横断面与轨迹建模均使用 Python 3.8（NumPy 1.24.4、pandas 2.0.3、SciPy 1.10.1、statsmodels 0.14.1），潜类别增长模型"
    "以自编 EM 算法拟合（线性三点、类内残差方差固定、FIML），标准误按家户聚类稳健估计。描述统计按环境三档比较，连续变量用"
    "单因素方差分析或 Kruskal–Wallis 检验，分类变量用 χ² 检验。横断面部分分别以短睡与抑郁症状为结局拟合嵌套 Logistic 回归："
    "模型 1 仅纳环境评分；模型 2 加入年龄、性别、教育、婚姻与居住地；模型 3 再加入现在吸烟、过去一年饮酒与慢性病数量。"
    "以短睡为结局时模型 3 不含短睡自身；以抑郁症状为结局时，模型 3 为人口学与健康行为（不含短睡），模型 3b 在模型 3 基础上"
    "再加短睡，两者在表与图中分别标注。环境评分同时以连续（每 10 分）与分档两种形式进入模型；分档模型以环境好组为参照，"
    "报告差组、中档组相对好组的 OR；并将三档按差→中→好编码为有序变量（0、1、2）作趋势检验。以抑郁症状为结局纳入"
    "“环境评分×短睡”乘积项作探索性交互检验。"
)

M_STAT2 = (
    "纵向部分以 2011、2013、2015 年三波 CES-D-10 得分（t=0、2、4）拟合自由比例线性潜类别增长模型：类内截距与斜率固定"
    "（LCGA）、类内残差方差跨时点相等且允许类间不同（within-class, time-invariant residual variances that were allowed "
    "to differ across classes）、类间残差协方差为 0、混合比例自由估计（每个类别一个截距），以全信息最大似然（FIML）处理缺失；"
    "依次拟合 1—5 类。正式模型选择在 Mplus 8.3 中完成（TYPE=MIXTURE；ESTIMATOR=MLR；STARTS=1,000 200，K=1 为 500 100；"
    "TECH11 与 TECH14 提供 VLMR、校正 LMR 与 BLRT；LRTSTARTS=0 0 100 20，K=2 为 0 0 40 8；BLRT 自助抽样 K=2–4 为 1,000 次、"
    "K=5 为 2,000 次）；同时以独立编写的 Python 自由比例 EM 算法复核（每个 K 使用多起点，参数、对数似然与最大后验指派一致，"
    "|ΔLL|≤0.0004）。类别数依据信息准则、VLMR/校正 LMR/BLRT、Entropy、AvePP、最小类别占比与类别形态的可解释性综合判定，"
    "不要求所有指标一致最优。最终采用 4 类解并冻结为主模型：参照类为中低起点下降类（class 1，份额最大），"
    "主要对比为较高起点快速上升类（class 4）对参照类；其余类别对参照类的对比完整保存于 Source Data。"
    "类别归属以最大后验概率指派，并报告各类 Entropy、AvePP、后验概率≥0.8 的比例及 2013、2015 年阈值跨越比例。"
    "分类误差处理另作两种并与主分析并列报告：其一为一步法联合模型（协变量与自由类别截距直接进入类别概率模型，"
    "以经验证的 Python 实现拟合）。该模型在纳入焦虑代理时，类别概率方程中焦虑条目对极低起点类与参照类形成准完全分离"
    "（Hessian 51/51 为正但最小特征值仅约 2.3×10⁻⁸；趋势与连续评分设定各有一个非正特征值），Mplus 8.3 的一步法联合拟合亦未收敛至"
    "稳定的非退化解（随机起点出现空类或仅含 3 人的边界类），故一步法结果仅作探索性数值估计，其标准误与置信区间仅作诊断参考，"
    "不用于推断；其二为以后验概率 100 次随机抽样填补（随机种子 20261223，Rubin 规则合并）的近似分类误差"
    "校正——该法仅基于后验概率填补，不是 BCH 或 ML3 的正式实现，也未额外传播分类不确定性。以类别为因变量、环境分组为核心"
    "自变量拟合多项 Logistic 回归（参照结局为 class 1，参照暴露为环境差组），同时报告连续评分（每 10 分）与有序趋势"
    "（差→中→好 0/1/2），标准误按 householdID 聚类稳健。探索性交互检验纳入“性别×环境评分”与“环境评分×睡眠时长”"
    "两个乘积项（似然比检验 df=3）；因本队列均为短睡者，后者仅考察短睡者内部的时长梯度。"
)

M_STAT3 = (
    "敏感性分析。全部预设敏感性分析均围绕 K=4 主模型重做：①切点改为 CES-D-10≥12 分并重筛队列、以自由比例 K=4 多起点"
    "重拟合轨迹；②9 条目 CES-D（0—27 分）的 ≥10 与 ≥9 两个口径（同一预设条目下的两个敏感性估计，同样重筛并重拟合）；"
    "④分别纳入 PM2.5 与室内温度；⑤进一步校正基线 CES-D-10 连续分；⑥按城乡与性别分层；⑦协变量多重插补（20 次，"
    "Rubin 规则合并）；⑧以逆概率加权校正失访。①—③采用 30 组随机起点分别拟合 4 类轨迹（随机种子 20261241–20261243），"
    "记录收敛、最佳对数似然命中次数与最小类份额；④—⑧沿用 K=4 主模型的后验指派。第③项原计划为连续得分轨迹模型，未完成，"
    "改以 2015 年 CES-D-10 连续得分为结局的线性回归作为事后补充分析，在结果与图 5b 中均标注为非预设、不属九项之一；"
    "第⑨项剔除基线使用助眠药物者——2011 年问卷未对该题向全队列询问（仅 87 人被问及且无人报告服药），无法执行。"
    "另以主成分重新定权重的评分作计分敏感性对照，并报告近似分类误差校正的估计。凡改变入组或计分口径者单独报告样本量，"
    "不与主口径混写。统计检验均为双侧，P 值精确报告；效应量统一报告 95% 置信区间。"
)

ACK = (
    "The authors thank the China Health and Retirement Longitudinal Study (CHARLS) team at Peking University for collecting "
    "and providing the data. The authors are solely responsible for the data analysis and interpretation."
)

CONTRIB = (
    "H.Z. and C.L. designed the study. H.Z. performed data cleaning, variable calibration, statistical modelling and drafted "
    "the manuscript. C.L. supervised the study and revised the manuscript. Both authors reviewed and approved the final version."
)

COMPETING = "The author(s) declare no competing interests."

ETHICS = (
    "本研究使用 CHARLS 公开去标识化数据，不新增人体受试者干预；伦理豁免或备案手续在论文提交前补齐并在文中注明。"
    "观察性研究按 STROBE 清单逐项核对，填写 Nature Communications 要求的 Reporting Summary，并完成行为与社会科学研究"
    "设计模块。研究未预注册；预设敏感性分析第③项未能按原计划以连续得分轨迹模型完成，改以事后（post hoc）连续结局回归"
    "替代；第⑨项因 2011 年未对全队列询问而无法执行；两项均已在方法、结果与图 5b 中说明，其余敏感性分析均按 K=4 "
    "自由比例模型重做并在正文报告。"
)

DATA_AVAIL = (
    "CHARLS 数据可通过北京大学中国健康与养老追踪调查项目（https://charls.pku.edu.cn）注册并签署数据使用协议后公开申请获取；"
    "本研究使用 2011、2013、2015 年三波数据。因数据使用协议不允许再分发个体层记录，本研究生成的个体层分析文件不放入公共仓库，"
    "可用随附代码仓库（https://github.com/chenlinwnu/charls-housing-depression-trajectories，见 Code Availability）中的队列与"
    "环境评分构建脚本及 01_build_master.py，从原始 CHARLS 文件完整重建。支持全部图表结论的聚合数据随论文以 Source Data 文件提供，"
    "包括 Table 1–3 Source Data 与 Figure 1–5 Source Data（按图的面板分工作表，含结局、比较方向、模型、样本量、估计值、"
    "95% CI 与 P 值），并见仓库中的聚合结果（results_*.json、numbers.json）。"
)

CODE_AVAIL = (
    "本研究使用的数据清洗、环境评分构建与模型拟合代码以 Python 3.8 编写，存放于公开仓库 "
    "https://github.com/chenlinwnu/charls-housing-depression-trajectories（MIT 许可，见 LICENSE）；与修订稿对应的"
    "代码版本为 v1.2.1 标签。分析环境为 Python 3.8.8（NumPy 1.24.4、pandas 2.0.3、SciPy 1.10.1、statsmodels 0.14.1、"
    "matplotlib 3.7.5）；自由比例线性 LCGA 由自编 EM 算法实现，模型选择与 LMR-LRT/BLRT 在 Mplus 8.3（TYPE=MIXTURE，"
    "ESTIMATOR=MLR，TECH11/TECH14）中完成，并与 Python 实现交叉核对（|ΔLL|≤0.0004，最大后验指派一致）。该版本可复现"
    "队列与环境评分构建、横断面 Logistic、K=1—5 LCGA 拟合与模型选择、K=4 主模型后验概率、多项 Logistic、一步法联合模型"
    "与近似分类误差校正、交互检验、全部敏感性分析及全部图表与 Source Data。论文接收后归档至 Zenodo 取得 DOI。"
)

CORR = "Correspondence and requests for materials should be addressed to C.L."

FULL = [
    ("建议英文题名", None),
    ("作者占位：韩祚君", "韩祚君¹，陈莉¹,*"),
    ("单位占位：¹ 西北师范大学", "¹ 西北师范大学心理学院，甘肃省行为与心理健康重点实验室，心理健康教育服务中心，兰州，中国"),
    ("通讯作者：陈莉（邮箱占位", "通讯作者：陈莉"),
    ("中老年人睡眠问题与抑郁症状的关联已获广泛证实", ABSTRACT),
    ("全球人口老龄化持续加速", INTRO1),
    ("睡眠是极具吸引力的上游靶点", INTRO2),
    ("居住环境是中老年人停留时间最长", INTRO3),
    ("本研究在基线短睡且无显著抑郁症状的中老年队列中，以三波重复测量", DISC1),
    ("在本研究中，我们利用 CHARLS 2011—2015 年三波数据", INTRO4),
    ("若环境劣势与上升轨迹的关联得到支持", DISC2),
    ("实践层面，做饭燃料清洁化", DISC3),
    ("本研究有若干局限。", DISC4),
    ("未来研究可接入 CHARLS", DISC5),
    ("【结果占位 D3", D3P),
    ("本研究采用横断面与前瞻队列联合设计", M_DESIGN),
    ("源人群为 2011 年基线全部受访者", M_POP),
    ("三项须齐备方计分", M_SCORE2),
    ("短睡。以平均每晚睡眠时长条目界定", M_SLEEP),
    ("抑郁症状。采用 10 条目流调中心抑郁量表中文版", M_DEP),
    ("横断面部分使用 R 4.3.0", M_STAT1),
    ("纵向部分以三波抑郁量表得分拟合潜类别增长模型", M_STAT2),
    ("预设九项敏感性分析", M_STAT3),
    ("【参考文献须按 Nature Communications 数字上标格式", None),
    ("【占位：感谢 CHARLS 团队提供数据", ACK),
    ("【占位：按 Nature Communications 要求逐人写明", CONTRIB),
    ("The author(s) declare no competing interests.", COMPETING),
    ("【占位：写明基金名称", None),
    ("Correspondence and requests for materials should be addressed to", CORR),
    ("本研究使用 CHARLS 公开去标识化数据", ETHICS),
    ("CHARLS 数据可通过北京大学", DATA_AVAIL),
    ("本研究使用的自定义数据清洗", CODE_AVAIL),
]

# paragraphs removed by exact text (internal working sections)
DELETE_EXACT = {"Funding"}

# ==========================================================================
# Result placeholders still resolved by tag (I1, R1-R15)
# ==========================================================================
TEXT = {}

TEXT["I1"] = INTRO4

TEXT["R1"] = (
    "源人群为 2011 年基线受访者 17,596 人（S0）。按 S0→S1→S2→S3 顺序筛选：S0→S1 排除睡眠时长缺失或超出（0, 14] 小时者"
    " 1,525 人，余 16,071 人；S1→S2 排除抑郁量表十条目未齐备者 893 人，余 15,178 人；S2→S3 排除非短睡或基线 CES-D-10≥10 分者"
    " 13,268 人，得高危队列 1,910 人（17,596−1,525=16,071，16,071−893=15,178，15,178−13,268=1,910）。随访可测：2013 年"
    " 1,460 人（76.4%）、2015 年 1,405 人（73.6%），两轮齐备 1,193 人（62.5%），为描述性完整案例样本。潜类别增长模型以 FIML"
    " 纳入全部 1,910 人，不要求三轮齐备；居住环境评分及协变量模型 1,855 人（环境差 487、中 439、好 929），其中模型 1 为"
    " 1,855 人、模型 2 为 1,853 人、模型 3 为 1,852 人，另纳焦虑代理者 1,841 人（图 1）。")

TEXT["R2"] = (
    "表 1 显示基线三档在年龄、教育、吸烟、饮酒与城乡分布上存在差异：环境差组较环境好组年龄高 1.6 岁"
    "（61.3±10.0 对 59.7±9.8 岁，单因素方差分析 P=0.011），小学及以下教育比例高 23.5 个百分点（80.7% 对 57.2%，χ² 检验 P<0.001），"
    "城镇社区比例低 47.7 个百分点（14.8% 对 62.5%，P<0.001），现在吸烟（44.4% 对 38.0%，P=0.013）"
    "与过去一年饮酒（29.6% 对 25.4%，P=0.011）比例更高；性别（48.7% 对 51.5%，P=0.288）、"
    "有配偶（85.0% 对 87.2%，P=0.373）与慢性病数量（1.28±1.29 对 1.34±1.33，P=0.565）无显著差异；"
    "基线 CES-D-10 得分（5.39±2.66 对 5.18±2.69，P=0.084）与睡眠时长（4.2±1.0 对 4.4±0.9 小时，P<0.001）亦见表 1。")

TEXT["R3"] = (
    "横断面中，环境差、中、好三档短睡检出率分别为 35.4%（1,509/4,265）、32.8%（1,217/3,708）与 26.4%（1,833/6,931）。"
    "以连续评分每升高 10 分计，模型 1（未调整）OR 0.935（95% CI 0.919–0.950，P<0.001，n=14,904）、"
    "模型 2（加人口学）0.963（0.945–0.981，P<0.001，n=14,874）、模型 3（再加健康行为）0.972（0.954–0.990，P=0.002，n=14,872）。"
    "模型 3 的分档估计以环境好组为参照：与好组相比，差组短睡的 OR 为 1.170（1.031–1.327，P=0.015），中档组为 1.127"
    "（1.010–1.258，P=0.033），即环境越差短睡的可能性越高；将三档按差→中→好编码为有序变量，每升高一档的 OR 为 0.924"
    "（0.868–0.984，P=0.014）（图 2a）。")

TEXT["R4"] = (
    "以抑郁症状（CES-D-10≥10）为结局，三档检出率为 47.9%（2,071/4,325）、42.6%（1,583/3,717）与 27.2%（1,856/6,814）。"
    "每升高 10 分的 OR 由模型 1 的 0.869（0.854–0.884，P<0.001，n=14,856）依次变为模型 2 的 0.895（0.877–0.913，P<0.001，n=14,819）"
    "与模型 3 的 0.903（0.885–0.921，P<0.001，n=14,817）；模型 3 进一步纳入短睡后（模型 3b）为 0.901（0.883–0.920，P<0.001，n=14,094），"
    "效应量几无变化（0.903 对 0.901）。模型 3 的分档结果以环境好组为参照：与好组相比，差组抑郁症状的 OR 为 1.871"
    "（1.627–2.151，P<0.001），中档组为 1.646（1.448–1.872，P<0.001）；按差→中→好的有序趋势 OR 为 0.730（0.681–0.782，"
    "P<0.001）（图 2b）。")

TEXT["R5"] = (
    "在以抑郁症状为结局的模型 3 中加入“环境评分×短睡”乘积项，乘积项 OR 1.001（95% CI 0.972–1.030，P=0.962），"
    "似然比检验 χ²=0.003（df=1），P=0.958，未检出交互。按短睡状态分层，短睡者环境评分每 10 分 OR 0.899（0.874–0.925，P<0.001，n=4,284），"
    "非短睡者 0.902（0.881–0.924，P<0.001，n=9,810），两者几乎相同。点估计方向与量级保留，但交互未达统计学显著。")

TEXT["R6"] = (
    "1—5 类自由比例模型的拟合指标见表 2。AIC 与 aBIC 随类别数增加持续下降并在 5 类最低（26,174.5 与 26,219.7），"
    "BIC 在 4 类后趋平（3 类 26,329.5、4 类 26,285.8、5 类 26,280.1，5 类仅低 5.7）；Entropy 在 2 类最高（0.587），"
    "5 类为 0.625、4 类为 0.556；AvePP 由 2 类的 0.874 降至 4 类的 0.727、5 类的 0.738。正式似然比检验在 Mplus 8.3 中完成："
    "2 类对 1 类、3 类对 2 类的 VLMR、校正 LMR 与 BLRT 均 P<0.001；4 类对 3 类的 VLMR P=0.007、校正 LMR P=0.008、"
    "BLRT P<0.001（1,000 次自助抽样中 979 次有效、21 次未收敛），支持 4 类优于 3 类。5 类对 4 类的 BLRT 呈名义显著"
    "（P=0.008；2,000 次中 1,973 次有效、27 次未收敛），但 VLMR 与校正 LMR 均不显著（P=0.723 与 0.726），"
    "且自助抽样中出现局部极大警告的比例高达 56.4%（1,113/1,973），最小类仅占 3.7%（n=69），模型不稳定；"
    "4 类解最小类为 8.9%（n=146），各类均有实质规模。综合信息准则、4 类对 3 类的似然比检验、类别规模与稳定性，"
    "主模型冻结为 4 类；需说明并非所有指标一致支持 4 类（BIC 在 5 类最低、Entropy 在 5 类与 2 类高于 4 类），"
    "4 类的确定是稳定性与可识别性综合判断的结果。"
)

TEXT["R7"] = (
    "最终 4 类模型的参数见表 2 与图 3（时间负荷为 0、2、4 年，斜率均为每年变化）：中低起点下降类（class 1，模型份额 43.7%，指派 999 人）"
    "截距 5.41（SE 0.15），斜率 −0.309/年（SE 0.059，P<0.001），2011/2013/2015 年预测均值 5.41、4.80、4.18；极低起点缓慢下降类"
    "（class 2，8.9%，146 人）截距 2.40（0.21），斜率 −0.176/年（SE 0.081，P=0.029），预测均值 2.40、2.04、1.69；"
    "较高起点上升类（class 3，35.3%，596 人）截距 6.10（0.12），斜率 0.895/年（SE 0.128，P<0.001），预测均值 6.10、7.89、9.68；"
    "较高起点快速上升类（class 4，12.1%，169 人）截距 6.26（0.20），斜率 2.709/年（SE 0.397，P<0.001），预测均值 6.26、11.67、17.09。"
    "对应的实测均值依次为 5.30/4.98/3.97、2.16/1.87/1.25、5.84/9.32/9.91 与 6.02/13.65/18.10，与预测一致；"
    "类别命名依据上述最终预测均值、实测均值与阈值跨越比例确定，未沿用前期 3 类解的类别名称。2013 年较高起点上升类与"
    "较高起点快速上升类分别有 46.6%（224/481）与 72.1%（106/147）达到 10 分阈值，2015 年分别升至 56.0%（270/482）与"
    " 92.3%（131/142）；中低起点下降类与极低起点缓慢下降类 2015 年均为 0%（0/655 与 0/126）。分类质量方面，4 类解 "
    "Entropy 为 0.556，总体平均后验概率 0.727，各类平均后验概率分别为 0.71、0.70、0.74 与 0.82，"
    "后验概率≥0.8 的比例分别为 36.4%、26.7%、46.6% 与 57.4%。"
)

TEXT["R8"] = (
    "分类误差校正后结论不变。在同一分析样本（n=1,852）中，按最大后验概率指派的四类占比为 52.1%、7.8%、31.2%、9.0%；"
    "以后验概率多次抽样填补（100 次随机抽样，随机种子 20261223，Rubin 规则合并）校正后为 43.6%、9.0%、35.2%、12.2%，"
    "与模型估计的类别份额（43.7%/8.9%/35.3%/12.1%）接近。该处理为近似分类误差校正：仅利用后验概率作多重填补，"
    "不是 BCH 或 ML3 的正式实现，也未把分类不确定性完整传播至方差。校正后环境好对差归入较高起点快速上升类的 OR 为 "
    "0.894（0.560–1.427，P=0.639）；一步法联合模型（协变量及自由类别截距进入类别概率模型，n=1,841）为 0.915（0.437–1.917，P=0.813），"
    "但该模型在类别概率方程纳入焦虑代理后出现准完全分离（Hessian 虽 51/51 为正，最小特征值约 2.3×10⁻⁸），仅为探索性数值估计，"
    "其置信区间仅作诊断参考（表 3、图 4b）。"
)

TEXT["R9"] = (
    "以中低起点下降类为参照、环境差组为暴露参照的多项 Logistic 主对比结果见表 3 与图 4。未调整模型（模型 1，n=1,855）中，"
    "环境好组归入较高起点快速上升类的 OR 为 0.578（95% CI 0.394–0.848，P=0.005），中档 0.755（0.482–1.182，P=0.219）；"
    "模型 2（n=1,853）为 0.845（0.546–1.309，P=0.451）与 0.877（0.554–1.390，P=0.578）；"
    "模型 3（n=1,852）为 0.868（0.558–1.351，P=0.531）与 0.878（0.551–1.398，P=0.583）；再纳入焦虑代理（n=1,841）为 "
    "0.881（0.563–1.378，P=0.579）。其他类别对参照类的对比均不显著：模型 3 中环境好组归入较高起点上升类的 OR 为 "
    "1.048（0.794–1.383，P=0.740）、中档 1.073（0.792–1.453，P=0.651）；归入极低起点缓慢下降类分别为 1.189"
    "（0.720–1.963，P=0.499）与 1.222（0.711–2.101，P=0.468）（完整对比见 Source Data）。可见粗关联主要反映环境差组"
    "较高的年龄与较低的教育构成，校正后明显减弱且不显著。"
)

TEXT["R10"] = (
    "将环境评分作为连续变量，每升高 10 分归入较高起点快速上升类的 OR 在模型 1 为 0.900（0.853–0.951，P<0.001），"
    "模型 2 为 0.952（0.891–1.017，P=0.143），模型 3 为 0.954（0.893–1.020，P=0.166）；以三档为有序变量的趋势检验相应为"
    "模型 1 OR 0.759（0.626–0.920，P=0.005）、模型 2 0.919（0.737–1.146，P=0.452）、模型 3 0.931（0.745–1.164，P=0.531）。"
    "粗模型中每 10 分与每档的趋势均达显著，校正人口学与健康行为后效应量向无效值收缩且不显著。"
)

TEXT["R11"] = (
    "按后验概率多次抽样填补校正分类误差后，环境好对差的 OR 为 0.894（0.560–1.427，P=0.639），点估计向无效值方向移动、"
    "置信区间加宽；一步法联合模型为 0.915（0.437–1.917，P=0.813），但协方差近奇异（最小 Hessian 特征值约 2.3×10⁻⁸），"
    "属探索性数值估计，区间仅作诊断参考。两种校正与主分析（0.868，0.558–1.351，P=0.531）方向一致、均不显著，"
    "说明调整后“不显著”的结论并非由分类误差造成；同时也提示分档点估计不稳定，只能作为方向性证据，不足以支持精确的效应量解读。"
)

TEXT["R12"] = (
    "按基线环境三档描述 2011—2015 年 CES-D-10 均值：环境差组由 5.39 升至 7.58 再至 7.78（2013 年实测 370 人、2015 年 357 人），"
    "中档由 5.50 至 6.92 再至 7.25（358、356 人），好档由 5.18 至 6.70 再至 6.85（697、655 人）；"
    "2015 年达到 10 分的比例分别为 34.5%、27.2% 与 26.3%。上述结果仅为描述，不作统计推断；"
    "由于基线时点同时用于暴露评定与轨迹起点，不能据此类均值倒推时序先后或累积效应。")

TEXT["R13"] = (
    "探索性交互检验显示，“环境评分×性别”乘积项 OR 1.011（0.900–1.136，P=0.855），似然比检验 χ²=0.397（df=3），P=0.941，"
    "未检出交互。按性别分层（每 10 分，模型 3 协变量，n=1,852），男性 OR 0.938（0.842–1.044，P=0.242，n=931），"
    "女性 0.969（0.888–1.057，P=0.481，n=921）；两者均不显著，未见“一个亚组显著、另一个不显著”的格局（图 5a）。"
)

TEXT["R14"] = (
    "本队列均为短睡者，仅能考察短睡内部的时长梯度。以中心化的睡眠时长（均值 4.31 小时，s.d. 0.93）与环境评分构建乘积项，"
    "乘积项 OR 0.976（95% CI 0.922–1.033，P=0.398），似然比检验 χ²=1.344（df=3），P=0.719。点估计提示睡眠每多 1 小时，"
    "环境评分每 10 分的 OR 再乘 0.98，但未达统计学显著，不能据此断言睡眠时长具有缓冲作用（图 5a）。"
)

TEXT["R15"] = (
    "敏感性分析见图 5b。全部预设敏感性分析均以 K=4 自由比例模型重做。①切点改为 CES-D-10≥12 并重筛队列（n=2,379，"
    "环境评分可得 2,314，纳入模型 2,308），以 30 组起点重拟合 4 类轨迹（30 组均达同一最佳对数似然，最小类份额 8.9%）后，"
    "环境好对差归入较高起点快速上升类的 OR 为 0.686（0.417–1.130，P=0.139）。②9 条目口径：≥10（n=2,378，模型 2,309，"
    "30/30 起点收敛，最小类 11.0%）OR 0.705（0.469–1.060，P=0.093）；≥9（n=2,120，模型 2,057，28/30 起点达最佳，"
    "最小类 9.3%）OR 0.696（0.458–1.057，P=0.089）；9 条目 ≥9 队列为 9 条目 ≥10 队列的完全子集（2,120/2,120），"
    "两者不能视为相互独立的重复证据。④纳入 PM2.5 后 OR 0.868（0.558–1.351，P=0.531，n=1,852）；纳入室内温度后 "
    "0.886（0.569–1.380，P=0.593，n=1,849）。⑤再校正基线 CES-D-10 连续分后 0.869（0.557–1.357，P=0.537，n=1,852）。"
    "⑥分层：农村 1.112（0.681–1.813，P=0.672，n=1,057）、城镇 0.460（0.182–1.164，P=0.101，n=795）、"
    "男性 0.894（0.458–1.744，P=0.742，n=931）、女性 0.881（0.484–1.603，P=0.678，n=921）。⑦协变量多重插补（20 次，"
    "Rubin 规则合并）0.867（0.557–1.350，P=0.528，n=1,855）。⑧逆概率加权（两波齐备应答率 62.9%，权重均值 1.66）"
    "0.881（0.567–1.368，P=0.572，n=1,852）。第③项事后连续结局分析：2015 年 CES-D-10 连续得分每 10 分 β 在模型 1 为"
    " −0.192（SE 0.055，−0.299 至 −0.085，P<0.001，n=1,368），模型 3 为 −0.086（SE 0.061，−0.205 至 0.033，P=0.156，n=1,366）；"
    "该分析仅为 2015 年单时点回归，不刻画轨迹，不与 OR 型结果合并。另以主成分重新定权重（三指标载荷 0.62/0.56/0.55，"
    "第一主成分解释 49.4% 方差）的连续评分每 10 分 OR 0.945（0.880–1.016，P=0.124，n=1,852），属计分敏感性对照，单独列报。"
    "综合看：十二项 OR 型敏感性分析中十一个点估计小于 1（仅农村分层 1.11），调整后 OR 范围 0.46–1.11，方向与主分析大体一致，"
    "但均未达统计学显著（P=0.089–0.742）；第③项改做事后连续结局分析，第⑨项无法执行。稳健性因此仅限方向层面，"
    "效应量对切点、子群与计分方式均不稳定，且不能排除分层分析样本量有限带来的抽样波动。"
)

# ==========================================================================
# Figure legends
# ==========================================================================
LEGENDS = {
    1: ("Fig. 1 | Study design and participant flow in the CHARLS 2011\u20132015 cohort. "
        "a, Measurement timeline of the three waves: the residential environmental quality score (cooking fuel, tap water and "
        "building structure), sleep duration and the CES-D-10 were assessed at baseline (2011); depressive symptoms were "
        "reassessed at the 2013 and 2015 follow-ups. b, Sequential screening (S0\u2192S1\u2192S2\u2192S3) and analytic samples. "
        "Of 17,596 baseline respondents (S0), 1,525 were excluded at S0\u2192S1 because sleep duration was missing or outside "
        "(0, 14] h (16,071 remained); 893 were excluded at S1\u2192S2 because the CES-D-10 was incomplete (10 items required; "
        "15,178 remained); and 13,268 were excluded at S2\u2192S3 because they did not sleep <6 h or already scored \u226510 on "
        "the CES-D-10 at baseline, leaving the high-risk cohort of 1,910 (S3). Each exclusion count is taken within the preceding "
        "step (17,596 \u2212 1,525 = 16,071; 16,071 \u2212 893 = 15,178; 15,178 \u2212 13,268 = 1,910). Follow-up: 1,460 "
        "reassessed in 2013 (S4), 1,405 in 2015 (S5) and 1,193 at both follow-ups (S6; a descriptive complete-case sample, not an "
        "inclusion requirement for the trajectory model). Latent-class growth models used all 1,910 participants through "
        "full-information maximum likelihood (FIML); models including the environmental score used the 1,855 participants with "
        "a score available (poor 487, middle 439, good 929). CHARLS, China Health and Retirement Longitudinal Study; CES-D-10, "
        "10-item Center for Epidemiologic Studies Depression Scale."),
    2: ("Fig. 2 | Cross-sectional associations of residential environmental quality with short sleep and depressive symptoms. "
        "a, b, Odds ratios (ORs) with 95% confidence intervals (CIs) per 10-point increase in the environmental quality score "
        "(Models 1\u20133), for categorical exposure (Model 3; reference = good: poor versus good and middle versus good) and for "
        "the ordinal trend across strata (poor \u2192 middle \u2192 good); b additionally shows Model 3b, which adds short sleep as "
        "a covariate. Model 1 is unadjusted; Model 2 adds age, sex, education, marital status and urban/rural residence; Model 3 "
        "further adds current smoking, alcohol use and chronic disease count. Light-grey squares denote the unadjusted model, blue "
        "squares the adjusted models and blue diamonds the ordinal trend term; horizontal lines are 95% CIs and the dashed vertical "
        "line marks OR = 1. For the categorical rows, ORs above 1 indicate higher odds in the middle or poor stratum than in the "
        "good (reference) stratum. Sample sizes are given in the row labels and crude prevalence of each outcome by environmental "
        "stratum below each panel. The inset in b reports the exploratory product term between the environmental score and short "
        "sleep (OR 1.001, 95% CI 0.972\u20131.030; likelihood-ratio \u03c7\u00b2(1) = 0.003, P = 0.958)."),
    3: ("Fig. 3 | Latent-class growth trajectories of depressive symptoms over three waves (n = 1,910; K = 4 free-proportion model). "
        "a, Model-implied CES-D-10 trajectories (means with 95% confidence bands) for the four-class solution; percentages are "
        "model-estimated class shares: moderate-decreasing (blue, 43.7%), very-low slowly decreasing (grey-blue, 8.9%), high-rising "
        "(orange, 35.3%) and high-steep rising (vermillion, 12.1%). The dashed horizontal line marks the clinical screening threshold "
        "of 10 points. b, Individual observed trajectories (random subsample of up to 240 participants per class, thin lines) with the "
        "model-implied trajectories overlaid (bold lines); 450 and 505 participants missed the 2013 and 2015 assessments, respectively, "
        "and were retained through FIML. c, Distribution (box plots) of the posterior probability of the assigned class; boxes show the "
        "median and interquartile range, whiskers extend to 1.5 times the interquartile range, and diamonds mark the average posterior "
        "probability (0.71, 0.70, 0.74 and 0.82; overall 0.73). Classes were labelled from their final estimated intercepts, slopes and "
        "predicted means: moderate-decreasing (intercept 5.41, slope \u22120.309 per year), very-low slowly decreasing (2.40, "
        "\u22120.176 per year), high-rising (6.10, 0.895 per year) and high-steep rising (6.26, 2.709 per year); temporal loadings "
        "were 0, 2 and 4 years, so slopes are annual changes."),

    4: ("Fig. 4 | Association of residential environmental quality with trajectory-class membership (K = 4). "
        "a, Composition of the four trajectory classes (%) within each baseline environmental stratum (poor n = 487, middle n = 439, good "
        "n = 929), based on modal posterior assignment. b, Odds ratios (95% CI) for membership in the high-steep rising class (class 4) "
        "versus the moderate-decreasing reference class (class 1) from multinomial logistic regression, with the poor stratum as the "
        "reference exposure. Model 1 is unadjusted; Model 2 adds demographic covariates and Model 3 health behaviours (Table 3). Rows "
        "labelled middle versus poor, trend per grade and per 10 points summarise the dose\u2013response information. Two alternative "
        "estimators address classification error of the latent classes: a one-step joint latent-class growth model with covariates and a "
        "free class intercept in the class-probability model, reported as an exploratory numerical estimate because its covariance was "
        "near-singular (smallest Hessian eigenvalue \u22482.3\u00d710\u207b\u2078; its interval is diagnostic only), and an approximate "
        "classification-error correction based on "
        "posterior-probability multiple imputation (100 random draws, seed 20261223, Rubin's rules). Contrasts for the other two classes "
        "versus class 1 are given in the Source Data and supplement. Standard errors are cluster-robust by household; the dashed line "
        "marks OR = 1."),

    5: ("Fig. 5 | Exploratory interactions and sensitivity analyses (K = 4). "
        "a, Product terms (OR, 95% CI) for the interaction of the environmental score with sex and with sleep duration (centred at "
        "the cohort mean of 4.3 h) in the high-steep rising versus moderate-decreasing contrast, with likelihood-ratio test P values "
        "(df = 3), and sex-stratified estimates per 10 points of the environmental score. b, Odds ratios (95% CI) for the high-steep "
        "rising class in the main analysis and in twelve completed sensitivity analyses, each labelled with its analytic sample size: "
        "S1 CES-D-10 \u226512 cut-off with a re-screened cohort and trajectories refitted with the free-proportion K = 4 model; S2 and "
        "S3 9-item CES-D \u226510 and \u22659 (refitted K = 4); S4a and S4b additional adjustment for PM2.5 and for indoor temperature; "
        "S5 additional adjustment for baseline CES-D-10; S6 strata by urban/rural residence and sex; S7 multiple imputation of covariates "
        "(20 imputations, Rubin's rules); S8 inverse-probability weighting for loss to follow-up. The originally pre-specified continuous "
        "trajectory analysis (item 3) was not completed and was replaced by a post hoc linear regression of CES-D-10 at 2015 (\u03b2 "
        "per 10 points), reported below the panel and not one of the nine pre-specified analyses; item S9, exclusion of sleep-aid "
        "users, was not estimable because CHARLS 2011 did not ask this question of the full cohort. The dashed line marks OR = 1."),

}

ALT = {
    1: "Figure 1. Study design and participant flow. (a) Measurement timeline across the 2011, 2013 and 2015 CHARLS waves. "
       "(b) Sequential screening from 17,596 baseline respondents to the high-risk cohort of 1,910 short sleepers without "
       "baseline depressive symptoms, with exclusions of 1,525, 893 and 13,268 at successive steps, follow-up counts "
       "(1,460 in 2013, 1,405 in 2015, 1,193 at both), and analytic samples for the trajectory models (n = 1,910, FIML) and "
       "the environmental-score models (n = 1,855; poor 487, middle 439, good 929).",
    2: "Figure 2. Cross-sectional associations of residential environmental quality with short sleep (a) and depressive "
       "symptoms (b): forest plots of odds ratios with 95% confidence intervals per 10-point increase in the environmental "
       "score (Models 1-3), for categorical exposure with the good stratum as reference (poor versus good; middle versus "
       "good; Model 3; Model 3b adds short sleep in b), and for the ordinal trend from poor to middle to good.",
    3: "Figure 3. Latent-class growth trajectories of CES-D-10 scores over 2011, 2013 and 2015 (n = 1,910; K = 4 free-proportion "
       "model): modelled trajectories of the four classes with model-estimated shares (a), individual observed trajectories (b), and "
       "posterior probabilities of the assigned class (c).",

    4: "Figure 4. Residential environmental quality and trajectory-class membership: composition of the four trajectory classes "
       "within each environmental stratum (a) and odds ratios from multinomial logistic regression for the high-steep rising "
       "versus moderate-decreasing class by environmental exposure (b).",

    5: "Figure 5. Exploratory interactions of the environmental score with sex and sleep duration (a) and sensitivity "
       "analyses for the high-steep rising class, including the twelve completed sensitivity analyses (three cut-point cohorts "
       "refitted with the K = 4 model), the post hoc continuous-outcome analysis replacing item 3, and item 9 (not estimable) (b).",

}

# ==========================================================================
# References (only entries verified against Crossref; original numbering kept
# here as keys, renumbered by first appearance in the final document)
# ==========================================================================
REFS = {
    1: "Andresen, E. M., Malmgren, J. A., Carter, W. B. & Patrick, D. L. Screening for depression in well older adults: "
       "evaluation of a short form of the CES-D. Am. J. Prev. Med. 10, 77\u201384 (1994).",
    2: "Cheng, S.-T. & Chan, A. C. M. The Center for Epidemiologic Studies Depression Scale in older Chinese: thresholds for "
       "long and short forms. Int. J. Geriatr. Psychiatry 20, 465\u2013470 (2005).",
    3: "Mohebbi, M. et al. Psychometric properties of a short form of the Center for Epidemiologic Studies Depression "
       "(CES-D-10) scale for screening depressive symptoms in healthy community dwelling older adults. Gen. Hosp. Psychiatry "
       "51, 118\u2013125 (2018).",
    4: "Hill Almeida, L. M. et al. Disrupted sleep and risk of depression in later life: a prospective cohort study with "
       "extended follow up and a systematic review and meta-analysis. J. Affect. Disord. 309, 314\u2013323 (2022).",
    5: "Riemann, D. & Voderholzer, U. Primary insomnia: a risk factor to develop depression? J. Affect. Disord. 76, "
       "255\u2013259 (2003).",
    6: "Bourke, M. et al. Sleep well, feel well and vice versa? A meta-analysis of daily bidirectional within-person "
       "associations between sleep and affect. Sleep Med. Rev. 86, 102232 (2026).",
    7: "Bailes, S. M. et al. The aging human brain exhibits reduced hemodynamic and cerebrospinal fluid flow waves during "
       "sleep. Nat. Aging 6, 2780\u20132795 (2026).",
    8: "MULTI Consortium et al. Sleep chart of biological ageing clocks in middle and late life. Nature "
       "https://doi.org/10.1038/s41586-026-10524-5 (2026).",
    9: "Fang, M., Chen, J., Guo, L. & Ma, X. Gender differences in geriatric depressive symptoms in rural China: the role of "
       "physical housing environments and living arrangements. Int. J. Environ. Res. Public Health 16, 774 (2019).",
    10: "Huang, L. et al. Impact of living environmental quality on sarcopenia in middle-aged and older adults: evidence from "
        "cross-sectional and cohort analyses. J. Nutr. Health Aging 30, 100911 (2026).",
    11: "Ji, J. S. et al. Environmental health resilience and exposure reduction for healthy aging and longevity. Nat. Aging "
        "6, 2349\u20132366 (2026).",
    12: "Lee, J. et al. Understanding the exposome across the life course to promote healthy aging: consensus recommendations "
        "from the Gateway Exposome Coordinating Center. Nat. Aging 6, 2379\u20132392 (2026).",
    13: "Wang, C. et al. Rethinking the urban physical environment for century-long lives: from age-friendly to "
        "longevity-ready cities. Nat. Aging 1, 1088\u20131095 (2021).",
    14: "Li, J. et al. Life-course stress exposure and cognitive decline in middle-aged and older Chinese adults: the role of "
        "sex differences and educational protection. Soc. Sci. Med. 405, 119577 (2026).",
    17: "Zhao, Y., Hu, Y., Smith, J. P., Strauss, J. & Yang, G. Cohort profile: the China Health and Retirement Longitudinal "
        "Study (CHARLS). Int. J. Epidemiol. 43, 61\u201368 (2014).",
    18: "Ju, C., Huang, C., Liu, X. & Liu, J. Interactive effect of sleep duration, lifestyle factors and comorbidity on "
        "depressive symptoms: insights from the China health and retirement longitudinal study. J. Affect. Disord. 379, "
        "900\u2013912 (2025).",
    19: "Landsiedel, K. E. et al. Causal inference with missing exposures and missing outcomes. Am. J. Epidemiol. kwag281 "
        "(2026).",
    20: "Hajat, A., Hsia, C. & O'Neil, M. S. Socioeconomic disparities and air pollution exposure: a global review. Curr. "
        "Environ. Health Rep. 2, 440\u2013450 (2015).",
    21: "Gao, X. et al. Prevalence of depression and anxiety symptoms and the influencing factors among older adults aged 60 "
        "years and over \u2014 7 PLADs, China, 2024. China CDC Wkly. 7, 1603\u20131608 (2025).",
    23: "Chung, S. et al. Association between depressive symptoms and insomnia among Asian Americans: role of psychosocial and "
        "cultural factors. Sleep Epidemiol. 6, 100184 (2026).",
    24: "Irwin, M., Artin, K. H. & Oxman, M. N. Screening for depression in the older adult: criterion validity of the 10-item "
        "Center for Epidemiological Studies Depression Scale. Arch. Intern. Med. 159, 1701\u20131704 (1999).",
    25: "Hughes, J. M. et al. Single-item measures for detecting sleep problems in United States military veterans. J. Gen. "
        "Intern. Med. 33, 698\u2013704 (2018).",
    26: "Gao, Q. et al. Sex-specific associations between depression and cardiovascular\u2013kidney\u2013metabolic syndrome "
        "progression: a national cohort study. Eur. J. Prev. Cardiol. 33, 2455\u20132466 (2026).",
}


def set_text(p, text):
    """Replace paragraph text, keeping the formatting of the first run."""
    if not p.runs:
        p.add_run(text)
        return
    first = p.runs[0]
    rpr = None
    r = first._element
    if r.rPr is not None:
        rpr = copy.deepcopy(r.rPr)
    for run in list(p.runs)[1:]:
        run._element.getparent().remove(run._element)
    first.text = text
    if rpr is not None:
        first._element.remove(first._element.rPr)
        first._element.insert(0, rpr)


def delete_para(p):
    p._p.getparent().remove(p._p)


def main():
    doc = docx.Document(SRC)
    with open(os.path.join(HERE, "numbers.json"), encoding="utf-8") as f:
        nums = json.load(f)
    specs = {"table1": tables_mod.table1_spec(nums), "table2": tables_mod.table2_spec(nums),
             "table3": tables_mod.table3_spec(nums)}

    # 0) drop the internal working appendices (everything from the appendix heading onwards)
    kill = False
    for p in list(doc.paragraphs):
        if p.text.strip().startswith("附：图表制作统一规范"):
            kill = True
        if kill:
            delete_para(p)

    # 1) whole-paragraph rewrites / deletions
    used_full = set()
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if t in DELETE_EXACT:
            delete_para(p)
            continue
        for prefix, new in FULL:
            if t.startswith(prefix):
                used_full.add(prefix)
                if new is None:
                    delete_para(p)
                else:
                    set_text(p, new)
                break
    missing = [k for k, v in FULL if k not in used_full]
    if missing:
        print("!! FULL prefixes not matched:", missing)

    # 2) remaining placeholders (I1, R1-R15)
    pat = re.compile(r"【结果占位\s*([A-Z]\d*)[：:][^】]*】")

    def rep(m):
        tag = m.group(1)
        if tag not in TEXT:
            print("!! missing text for", tag)
            return m.group(0)
        return TEXT[tag]

    for p in doc.paragraphs:
        t = p.text
        if "【结果占位" in t:
            set_text(p, pat.sub(rep, t))

    # 3) figures and tables (with alt text)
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
            pic = run.add_picture(fig_paths[k], width=Cm(16.6))
            docPr = pic._inline.docPr
            docPr.set("descr", ALT[k])
            docPr.set("title", "Figure %d" % k)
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

    # 4) drop production notes
    drop_pat = [
        r"^图\s*\d+\s*呈现内容与形式$", r"^表\s*\d+\s*呈现内容与形式$",
        r"^- 形式：", r"^- 面板内容：", r"^- 呈现标准：", r"^- 图注：",
        r"^摘要写作提示：", r"^结果区通用占位说明：",
    ]
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if any(re.match(p2, t) for p2 in drop_pat):
            p._p.getparent().remove(p._p)

    # 5) citations: numbers by first appearance (document order)
    cit = re.compile(r"\{\{([0-9,\s]+)\}\}")
    mapping = {}
    order = []
    for p in doc.paragraphs:
        for m in cit.finditer(p.text):
            for key in m.group(1).replace(" ", "").split(","):
                if not key:
                    continue
                k = int(key)
                if k not in mapping:
                    mapping[k] = len(mapping) + 1
                    order.append(k)
    unknown = [k for k in mapping if k not in REFS]
    unused = [k for k in REFS if k not in mapping]
    if unknown:
        print("!! citation keys missing from REFS:", unknown)
    if unused:
        print("!! references never cited:", unused)
    print("first-appearance order (orig -> new):", mapping)

    # replace the reference list with the renumbered verified entries
    ps = doc.paragraphs
    ridx = None
    for i, p in enumerate(ps):
        if p.text.strip() == "References" and p.style is not None and p.style.name.startswith("Heading"):
            ridx = i
            break
    if ridx is None:
        raise RuntimeError("References heading not found")
    j = ridx + 1
    block = []
    while j < len(ps):
        st = ps[j].style.name if ps[j].style is not None else ""
        if st.startswith("Heading"):
            break
        block.append(ps[j])
        j += 1
    template = None
    for p in block:
        if re.match(r"^\d{1,2}\.\s", p.text.strip()):
            template = p
            break
    if template is None:
        template = block[-1]
    tpl_el = copy.deepcopy(template._p)
    for p in block:
        delete_para(p)
    anchor = ps[ridx]._p
    for new_num in range(1, len(order) + 1):
        orig = order[new_num - 1]
        el = copy.deepcopy(tpl_el)
        np = Paragraph(el, template._parent)
        txt = "%d. %s" % (new_num, REFS[orig])
        if np.runs:
            np.runs[0].text = txt
            for r in np.runs[1:]:
                r._element.getparent().remove(r._element)
        else:
            np.add_run(txt)
        np.paragraph_format.left_indent = Cm(0.6)
        np.paragraph_format.first_line_indent = Cm(-0.6)
        anchor.addnext(el)
        anchor = el

    # render citations as superscripts
    for p in doc.paragraphs:
        t = p.text
        if "{{" not in t:
            continue
        rpr = None
        if p.runs and p.runs[0]._element.rPr is not None:
            rpr = copy.deepcopy(p.runs[0]._element.rPr)
        for r in list(p.runs):
            r._element.getparent().remove(r._element)

        def add(txt, sup=False):
            run = p.add_run(txt)
            if rpr is not None:
                run._element.insert(0, copy.deepcopy(rpr))
            if sup:
                run.font.superscript = True

        pos = 0
        for m in cit.finditer(t):
            if m.start() > pos:
                add(t[pos:m.start()])
            keys = [int(x) for x in m.group(1).replace(" ", "").split(",") if x]
            nums_ = sorted(mapping[k] for k in keys)
            add(",".join(str(n) for n in nums_), sup=True)
            pos = m.end()
        if pos < len(t):
            add(t[pos:])

    # 6) tidy stray spaces between Chinese punctuation and Chinese characters
    for p in doc.paragraphs:
        t = p.text
        if "{{" in t:
            continue
        if re.search(r"[\u3002\uff1b\uff0c\uff1a] +[\u4e00-\u9fff]", t):
            set_text(p, re.sub(r"([\u3002\uff1b\uff0c\uff1a]) +([\u4e00-\u9fff])", r"\1\2", t))

    doc.save(DST)
    print("saved", DST)

    # checks
    d2 = docx.Document(DST)
    left = [p.text[:100] for p in d2.paragraphs if ("占位" in p.text or "【" in p.text or "{{" in p.text)]
    print("paragraphs still containing 占位 / 【 / {{ :", len(left))
    for t in left:
        print("  -", t)
    n_pics = len(d2.inline_shapes)
    print("inline pictures:", n_pics)
    for sh in d2.inline_shapes:
        print("  alt:", (sh._inline.docPr.get("descr") or "")[:70])


if __name__ == "__main__":
    main()
