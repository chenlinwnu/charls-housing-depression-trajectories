# -*- coding: utf-8 -*-
"""把环境指标核查结果写成 Excel（被 03_build_env_score.py 调用）。"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

NAVY, BLUE, GREY = "1F3B57", "2E6E9E", "F5F7F9"
THIN = Side(style="thin", color="C9D6DF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FH = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
FB = Font(name="微软雅黑", size=10)
FBD = Font(name="微软雅黑", size=10, bold=True)
FT = Font(name="微软雅黑", size=14, bold=True, color=NAVY)
FS = Font(name="微软雅黑", size=9, italic=True, color="5A6B7B")
FM = Font(name="Consolas", size=9)

OK_F, WARN_F, BAD_F = "E9F7EF", "FFF2CC", "FADBD8"
SEC = "DCE9F2"


def title(ws, text, sub, w):
    ws["A1"] = text
    ws["A1"].font = FT
    ws["A2"] = sub
    ws["A2"].font = FS
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=w)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=w)
    ws.row_dimensions[1].height = 26
    ws.row_dimensions[2].height = 20


def head(ws, r, cols, widths, set_w=True):
    for i, (c, w) in enumerate(zip(cols, widths), start=1):
        cell = ws.cell(row=r, column=i, value=c)
        cell.font = FH
        cell.fill = PatternFill("solid", fgColor=BLUE)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        if set_w:
            ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[r].height = 30


def put(ws, r, c, v, bold=False, center=False, wrap=True, fill=None, mono=False):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = FM if mono else (FBD if bold else FB)
    cell.border = BORDER
    cell.alignment = Alignment(horizontal="center" if center else "left",
                               vertical="center", wrap_text=wrap)
    if fill:
        cell.fill = PatternFill("solid", fgColor=fill)
    return cell


def band(ws, r, c1, c2, text, fill=SEC):
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=r, column=c)
        cell.fill = PatternFill("solid", fgColor=fill)
        cell.border = BORDER
    cell = ws.cell(row=r, column=c1, value=text)
    cell.font = FBD
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
    ws.row_dimensions[r].height = 24


def vmerge(ws, r1, r2, c, v, bold=False, center=True, fill=None):
    for r in range(r1, r2 + 1):
        cell = ws.cell(row=r, column=c)
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center" if center else "left",
                                   vertical="center", wrap_text=True)
        if fill:
            cell.fill = PatternFill("solid", fgColor=fill)
    cell = ws.cell(row=r1, column=c, value=v)
    cell.font = FBD if bold else FB
    if r2 > r1:
        ws.merge_cells(start_row=r1, start_column=c, end_row=r2, end_column=c)


def write_excel(stats, counts, h11, h13, coh_v, out_dir, IND, C3, C4):
    wb = Workbook()

    # ================================================== ① 指标对照表
    ws = wb.active
    ws.title = "① 指标对照表"
    title(ws, "研究一 · 环境支撑指标对照表（CHARLS 2011 基线）",
          "数据文件均位于 数据/2011/ 目录；取值保留原始编码，评分赋值 = 折算进综合评分的分值；"
          "占比以该指标有效回答户数为分母。", 11)
    head(ws, 4, ["指标", "数据文件", "变量名", "问卷题目（中／英）", "取值",
                 "原始标签", "中文含义", "户数", "占比", "评分赋值", "处理说明"],
         [15, 20, 8, 34, 6, 30, 14, 7, 7, 8, 34])

    r = 5
    for i, spec in enumerate(IND, start=1):
        cnt = counts[spec["key"]]
        valid = int(cnt.sum())
        total = int(len(h11))
        codes = [int(k) for k in cnt.index]
        r0 = r
        r_end = r + len(codes) + 1 - 1
        vmerge(ws, r0, r_end, 1, "指标%s　%s" % ("一二三四"[i - 1], spec["zh"]), bold=True)
        vmerge(ws, r0, r_end, 2, "housing_characteristics.dta")
        vmerge(ws, r0, r_end, 3, spec["var"], bold=True)
        vmerge(ws, r0, r_end, 4, "%s\n%s" % (spec["q"], spec["en"]), center=False)
        vmerge(ws, r0, r_end, 11, spec["note"], center=False)

        for code in codes:
            n = int(cnt[code])
            put(ws, r, 5, code, center=True)
            put(ws, r, 6, spec["eng"].get(code, ""), mono=True)
            put(ws, r, 7, spec["labels"].get(code, ""))
            put(ws, r, 8, n, center=True)
            put(ws, r, 9, n / valid, center=True).number_format = "0.0%"
            sc = spec["score"].get(code)
            cell = put(ws, r, 10, "—" if sc is None else sc, center=True)
            if sc is not None:
                cell.number_format = "0.00"
            ws.row_dimensions[r].height = 20
            r += 1

        miss = total - valid
        put(ws, r, 5, "缺失", center=True, fill=GREY)
        put(ws, r, 6, "—", center=True, fill=GREY)
        put(ws, r, 7, "未回答", fill=GREY)
        put(ws, r, 8, miss, center=True, fill=GREY)
        put(ws, r, 9, miss / total, center=True, fill=GREY).number_format = "0.0%"
        put(ws, r, 10, "—", center=True, fill=GREY)
        ws.row_dimensions[r].height = 20
        r += 1

    r += 1
    notes = [
        ("表内样本", "2011 年住房模块共 %d 户；2011 年健康模块 17,596 人，按 householdID 合并可匹配 17,454 人（99.2%%）。" % len(h11)),
        ("为什么是户级指标", "住房条件由全户共享，同一户内成员取值相同。高危队列 1,910 人分布在 %d 户，做推断时需按户聚类或至少报告户数。" % stats["coh_hh"]),
        ("i004 的取值说明", "2011 年编码 5（毡房，3 户）、6（铁皮，1 户）、8（帐篷，1 户）样本极少，与 4（木／竹／草）、7（窑洞）合并为「非正规结构」（合计 0 分）。"),
        ("i026 的取值说明", "2011 年仅 1–5 五档；2013 与 2015 年新增 6 = 不适用，跨期使用时须先置为缺失。"),
    ]
    for k, v in notes:
        put(ws, r, 1, k, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        put(ws, r, 3, v)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=11)
        ws.row_dimensions[r].height = 30
        r += 1

    # ================================================== ② 跨期变量对照
    ws = wb.create_sheet("② 跨期变量对照")
    title(ws, "四项指标在 2011–2015 各期问卷中的位置",
          "「一致」指变量名与取值编码均可直接沿用；2014 为生命历程居住史模块，性质不同，单独说明。", 7)
    head(ws, 4, ["指标", "2011", "2012", "2013", "2015", "2014（居住史）", "可比性判断"],
         [14, 24, 24, 24, 24, 26, 52])

    rows = [
        ("燃料", "i022\n7 类编码\n10,064 户有效", "i022\n编码相同\n1,392 户", "i022\n编码相同\n10,595 户",
         "i022\n编码相同\n12,047 户",
         "ac006s1–s4（是否用煤／电燃气／不用／不做饭）\n附 ac006_1、ac006_2（年份）",
         "2011/2012/2013/2015 四期完全可比，可直接做时变暴露。2014 为多选指示变量且标签集复用，只能判断“是否用煤”，不能还原为七分类，不并入。", OK_F),
        ("饮水", "i017\n有／无自来水\n10,065 户", "i017\n编码相同\n1,393 户", "i017\n10,606 户", "i017\n12,063 户",
         "ac029a（何年开始用自来水）+ ac029a_1（年份）\n另 ac029b/c 厕所、ac029d 通电",
         "四期可比。但四期都只问“是否通自来水”，没有水源类型（井水／河水／窖水／山泉），无法区分水质差异。2014 只有起始年份，是“何时改善”而非“当期状况”，可用来构造暴露时长。", WARN_F),
        ("建筑结构", "i004\n10 类\n10,060 户", "i004\n编码相同\n1,392 户", "i004\n编码相同\n10,563 户",
         "i004\n重新编码为 7 类\n12,026 户",
         "ac005a_1_–ac005a_12_（第 1–12 处住所的结构，7 类，与 2015 同源）\nac005b 是否改建及年份",
         "2011/2012/2013 三期完全可比。2015 换了一套编码（钢混与砖木合并、新增石结构），必须先桥接再比，见「③ 编码陷阱」。2014 记录的是历次住所而非当期住房，仅可用于累积暴露。", BAD_F),
        ("室温", "i026\n5 档主观感受\n10,047 户", "i026\n5 档\n1,337 户", "i026\n5 档＋6 不适用\n10,573 户",
         "i026\n5 档＋6 不适用\n12,014 户",
         "无对应条目",
         "四期问法相同，2013/2015 多一个“不适用”需置缺失。但这是单题主观温感，非实测温度，且跨期几乎不相关（见 ⑤），不适合作为稳定暴露。", WARN_F),
    ]
    r = 5
    for row in rows:
        for j, v in enumerate(row[:6], start=1):
            put(ws, r, j, v, center=(j == 1))
        put(ws, r, 7, row[6], fill=row[7])
        ws.row_dimensions[r].height = 78
        r += 1

    r += 1
    band(ws, r, 1, 7, "各期文件与样本量")
    r += 1
    head(ws, r, ["年份", "文件名", "所在目录", "户数", "含 ID 字段", "与 2011 家户键的匹配", "备注"],
         [14, 24, 24, 24, 24, 26, 52])
    r += 1
    meta = [
        ("2011", "housing_characteristics.dta", "数据/2011", "10,081", "否（仅 householdID）", "—", "主分析基线，9 位家户号"),
        ("2012", "Housing_Characteristics.dta", "数据/2012", "1,395", "否", "无交集", "Pilot 预调查，不进主分析"),
        ("2013", "Housing_Characteristics.dta", "数据/2013", "10,620", "是（ID）", "8,837 户（取家户号前 9 位）", "编码与 2011 相同，可用于信度检验"),
        ("2015", "Housing_Characteristics.dta", "数据/2015", "12,073", "是（ID）", "8,624 户（取前 9 位）", "i004 重编码；缺 i016、i001"),
        ("2014", "Residence.dta", "数据/2014", "20,654 人", "是（ID）", "按 ID 匹配", "居住史 935 变量，非当期住房"),
    ]
    for row in meta:
        for j, v in enumerate(row, start=1):
            put(ws, r, j, v, center=j in (1, 4))
        ws.row_dimensions[r].height = 32
        r += 1
    r += 1
    put(ws, r, 1, "家户键规则：2011 年 householdID 为 9 位；2013、2015 年为 10 位（末位为校验位，如 094004113 → 0940041130）。跨期一律取前 9 位，直接按原值 merge 会得到 0 条。", bold=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    ws.row_dimensions[r].height = 32

    # ================================================== ③ 编码陷阱
    ws = wb.create_sheet("③ 编码陷阱")
    title(ws, "跨期处理必须修正的六处编码问题",
          "按风险从高到低排列。前两项若不处理，会直接产生错误的分组。", 7)

    r = 4
    band(ws, r, 1, 7, "陷阱 1　2015 年建筑结构 i004 重新编码（必须桥接）")
    r += 1
    head(ws, r, ["2015 取值", "2015 标签", "2015 户数", "对应 2011 取值", "2011 标签", "折算等级", "说明"],
         [12, 30, 12, 14, 24, 14, 44])
    r += 1
    c15 = counts["struct15"]
    bridge = [
        (1, "Concrete and Steel/Bricks and Wood", "1、2、3", "钢混／砖木／混合", "1.00／0.75／0.50",
         "2015 把三类合并为一类，无法再区分钢混与砖木；跨期分析时统一取 1.00（现代结构），会把 2011 的砖木与混合结构向上修正约 0.25–0.5", "AD")
        ,
        (2, "Adobe", "9", "土坯", "0.25", "可直接对应", "OK"),
        (3, "Wood/Thatched", "4", "木／竹／草", "0.00", "可直接对应", "OK"),
        (4, "Cave Dwelling", "7", "窑洞", "0.00", "可直接对应", "OK"),
        (5, "Mongolian Yurt/Woolen Felt/Tent", "5、8", "毡房／帐篷", "0.00", "可直接对应", "OK"),
        (6, "Stone", "（无）", "—", "0.00", "2011 无“石结构”，折入“非正规结构”会低估；建议单列或并入现代结构", "WARN"),
        (7, "Other", "10", "其他", "缺失", "两期均置缺失", "OK"),
    ]
    for code, lab, c11, l11, lv, note, flag in bridge:
        put(ws, r, 1, code, center=True)
        put(ws, r, 2, lab, mono=True)
        put(ws, r, 3, int(c15.get(code, 0)), center=True)
        put(ws, r, 4, c11, center=True)
        put(ws, r, 5, l11)
        put(ws, r, 6, lv, center=True)
        put(ws, r, 7, note, fill={"OK": OK_F, "AD": WARN_F, "WARN": BAD_F}[flag])
        ws.row_dimensions[r].height = 46 if code != 1 else 84
        r += 1

    r += 1
    band(ws, r, 1, 7, "陷阱 2–6　其余需要显式处理的地方")
    r += 1
    head(ws, r, ["编号", "事项", "涉及变量", "问题", "处理方式", "影响面", "若不处理的后果"],
         [8, 26, 14, 40, 34, 14, 32])
    r += 1
    traps = [
        ("2", "“不适用”被当成有效取值", "i026（2013、2015）", "2013 与 2015 的温感题多一个编码 6 = Not applicable",
         "先置为缺失再折算", "2013：%d 户\n2015：%d 户" % (counts["therm_na_2013"], counts["therm_na_2015"]),
         "会把“不适用”当作“很冷以外的第 6 档”，污染均值"),
        ("3", "“其他”无法归类", "i022=7、i004=10", "开放选项，无法判断清洁与否", "置缺失，不并入 0 分",
         "79 户／137 户", "把未知当最差，系统性低估"),
        ("4", "极小样本类别", "i004=5、6、8", "毡房 3 户、铁皮 1 户、帐篷 1 户",
         "并入“非正规结构”", "5 户", "回归中产生空单元格或极端系数"),
        ("5", "2015 缺电与面积", "i016、i001", "2015 问卷取消“是否通电”“建筑面积”", "该两项不进入跨期比较",
         "2015 全期", "跨期变量清单对不齐"),
        ("6", "供暖能源缺失率异常", "i021", "2011 缺失 %.1f%%，2015 缺失 %.1f%%" % (stats["i021_11_miss"], stats["i021_15_miss"]),
         "不用于评分；研究二使用时须按 i020 跳问逻辑核查", "2015 仅 1,421 户有效",
         "误以为供暖方式大幅变化，实为跳问逻辑改变"),
    ]
    for row in traps:
        for j, v in enumerate(row, start=1):
            put(ws, r, j, v, center=j in (1, 3, 6))
        ws.row_dimensions[r].height = 44
        r += 1

    # ================================================== ④ 评分构建规则
    ws = wb.create_sheet("④ 评分构建规则")
    title(ws, "综合环境质量评分（env_score）的构建规则",
          "等权、0–100、三项主评；室温单列，供暖不入分。所有阈值与赋值集中在 03_build_env_score.py 顶部常量。", 6)

    r = 4
    band(ws, r, 1, 6, "一、公式")
    r += 1
    put(ws, r, 1, "env_score = 100 × mean（ 燃料清洁度 , 自来水入户 , 建筑结构等级 ）", bold=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws.row_dimensions[r].height = 30
    r += 1
    put(ws, r, 1, "三项须全部非缺失才计分；否则 env_score 为空。三项都是 0–1 的等距折算值，等权相加后乘以 100，取值 0–100，分数越高居住环境越好。")
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws.row_dimensions[r].height = 30
    r += 2

    band(ws, r, 1, 6, "二、组件的赋值")
    r += 1
    head(ws, r, ["维度", "变量", "取值 → 分值", "权重", "缺失处理", "赋值依据"],
         [16, 10, 52, 8, 22, 40])
    r += 1
    comp_rows = [
        ("燃料（室内空气）", "i022", "天然气／沼气／液化石油气／电 → 1.00\n煤／柴草秸秆 → 0.00\n其他 → 缺失", "1/3",
         "其他（79 户）置缺失", "固体燃料与清洁燃料的二分是室内空气污染文献的标准切法；煤与生物质同为固体燃料，不再细分"),
        ("饮水", "i017", "有自来水 → 1.00\n无自来水 → 0.00", "1/3", "未回答（16 户）置缺失",
         "问卷只有“是否通自来水”一题，无水源类型；自来水入户是现有数据能支持的最强判别"),
        ("建筑结构", "i004", "钢筋混凝土 → 1.00\n砖木 → 0.75\n混合结构 → 0.50\n土坯 → 0.25\n木竹草／窑洞／毡房／铁皮／帐篷 → 0.00\n其他 → 缺失",
         "1/3", "其他（137 户）置缺失", "按结构稳固性与密闭性递减等距赋值；非正规结构合并为一档"),
        ("室温（未入主评分）", "i026", "可忍受 → 1.00\n热／冷 → 0.50\n很热／很冷 → 0.00", "0（敏感性分析用 1/4）",
         "不适用、未回答置缺失", "双向极值都记为不适；因信度不足不进入主评分，见第四节"),
    ]
    for row, h in zip(comp_rows, (58, 52, 88, 56)):
        for j, v in enumerate(row, start=1):
            put(ws, r, j, v, center=j in (2, 4))
        ws.row_dimensions[r].height = h
        r += 1

    r += 1
    band(ws, r, 1, 6, "三、分级与变量命名")
    r += 1
    head(ws, r, ["变量名", "类型", "取值", "判定", "户数（2011）", "用途"],
         [18, 10, 30, 36, 14, 34])
    r += 1
    lv = stats["level"]
    grade = [
        ("env_score", "连续", "0–100", "三项折算均值 ×100", "%d 户可得" % stats["score_valid"],
         "主暴露变量；LCGA 协变量或多分类 Logistic 自变量"),
        ("env_level", "三分类", "差／中／好", "≤33.3 → 差；33.4–66.6 → 中；≥66.7 → 好",
         "差 %d／中 %d／好 %d" % (lv["差"], lv["中"], lv["好"]), "分组描述、生存曲线、亚组分析"),
        ("env_score4", "连续（敏感性）", "0–100", "加入室温后的四项均值（须≥3 项可得）",
         "%d 户可得" % stats["score4_valid"], "检验结论是否依赖于是否纳入室温"),
        ("fuel / water / struct / therm", "0–1 组件", "见上表", "单项折算值", "—", "单因素分析、共线性诊断"),
    ]
    for row in grade:
        for j, v in enumerate(row, start=1):
            put(ws, r, j, v, center=j in (2, 5), mono=(j == 1))
        ws.row_dimensions[r].height = 32
        r += 1

    r += 1
    band(ws, r, 1, 6, "四、三个判断及其依据")
    r += 1
    rsn = [
        ("为什么不把室温放进主评分",
         "① 84%% 的户落在“可忍受”一档，几乎没有区分度；② 同一批家户 2011 与 2013 两期的相关系数仅 r=%.2f，"
         "而燃料 0.57、饮水 0.52、结构 0.56，说明它更像一次性的主观应答而非稳定的住房特征；"
         "③ 它是单题主观感受，不是实测温度，与“室温”这一构念存在测量落差。" % stats["stab"]["therm"][0],
         "进主分会带入大量噪声、稀释真实关联；改为单列描述 + 四项版敏感性（与主评分 r=%.2f）" % stats["r34"]),
        ("为什么不用等权以外的权重",
         "没有先验证据支持某项权重更高；等权是透明的、可复现的，也便于学生向答辩解释。若后续匹配到 PM2.5，"
         "可再考虑“室内 + 室外”两层权重。",
         "避免用主成分权重造成“样本依赖”的不可复现问题"),
        ("为什么把供暖排除在评分之外",
         "i020（是否有暖气）与研究二廖琪的 RDD 处理变量同源（集中供暖政策断点）。若放进研究一的暴露，"
         "两个研究会共用同一变异来源，结论无法互相独立。",
         "研究一答“环境好坏与轨迹”，研究二答“供暖政策是否因果阻断”，变异来源必须分开"),
    ]
    for k, v, out in rsn:
        put(ws, r, 1, k, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        put(ws, r, 3, v)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        put(ws, r, 5, out, fill=OK_F)
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=6)
        ws.row_dimensions[r].height = 76
        r += 1

    # ================================================== ⑤ 分布与效度
    ws = wb.create_sheet("⑤ 分布与效度")
    title(ws, "评分的分布、信度与初步效度",
          "样本：2011 年住房模块；队列列指“基线短睡且 CES-D<10”的 1,910 人。此表只做描述，不做推断。", 7)

    r = 4
    band(ws, r, 1, 7, "一、分布")
    r += 1
    head(ws, r, ["统计量", "户级（n=%d）" % stats["score_valid"], "队列（n=%d）" % stats["coh_valid"], "", "", "", ""],
         [18, 22, 22, 14, 14, 14, 30])
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
    r += 1
    dist = [
        ("均值", "%.1f" % stats["score_mean"], "%.1f" % stats["coh_mean"]),
        ("标准差", "%.1f" % stats["score_sd"], "%.1f" % stats["coh_sd"]),
        ("中位数", "%.1f" % stats["score_med"], "%.1f" % coh_v["env_score"].median()),
        ("P10 / P25", "%.1f / %.1f" % (stats["quant"][.1], stats["quant"][.25]),
         "%.1f / %.1f" % (coh_v.env_score.quantile(.1), coh_v.env_score.quantile(.25))),
        ("P75 / P90", "%.1f / %.1f" % (stats["quant"][.75], stats["quant"][.9]),
         "%.1f / %.1f" % (coh_v.env_score.quantile(.75), coh_v.env_score.quantile(.9))),
        ("可得比例", "%.1f%%（%d 户）" % (stats["score_pct"], stats["score_valid"]),
         "%.1f%%（%d 人）" % (stats["coh_pct"], stats["coh_valid"])),
        ("不同取值个数", "%d" % h11.env_score.nunique(), "%d" % coh_v.env_score.nunique()),
    ]
    for a, b, c in dist:
        put(ws, r, 1, a, bold=True)
        put(ws, r, 2, b, center=True)
        put(ws, r, 3, c, center=True)
        r += 1

    r += 1
    band(ws, r, 1, 7, "二、组件的区分度与一致性")
    r += 1
    head(ws, r, ["组件", "均值", "缺失率", "与总分相关", "", "", "解读"],
         [18, 18, 18, 14, 14, 14, 30], set_w=False)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
    r += 1
    for k, zh in [("fuel", "燃料清洁度"), ("water", "自来水入户"), ("struct", "建筑结构等级"), ("therm", "室温（未入分）")]:
        put(ws, r, 1, zh)
        put(ws, r, 2, "%.3f" % stats["comp_mean"][k], center=True)
        put(ws, r, 3, "%.1f%%" % stats["comp_miss"][k], center=True)
        put(ws, r, 4, "%.3f" % h11[[k, "env_score"]].dropna().corr().iloc[0, 1], center=True)
        note = {"fuel": "分布最分散，是评分的主要变异来源",
                "water": "37.8% 无自来水，区分度好",
                "struct": "四级分布均匀，与燃料、饮水同向",
                "therm": "83.1% 落在“可忍受”，几乎没有变异"}[k]
        put(ws, r, 7, note)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
        ws.row_dimensions[r].height = 32
        r += 1

    r += 1
    put(ws, r, 1, "组件间相关矩阵", bold=True)
    r += 1
    head(ws, r, ["", "燃料", "饮水", "结构", "室温", "", ""], [18, 14, 14, 14, 14, 14, 30], set_w=False)
    r += 1
    names = [("燃料", "fuel"), ("饮水", "water"), ("结构", "struct"), ("室温", "therm")]
    for zh, k in names:
        put(ws, r, 1, zh, bold=True)
        for j, (_, k2) in enumerate(names, start=2):
            v = stats["comp_corr"].loc[k, k2]
            fill = OK_F if (v >= 0.25 and k != k2) else (GREY if k == k2 else None)
            put(ws, r, j, "%.2f" % v, center=True, fill=fill)
        r += 1
    r += 1
    a3, n3 = stats["alpha3"]
    a4, n4 = stats["alpha4"]
    put(ws, r, 1, "Cronbach α（三项主评分）= %.2f（n=%d）；四项版 α = %.2f。α 偏低是“形成性指标”的正常特征——四个维度是并列的环境构成要素，不是同一潜变量的反映，因此不以 α 作为删项依据，而以跨期稳定性作为信度证据。" % (a3, n3, a4), bold=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    ws.row_dimensions[r].height = 46
    r += 2

    band(ws, r, 1, 7, "三、跨期稳定性（2011 → 2013，%d 户同户匹配）" % stats["stab_n"])
    r += 1
    head(ws, r, ["组件", "2011 均值", "2013 均值", "变化", "相关系数 r", "判断", "说明"],
         [18, 18, 18, 14, 14, 14, 30], set_w=False)
    r += 1
    for k, zh in [("fuel", "燃料清洁度"), ("water", "自来水入户"), ("struct", "建筑结构"), ("env_score", "综合评分"), ("therm", "室温")]:
        rr, m1, m2 = stats["stab"][k]
        put(ws, r, 1, zh)
        put(ws, r, 2, "%.3f" % m1 if k != "env_score" else "%.1f" % m1, center=True)
        put(ws, r, 3, "%.3f" % m2 if k != "env_score" else "%.1f" % m2, center=True)
        put(ws, r, 4, "%+.3f" % (m2 - m1) if k != "env_score" else "%+.1f" % (m2 - m1), center=True)
        put(ws, r, 5, "%.2f" % rr, center=True)
        verdict, fill = ("稳定", OK_F) if rr >= 0.5 else (("偏弱", WARN_F) if rr >= 0.3 else ("不可靠", BAD_F))
        put(ws, r, 6, verdict, center=True, fill=fill)
        note = {"fuel": "固体燃料下降约 9 个百分点，与改炉改灶趋势一致",
                "water": "自来水普及上升约 10 个百分点",
                "struct": "结构变化慢，符合预期",
                "env_score": "整体上升 %+.1f 分，反映住房条件持续改善" % (m2 - m1), "therm": "几乎不相关，说明测的不是稳定的住房特征"}[k]
        put(ws, r, 7, note)
        ws.row_dimensions[r].height = 34
        r += 1

    r += 1
    band(ws, r, 1, 7, "四、与结局的初步关联（仅描述，未调整协变量）")
    r += 1
    head(ws, r, ["环境等级", "n", "平均评分", "基线 CES-D", "2013 CES-D", "2015 CES-D", "转化率 2013 / 2015"],
         [18, 10, 14, 14, 14, 14, 30], set_w=False)
    r += 1
    g = stats["cohort_g"]
    for lvname in ["差", "中", "好"]:
        if lvname not in g.index:
            continue
        row = g.loc[lvname]
        put(ws, r, 1, lvname, bold=True)
        put(ws, r, 2, int(row["n"]), center=True)
        put(ws, r, 3, "%.1f" % row["score"], center=True)
        put(ws, r, 4, "%.2f" % row["cesd11"], center=True)
        put(ws, r, 5, "%.2f" % row["cesd13"], center=True)
        put(ws, r, 6, "%.2f" % row["cesd15"], center=True)
        put(ws, r, 7, "%.1f%% / %.1f%%" % (row["conv13"] * 100, row["conv15"] * 100), center=True)
        r += 1
    r += 1
    put(ws, r, 1, "评分与 CES-D：基线 r=%+.3f，2013 年 r=%+.3f，2015 年 r=%+.3f；三档转化率单调递减（2013：29%%→25%%→22%%）。方向与研究假设一致，但效应量小，说明单靠住房条件解释不了多少变异——这正是需要引入 PM2.5、社区环境与个体协变量的理由。"
        % (stats["corr"]["cesd11"], stats["corr"]["cesd13"], stats["corr"]["cesd15"]), bold=True)
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    ws.row_dimensions[r].height = 52
    r += 2

    band(ws, r, 1, 7, "五、敏感性：口径是否动摇结论")
    r += 1
    sens = [
        ("四项版（含室温）", "env_score4，与主评分 r=%.2f" % stats["r34"], "结论不变：室温只是在每个个体身上加减一个近乎随机的量"),
        ("燃料三档（清洁 1／煤 0.5／生物质 0）", "区分煤与柴草", "待跑：预期与二分版高度相关，煤与生物质对抑郁的差异不足以改变分组"),
        ("结构仅三档（现代／土坯／非正规）", "把砖木与混合合并", "待跑：用于与 2015 年编码对齐后的跨期分析"),
        ("仅 2013 年环境", "用时变暴露替代基线暴露", "可用于检验“同期环境”与“基线环境”哪个更强"),
    ]
    for a, b, c in sens:
        put(ws, r, 1, a, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        put(ws, r, 3, b)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        put(ws, r, 5, c)
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=7)
        ws.row_dimensions[r].height = 32
        r += 1

    # ================================================== ⑥ 限制
    ws = wb.create_sheet("⑥ 数据限制与待补")
    title(ws, "现有数据能做什么、不能做什么",
          "按“影响程度”排序；前三条会写进开题的 Limitations 段落。", 5)
    head(ws, 4, ["#", "限制", "具体说明", "对分析的影响", "补救方向"],
         [6, 24, 52, 34, 40])
    r = 5
    lim = [
        ("1", "饮水只有“是否通自来水”", "i017 是二分题，没有水源类型（井水／河水／窖水／山泉）、没有水处理方式、没有水质检测。中国农村的饮水风险主要来自微生物与氟砷，而自来水入户只是“是否接入管网”的粗略代理。",
         "饮水维度可能低估真实暴露差异，尤其在已通自来水但水质不达标的地区", "社区问卷（Community）中的饮用水源条目；或县级农村饮水安全工程数据"),
        ("2", "室温是主观单题", "i026 问“您家室内温度感觉如何”，五档主观评价，非实测；84% 落在“可忍受”，跨期 r=0.03。",
         "已从主评分剔除；若强行纳入会稀释关联", "CHARLS 无实测室温；可考虑用县区气象数据（采暖期平均气温、寒潮天数）作客观替代"),
        ("3", "燃料只问“主要”一种", "i022 为单选，无法识别“主要用电、冬天烧煤”这类混合使用；也无法量化使用强度（用量、炉具类型、是否在室内燃烧）。",
         "暴露存在错分，且错分方向不明", "2018 年问卷有更细的燃料与炉具条目；或用家户能源消费数据交叉验证"),
        ("4", "住房为户级变量", "同户成员共享同一取值，队列 1,910 人分布在 %d 户。" % stats["coh_hh"],
         "个体间不独立，标准误被低估", "分析时按 householdID 聚类稳健标准误，或改用多水平模型"),
        ("5", "缺社区层面环境", "社区问卷（Community）尚未申请，无法控制社区级混杂（是否为采煤沉陷区、是否有集中供水工程）。",
         "环境评分的组间差异可能混入社区经济水平", "申请 Community 模块；至少加入县区固定效应"),
        ("6", "缺个体协变量", "年龄、性别、教育、婚姻在 Demographic_Background 模块，当前工作空间没有。",
         "无法做调整模型，只能出描述性结果", "优先补申请 Demographic_Background（2011/2013/2015）"),
        ("7", "缺 PM2.5", "外部栅格数据未到位，开题中先写“拟通过县区代码匹配”。",
         "室内与室外暴露无法分离", "CHAP 0.1° 栅格按 communityID 的县代码匹配年均浓度"),
        ("8", "2012 与 2014 不能并入主分析", "2012 是 Pilot 样本（1,395 户，与全国样本无交集）；2014 是居住史回顾（ac005a 记录历次住所），不是当期住房。",
         "时点只有 2011、2013、2015 三期", "2014 可用于构造“何时改用清洁燃料／自来水”的暴露时长，作为补充分析"),
    ]
    for row in lim:
        for j, v in enumerate(row, start=1):
            put(ws, r, j, v, center=(j == 1))
        ws.row_dimensions[r].height = 66
        r += 1

    for sh in wb.worksheets:
        for rr in range(1, sh.max_row + 1):
            if sh.row_dimensions[rr].height is None:
                sh.row_dimensions[rr].height = 19

    path = os.path.join(out_dir, "研究一_环境指标对照与综合评分.xlsx")
    wb.save(path)
    print("已写出 %s" % path)
