# -*- coding: utf-8 -*-
"""
研究一 / 研究二 共用：CHARLS 2011-2015 高危队列构建
====================================================
产出：
    cohort_high_risk.csv    —— 一行一人，供 LCGA / logistic / RDD 直接使用
    flow.csv                —— 样本流程图数据

核心变量：
    da049        2011 平均每晚睡眠时长（小时）
    cesd11/13/15 CES-D-10 得分（0-30 计分，见下方"计分口径"）
    sleep_short  短睡眠二分类（1 = 睡眠时长不足，即高危）
    sleep_cat    三分类：短睡 / 参照 / 长睡
    cohort_*     是否进入高危队列（基线短睡 且 基线无抑郁）

计分口径（务必先读）：
    CHARLS 的 CES-D-10 十个条目原始编码为 1-4（1=很少/没有，4=大部分时间）。
    直接 sum 得到 10-40 分；若仍套用文献里"≥10 为抑郁"的阈值，会把 87% 的人判为抑郁。
    必须转成 0-30 计分：score = sum(条目) - 10，阈值 ≥10。
    其中 dc013（对未来充满希望）、dc016（我很愉快）为正向表述，需 5 - x 反向处理。

数据边界：
    本文件所用 dta 仅含"健康状况与功能"模块，不含人口学（年龄/性别/教育/婚姻）、
    家户环境（燃料/饮水/房屋类型）、社区问卷。协变量与环境评分需另行申请对应模块后合并。

作者备注：
    1. 本脚本只做"变量构建 + 队列定义"，不做模型估计，便于两个研究共用。
    2. 所有阈值集中在 CONFIG，改一处即可跑敏感性分析。
"""

