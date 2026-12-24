# -*- coding: utf-8 -*-
"""
研究一：环境支撑指标对照 + 综合环境质量评分构建
=================================================
输入：
    数据/2011/housing_characteristics.dta   （家户住房模块，10081 户）
    数据/2013/Housing_Characteristics.dta
    数据/2015/Housing_Characteristics.dta
    韩祚君的研究指导方案/代码/cohort_high_risk.csv

输出：
    韩祚君的研究指导方案/代码/env_score_2011_household.csv   户级
    韩祚君的研究指导方案/代码/cohort_with_env.csv            个体级（高危队列）
    韩祚君的研究指导方案/研究一_环境指标对照与综合评分.xlsx

评分口径（见 Excel ④）：
    env_score = 100 × mean(燃料清洁度, 自来水入户, 建筑结构等级)
    三项须齐备；室温单列不进主评分（跨期 r=0.03，信度不足）
"""

import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("CHARLS_RAW_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "数据")))
OUT = os.environ.get("NC_UPSTREAM_OUT", HERE)
COHORT = os.path.join(OUT, "cohort_high_risk.csv")

# ---------------------------------------------------------------- 编码规则
FUEL_ZH = {1: "煤", 2: "天然气", 3: "沼气", 4: "液化石油气", 5: "电",
           6: "柴草／秸秆", 7: "其他"}
FUEL_EN = {1: "Coal", 2: "Natural gas", 3: "Marsh gas",
           4: "Liquefied Petroleum Gas", 5: "Electric",
           6: "crop residue/Wood burning", 7: "other"}
FUEL_SCORE = {1: 0.00, 2: 1.00, 3: 1.00, 4: 1.00, 5: 1.00, 6: 0.00, 7: None}

WATER_ZH = {1: "有自来水", 2: "无自来水"}
WATER_EN = {1: "Yes", 2: "No"}
WATER_SCORE = {1: 1.00, 2: 0.00}

STRUCT_ZH = {1: "钢筋混凝土", 2: "砖木", 3: "混合结构", 4: "木／竹／草",
             5: "毡房", 6: "铁皮", 7: "窑洞", 8: "帐篷", 9: "土坯", 10: "其他"}
STRUCT_EN = {1: "Concrete and steel", 2: "Bricks and wood", 3: "Mixed structure",
             4: "Wood, bamboo, grass", 5: "Woolen felt", 6: "Sheet iron",
             7: "Cave dwelling", 8: "Tent", 9: "adobe", 10: "Other"}
STRUCT_SCORE = {1: 1.00, 2: 0.75, 3: 0.50, 4: 0.00, 5: 0.00,
                6: 0.00, 7: 0.00, 8: 0.00, 9: 0.25, 10: None}

THERM_ZH = {1: "很热", 2: "热", 3: "可忍受", 4: "冷", 5: "很冷", 6: "不适用"}
THERM_EN = {1: "Very hot", 2: "Hot", 3: "Bearable", 4: "Cold",
            5: "Very cold", 6: "Not applicable"}
THERM_SCORE = {1: 0.00, 2: 0.50, 3: 1.00, 4: 0.50, 5: 0.00, 6: None}

IND = [
    dict(key="fuel", var="i022", zh="做饭主要燃料", en="What is the main source of cooking fuel?",
         q="您家做饭主要使用什么燃料？", labels=FUEL_ZH, eng=FUEL_EN, score=FUEL_SCORE,
         note="固体燃料（煤、柴草）计 0；气体／电计 1；其他（79 户）置缺失"),
    dict(key="water", var="i017", zh="是否通自来水", en="Does your residence have running water?",
         q="您家是否有自来水？", labels=WATER_ZH, eng=WATER_EN, score=WATER_SCORE,
         note="仅有／无二分，无法区分井水、河水、窖水"),
    dict(key="struct", var="i004", zh="建筑结构类型", en="Structure type of this building",
         q="这栋房屋的建筑结构类型？", labels=STRUCT_ZH, eng=STRUCT_EN, score=STRUCT_SCORE,
         note="按稳固性五级赋值；毡房／铁皮／帐篷／木草／窑洞计 0；其他（137 户）置缺失"),
    dict(key="therm", var="i026", zh="室内温度感受", en="How is the temperature in this household?",
         q="您家室内温度感觉如何？", labels=THERM_ZH, eng=THERM_EN, score=THERM_SCORE,
         note="主观感受、单题；因跨期信度不足不进主评分，仅作描述与敏感性"),
]
C3 = ["fuel", "water", "struct"]
C4 = C3 + ["therm"]

FILES = {
    2011: os.path.join(BASE, "2011", "housing_characteristics.dta"),
    2012: os.path.join(BASE, "2012", "Housing_Characteristics.dta"),
    2013: os.path.join(BASE, "2013", "Housing_Characteristics.dta"),
    2015: os.path.join(BASE, "2015", "Housing_Characteristics.dta"),
}


def score_components(d):
    """按 IND 规则把原始编码折成 0-1 分。"""
    out = pd.DataFrame(index=d.index)
    for spec in IND:
        s = d[spec["var"]].map(lambda v: spec["score"].get(v) if pd.notna(v) else None)
        out[spec["key"]] = s.astype("float64")
    return out


def build_year(year):
    d = pd.read_stata(FILES[year], convert_categoricals=False)
    d["householdID"] = d["householdID"].astype(str)
    d["hh9"] = d["householdID"].str[:9]
    sc = score_components(d)
    d["fuel"] = sc["fuel"]
    d["water"] = sc["water"]
    d["struct"] = sc["struct"]
    d["therm"] = sc["therm"]
    d["n_comp"] = d[C4].notna().sum(axis=1)
    d["env_score"] = (d[C3].mean(axis=1) * 100).where(d[C3].notna().all(axis=1))
    d["env_score4"] = (d[C4].mean(axis=1) * 100).where(d.n_comp >= 3)
    d["env_level"] = pd.cut(d["env_score"], [-0.01, 33.34, 66.66, 100.01],
                            labels=["差", "中", "好"])
    return d


def alpha(df):
    x = df.dropna()
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1)), len(x)


def main():
    h11 = build_year(2011)
    h13 = build_year(2013)

    # ---------------- 户级 / 个体级输出 ----------------
    keep = ["householdID", "hh9", "communityID", "i020", "i021", "i022", "i017", "i004", "i026",
            "fuel", "water", "struct", "therm", "n_comp", "env_score", "env_score4", "env_level"]
    hh = h11[[c for c in keep if c in h11.columns]].copy()
    hh.to_csv(os.path.join(OUT, "env_score_2011_household.csv"),
              index=False, encoding="utf-8-sig")

    co = pd.read_csv(COHORT, dtype=str)
    for c in ["cesd11", "cesd13", "cesd15", "dep13", "dep15", "cohort_main",
              "sleep_h", "sleep_short"]:
        co[c] = pd.to_numeric(co[c], errors="coerce")
    co["householdID"] = co["householdID"].astype(str)
    mg = co.merge(h11[["householdID", "fuel", "water", "struct", "therm",
                       "n_comp", "env_score", "env_score4", "env_level"]],
                  on="householdID", how="left")
    mg.to_csv(os.path.join(OUT, "cohort_with_env.csv"), index=False, encoding="utf-8-sig")

    # ---------------- 统计 ----------------
    coh = mg[mg["cohort_main"] == 1].copy()
    coh_v = coh.dropna(subset=["env_score"])

    stats = {}
    stats["hh_n"] = len(h11)
    stats["score_valid"] = int(h11["env_score"].notna().sum())
    stats["score_pct"] = h11["env_score"].notna().mean() * 100
    stats["score_mean"] = h11["env_score"].mean()
    stats["score_sd"] = h11["env_score"].std()
    stats["score_med"] = h11["env_score"].median()
    stats["score4_valid"] = int(h11["env_score4"].notna().sum())

    q = h11["env_score"].quantile([.1, .25, .5, .75, .9])
    stats["quant"] = q

    lv = h11["env_level"].value_counts().reindex(["差", "中", "好"])
    stats["level"] = lv

    # 队列
    stats["coh_n"] = len(coh)
    stats["coh_hh"] = coh["householdID"].nunique()
    stats["coh_valid"] = len(coh_v)
    stats["coh_pct"] = len(coh_v) / len(coh) * 100
    stats["coh_mean"] = coh_v["env_score"].mean()
    stats["coh_sd"] = coh_v["env_score"].std()

    g = coh_v.groupby("env_level", observed=True).agg(
        n=("env_score", "size"), score=("env_score", "mean"),
        cesd11=("cesd11", "mean"), cesd13=("cesd13", "mean"), cesd15=("cesd15", "mean"),
        conv13=("dep13", "mean"), conv15=("dep15", "mean"))
    stats["cohort_g"] = g.reindex(["差", "中", "好"])

    stats["corr"] = {y: coh_v[["env_score", y]].dropna().corr().iloc[0, 1]
                     for y in ["cesd11", "cesd13", "cesd15"]}

    # 组件
    stats["comp_mean"] = h11[C4].mean()
    stats["comp_miss"] = h11[C4].isna().mean() * 100
    stats["comp_corr"] = h11[C4].corr()
    stats["alpha3"] = alpha(h11[C3])
    stats["alpha4"] = alpha(h11[C4])
    stats["r34"] = h11[["env_score", "env_score4"]].dropna().corr().iloc[0, 1]

    # 跨期稳定性
    m = h11[["hh9"] + C4 + ["env_score"]].merge(
        h13[["hh9"] + C4 + ["env_score"]], on="hh9", suffixes=("_11", "_13"))
    stats["stab_n"] = len(m)
    stats["stab"] = {k: (m[k + "_11"].corr(m[k + "_13"]), m[k + "_11"].mean(), m[k + "_13"].mean())
                     for k in C4 + ["env_score"]}
    stats["stab_up"] = (m.env_score_13 > m.env_score_11).mean() * 100
    stats["stab_same"] = (m.env_score_13 == m.env_score_11).mean() * 100
    stats["stab_down"] = (m.env_score_13 < m.env_score_11).mean() * 100

    # 成分计数（用于表①）
    counts = {}
    for spec in IND:
        v = h11[spec["var"]]
        counts[spec["key"]] = v.value_counts().sort_index()

    # 2015 建筑结构分布（桥接表用）
    h15 = pd.read_stata(FILES[2015], convert_categoricals=False, columns=["i004"])
    counts["struct15"] = h15["i004"].value_counts().sort_index()

    # 2013/2015 室温是否出现"不适用"
    for y in (2013, 2015):
        d = pd.read_stata(FILES[y], convert_categoricals=False, columns=["i026"])
        counts["therm_na_%d" % y] = int((d["i026"] == 6).sum())

    # 2015 i021 缺失率
    d15 = pd.read_stata(FILES[2015], convert_categoricals=False, columns=["i021", "i020"])
    stats["i021_15_miss"] = d15["i021"].isna().mean() * 100
    d11 = pd.read_stata(FILES[2011], convert_categoricals=False, columns=["i021"])
    stats["i021_11_miss"] = d11["i021"].isna().mean() * 100

    from build_env_excel import write_excel
    write_excel(stats, counts, h11, h13, coh_v, OUT, IND, C3, C4)

    print("户级 %d 行 → env_score_2011_household.csv" % len(hh))
    print("队列 %d 人（%d 户）→ cohort_with_env.csv" % (len(coh), stats["coh_hh"]))
    print("评分有效 %d (%.1f%%) 均值 %.1f SD %.1f" %
          (stats["score_valid"], stats["score_pct"], stats["score_mean"], stats["score_sd"]))
    print("队列评分可得 %d (%.1f%%)" % (stats["coh_valid"], stats["coh_pct"]))
    print(stats["cohort_g"].round(3).to_string())


if __name__ == "__main__":
    main()