import os
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
# Raw CHARLS Stata files (2011/, 2013/, 2015/). Override with the CHARLS_RAW_DIR environment variable.
BASE = os.environ.get("CHARLS_RAW_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "数据")))
OUT = os.environ.get("NC_UPSTREAM_OUT", HERE)

FILES = {
    2011: os.path.join(BASE, "2011", "health_status_and_functioning.dta"),
    2013: os.path.join(BASE, "2013", "Health_Status_and_Functioning.dta"),
    2015: os.path.join(BASE, "2015", "Health_Status_and_Functioning.dta"),
}

CESD_ITEMS = ["dc0%02d" % i for i in range(9, 19)]   # dc009 - dc018
CESD_REVERSED = ["dc013", "dc016"]                    # 正向表述条目，需反向计分
CESD_SLEEP_ITEM = "dc015"                             # "我的睡眠不好"，与暴露存在测量重叠

SLEEP_VAR = "da049"        # 平均每晚睡眠时长（小时）
NAP_VAR = "da050"          # 午睡时长（分钟；存在单位混淆，不用于主分析）

CUT_SHORT = 6.0            # 短睡阈值：< 6 小时
CUT_LONG = 9.0             # 长睡阈值：> 9 小时
CESD_CUT = 10              # 抑郁阈值（0-30 计分）
SLEEP_MAX_PLAUSIBLE = 14.0 # 超过视为报告错误

# 2011 的 ID 为 11 位，2013 起为 12 位：统一取前 9 位 + 后 2 位
def unify_key(s: pd.Series) -> pd.Series:
    s = s.astype("string")
    return s.str.slice(0, 9) + s.str.slice(-2)


def _cols(path):
    it = pd.read_stata(path, convert_categoricals=False, chunksize=1)
    return list(next(it).columns)


# ----------------------------------------------------------------------------
# CES-D
# ----------------------------------------------------------------------------
def read_cesd(year: int, drop_sleep_item: bool = False) -> pd.DataFrame:
    """读取某一年 CES-D 并计分。drop_sleep_item=True 时用 9 条目版本做敏感性分析。"""
    items = [c for c in CESD_ITEMS if not (drop_sleep_item and c == CESD_SLEEP_ITEM)]
    d = pd.read_stata(FILES[year], convert_categoricals=False,
                      columns=["ID"] + items)
    x = d[items].astype("float64")
    for c in CESD_REVERSED:
        if c in x.columns:
            x[c] = 5 - x[c]

    # 十个条目必须齐备，避免部分作答导致得分系统性低估
    # 减去条目数把 1-4 编码归零：10 条 -> 0-30，9 条 -> 0-27
    score = x.sum(axis=1, min_count=len(items)) - len(items)

    out = pd.DataFrame({"k": unify_key(d["ID"]), "cesd": score})
    return out.drop_duplicates("k", keep="first")


# ----------------------------------------------------------------------------
# 2011 基线
# ----------------------------------------------------------------------------
def build_baseline(drop_sleep_item: bool = False) -> pd.DataFrame:
    cols = ["ID", "householdID", "communityID", SLEEP_VAR, NAP_VAR,
            "da001", "da002", "da003", "proxy"]
    cols = [c for c in cols if c in _cols(FILES[2011])]
    base = pd.read_stata(FILES[2011], convert_categoricals=False, columns=cols)
    base["k"] = unify_key(base["ID"])
    base = base.drop_duplicates("k", keep="first").reset_index(drop=True)

    cesd11 = read_cesd(2011, drop_sleep_item).rename(columns={"cesd": "cesd11"})
    base = base.merge(cesd11, on="k", how="left")

    # ---- 睡眠：清洗 + 三分类 + 二分类 ----
    s = base[SLEEP_VAR].astype("float64")
    base["sleep_raw"] = s
    s = s.where((s > 0) & (s <= SLEEP_MAX_PLAUSIBLE), np.nan)
    base["sleep_h"] = s

    base["sleep_cat"] = np.select(
        [s < CUT_SHORT, s <= CUT_LONG],
        ["短睡(<6h)", "参照(6-9h)"],
        default="长睡(>9h)",
    )
    base.loc[s.isna(), "sleep_cat"] = np.nan

    # 主定义：1 = 短睡，0 = 参照组（6-9h）
    # 长睡（>9h）既不记 1 也不记 0 —— 它本身是抑郁的风险方向，混进对照组会稀释对比
    base["sleep_short"] = np.where(s < CUT_SHORT, 1.0,
                            np.where(s <= CUT_LONG, 0.0, np.nan))

    # 敏感性 1：U 型（<6h 或 >9h 记为 1）
    base["sleep_ushape"] = np.where(s.isna(), np.nan,
                             np.where((s < CUT_SHORT) | (s > CUT_LONG), 1.0, 0.0))

    # 敏感性 2：<=6h 记为 1（6.0 小时有 3351 人，阈值松一格队列规模近翻倍）
    base["sleep_short_le6"] = np.where(s.isna(), np.nan, (s <= CUT_SHORT).astype(float))

    # ---- 队列标志 ----
    no_dep = base["cesd11"] < CESD_CUT
    base["cohort_main"] = (base["sleep_short"].eq(1) & no_dep).astype(int)
    base["cohort_ushape"] = (base["sleep_ushape"].eq(1) & no_dep).astype(int)
    base["cohort_le6"] = (base["sleep_short_le6"].eq(1) & no_dep).astype(int)
    return base


# ----------------------------------------------------------------------------
# 随访结局
# ----------------------------------------------------------------------------
def attach_followup(base: pd.DataFrame) -> pd.DataFrame:
    for y in (2013, 2015):
        tag = "%02d" % (y % 100)
        cs = read_cesd(y).rename(columns={"cesd": "cesd" + tag})
        base = base.merge(cs, on="k", how="left")
        base["dep" + tag] = np.where(base["cesd" + tag].notna(),
                                     (base["cesd" + tag] >= CESD_CUT).astype(float),
                                     np.nan)
    return base


# ----------------------------------------------------------------------------
def flow_table(base: pd.DataFrame) -> pd.DataFrame:
    """Sequential (nested) screening flow: S0 -> S1 -> S2 -> S3 -> S4..S6.

    Each exclusion count is taken among participants surviving the previous step,
    so the counts are additive by construction: S(k-1) - S(k) = excluded at step k.
    """
    n0 = len(base)
    valid_sleep = base["sleep_h"].notna()
    valid_cesd = base["cesd11"].notna()
    n1 = int(valid_sleep.sum())                          # S1: sleep duration valid
    n2 = int((valid_sleep & valid_cesd).sum())           # S2: + CES-D-10 complete
    n3 = int(base["cohort_main"].sum())                  # S3: short sleep & CES-D<10
    m = base["cohort_main"].eq(1)
    n4 = int((m & base["cesd13"].notna()).sum())         # S4: 2013 observed
    n5 = int((m & base["cesd15"].notna()).sum())         # S5: 2015 observed
    n6 = int((m & base["cesd13"].notna() & base["cesd15"].notna()).sum())  # S6: both
    rows = [
        ("S0 2011 年基线受访者", n0, None),
        ("S1 睡眠时长(da049)有效：排除缺失或超出(0,14]小时", n1, n0 - n1),
        ("S2 S1 中 CES-D-10 十条目齐备：排除未齐备者", n2, n1 - n2),
        ("S3 S2 中短睡(<6h)且基线 CES-D-10<10：高危队列", n3, n2 - n3),
        ("S4 队列中 2013 年 CES-D-10 可测", n4, n3 - n4),
        ("S5 队列中 2015 年 CES-D-10 可测", n5, n3 - n5),
        ("S6 三轮齐备（描述性完整案例样本，非 LCGA 入选条件）", n6, n3 - n6),
    ]
    return pd.DataFrame(rows, columns=["步骤", "人数", "较上一步减少"])


def main():
    print("=" * 76)
    print("CHARLS 2011-2015 高危队列构建")
    print("=" * 76)

    base = attach_followup(build_baseline())

    print("\n【样本流程】")
    flow = flow_table(base)
    for _, r in flow.iterrows():
        tail = "" if pd.isna(r["较上一步减少"]) else "  (-%d)" % r["较上一步减少"]
        print("  %-44s %6d%s" % (r["步骤"], r["人数"], tail))

    print("\n【睡眠时长分布】")
    s = base["sleep_h"]
    nv = int(s.notna().sum())
    print("  有效 %d / %d（缺失 %.1f%%）" % (nv, len(s), s.isna().mean() * 100))
    print("  均值 %.2f  中位 %.1f  SD %.2f  范围 %.1f-%.1f"
          % (s.mean(), s.median(), s.std(), s.min(), s.max()))
    for lab, n in base["sleep_cat"].value_counts().items():
        print("     %-10s %6d  %.1f%%" % (lab, n, n / nv * 100))
    print("  去除的不合逻辑值（0h 或 >14h）：%d 例"
          % int(((base["sleep_raw"] <= 0) | (base["sleep_raw"] > SLEEP_MAX_PLAUSIBLE)).sum()))

    print("\n【CES-D 计分核对（0-30）】")
    c = base["cesd11"]
    print("  有效 %d  均值 %.2f  SD %.2f  中位 %.1f  范围 %.0f-%.0f"
          % (c.notna().sum(), c.mean(), c.std(), c.median(), c.min(), c.max()))
    print("  >=8: %.1f%%   >=10: %.1f%%   >=12: %.1f%%"
          % ((c >= 8).mean() * 100, (c >= 10).mean() * 100, (c >= 12).mean() * 100))

    print("\n【三种队列定义的规模与随访】")
    for name, flag in [("主定义  <6h", "cohort_main"),
                       ("敏感性  <=6h", "cohort_le6"),
                       ("敏感性  U型<6h或>9h", "cohort_ushape")]:
        q = base[base[flag].eq(1)]
        both = q["cesd13"].notna() & q["cesd15"].notna()
        print("  %-18s n=%5d | 13年可测 %4d(%.0f%%) | 15年可测 %4d(%.0f%%) | 三轮齐备 %4d(%.0f%%) | 转化 13年%.1f%% 15年%.1f%%"
              % (name, len(q),
                 q["cesd13"].notna().sum(), q["cesd13"].notna().mean() * 100,
                 q["cesd15"].notna().sum(), q["cesd15"].notna().mean() * 100,
                 both.sum(), both.mean() * 100,
                 q["dep13"].mean() * 100, q["dep15"].mean() * 100))

    keep = ["ID", "k", "householdID", "communityID", "sleep_raw", "sleep_h", "da050",
            "sleep_cat", "sleep_short", "sleep_ushape", "sleep_short_le6",
            "cesd11", "cesd13", "cesd15", "dep13", "dep15",
            "cohort_main", "cohort_le6", "cohort_ushape", "da001", "da002", "da003", "proxy"]
    keep = [c for c in keep if c in base.columns]
    out_csv = os.path.join(OUT, "cohort_high_risk.csv")
    base[keep].to_csv(out_csv, index=False, encoding="utf-8-sig")
    flow.to_csv(os.path.join(OUT, "flow.csv"), index=False, encoding="utf-8-sig")
    print("\n已写出：%s（%d 行 × %d 列）" % (out_csv, len(base), len(keep)))
    print("已写出：flow.csv")


if __name__ == "__main__":
    main()
