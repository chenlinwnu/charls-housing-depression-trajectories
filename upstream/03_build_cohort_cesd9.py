# -*- coding: utf-8 -*-
"""
CES-D 计分口径统一（9 条目主分析）与高危队列重算
=================================================
1. 条目核对：dc009–dc018，剔除 dc015（"我的睡眠不好"，与暴露 da049 存在测量重叠）
2. 计分：9 条目 0–27（sum - 9）；阈值 ≥9（等比例于 30 分制 ≥10）；另报 ≥10
3. 逐层核对：可分析样本、高危队列 n、随访可测、转化率
4. 与现行 10 条目口径（n = 1,910）逐人比对：新增 / 移出 / 重叠
输出：表_CES-D九条目口径与队列重算.xlsx、flow_cesd9.json、cohort_cesd9.csv
"""
import os
import json
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("CHARLS_RAW_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "数据")))
OUT = os.environ.get("NC_UPSTREAM_OUT", HERE)
XLSX = os.path.join(OUT, "cesd9_recount.xlsx")

FILES = {
    2011: os.path.join(BASE, "2011", "health_status_and_functioning.dta"),
    2013: os.path.join(BASE, "2013", "Health_Status_and_Functioning.dta"),
    2015: os.path.join(BASE, "2015", "Health_Status_and_Functioning.dta"),
}
ITEMS = ["dc0%02d" % i for i in range(9, 19)]
REVERSED = ["dc013", "dc016"]
SLEEP_ITEM = "dc015"
ZH = {
    "dc009": "我因一些小事而烦恼", "dc010": "我在做事时很难集中精力",
    "dc011": "我感到情绪低落", "dc012": "我觉得做任何事都很费劲",
    "dc013": "我对未来充满希望（正向，反向计分）", "dc014": "我感到害怕",
    "dc015": "我的睡眠不好（本次剔除）", "dc016": "我很愉快（正向，反向计分）",
    "dc017": "我感到孤独", "dc018": "我觉得我无法继续我的生活",
}
SLEEP_VAR = "da049"
CUT_SHORT, CUT_LONG, SLEEP_MAX = 6.0, 9.0, 14.0


def unify_key(s):
    s = s.astype("string")
    return s.str.slice(0, 9) + s.str.slice(-2)


def _cols(p):
    it = pd.read_stata(p, convert_categoricals=False, chunksize=1)
    return list(next(it).columns)


def read_cesd(year, n_items=10):
    items = ITEMS if n_items == 10 else [c for c in ITEMS if c != SLEEP_ITEM]
    d = pd.read_stata(FILES[year], convert_categoricals=False, columns=["ID"] + items)
    x = d[items].astype("float64")
    for c in REVERSED:
        x[c] = 5 - x[c]
    s = x.sum(axis=1, min_count=len(items)) - len(items)   # -> 0 起算
    return pd.DataFrame({"k": unify_key(d["ID"]), "score": s}), x


def alpha(x):
    x = x.dropna()
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var().sum() / x.sum(axis=1).var())


# ---------------------------------------------------------------- 基线
cols = ["ID", "householdID", "communityID", SLEEP_VAR]
base = pd.read_stata(FILES[2011], convert_categoricals=False, columns=cols)
base["k"] = unify_key(base["ID"])
base = base.drop_duplicates("k", keep="first").reset_index(drop=True)
n0 = len(base)

s = base[SLEEP_VAR].astype("float64")
s = s.where((s > 0) & (s <= SLEEP_MAX), np.nan)
base["sleep_h"] = s
base["short"] = np.where(s < CUT_SHORT, 1.0, np.where(s <= CUT_LONG, 0.0, np.nan))

c10, x10 = read_cesd(2011, 10)
c9, x9 = read_cesd(2011, 9)
base = base.merge(c10.rename(columns={"score": "cesd10"}), on="k", how="left")
base = base.merge(c9.rename(columns={"score": "cesd9"}), on="k", how="left")

a10, a9 = alpha(x10), alpha(x9)
r_9_10 = base[["cesd9", "cesd10"]].corr().iloc[0, 1]

# ---------------------------------------------------------------- 口径对比
base["dep10"] = np.where(base["cesd10"].notna(), (base["cesd10"] >= 10).astype(float), np.nan)
base["dep9_c9"] = np.where(base["cesd9"].notna(), (base["cesd9"] >= 9).astype(float), np.nan)
base["dep9_c10"] = np.where(base["cesd9"].notna(), (base["cesd9"] >= 10).astype(float), np.nan)

comp = base.dropna(subset=["cesd9", "cesd10"])
ct = pd.crosstab(comp["dep10"], comp["dep9_c9"])
ct = ct.reindex(index=[0.0, 1.0], columns=[0.0, 1.0], fill_value=0)
po = np.trace(ct.values) / ct.values.sum()
pe = (ct.sum(0) * ct.sum(1)).sum() / ct.values.sum() ** 2
kappa = (po - pe) / (1 - pe)

# ---------------------------------------------------------------- 队列
def cohort(df, dep_col):
    return (df["short"].eq(1) & df[dep_col].eq(0)).astype(int)

base["co_main"] = cohort(base, "dep10")          # 现行：10 条目 ≥10
base["co_9c9"] = cohort(base, "dep9_c9")         # 新：9 条目 ≥9
base["co_9c10"] = cohort(base, "dep9_c10")       # 9 条目但阈值仍 ≥10

n_main = int(base["co_main"].sum())
n_9c9 = int(base["co_9c9"].sum())
n_9c10 = int(base["co_9c10"].sum())

# ---------------------------------------------------------------- 随访
fu = {}
for y in (2013, 2015):
    c9y, _ = read_cesd(y, 9)
    c10y, _ = read_cesd(y, 10)
    fu[y] = c9y.rename(columns={"score": "cesd9_%d" % (y % 100)}).merge(
        c10y.rename(columns={"score": "cesd10_%d" % (y % 100)}), on="k", how="outer")
out = base[["k", "ID", "householdID", "communityID", "sleep_h", "short",
            "cesd9", "cesd10", "co_main", "co_9c9", "co_9c10"]].copy()
for y in (2013, 2015):
    out = out.merge(fu[y], on="k", how="left")
    t = y % 100
    out["dep9_%d" % t] = np.where(out["cesd9_%d" % t].notna(),
                                  (out["cesd9_%d" % t] >= 9).astype(float), np.nan)
    out["dep10_%d" % t] = np.where(out["cesd10_%d" % t].notna(),
                                   (out["cesd10_%d" % t] >= 10).astype(float), np.nan)
out = out.drop_duplicates("k").reset_index(drop=True)
assert len(out) == n0, (len(out), n0)

def flow(df, flag, tag, vcol):
    m = df[flag].eq(1)
    valid9 = df[vcol].notna()
    valid_s = df["sleep_h"].notna()
    c13, c15 = "dep%s_13" % tag, "dep%s_15" % tag
    return {
        "s0": int(len(df)),
        "s1": int(valid_s.sum()), "s1_drop": int((~valid_s).sum()),
        "s2": int((valid_s & valid9).sum()), "s2_drop": int((~(valid_s & valid9)).sum()),
        "s3": int(m.sum()),
        "s3_drop": int((valid_s & valid9).sum() - m.sum()),
        "s4": int((m & df[c13].notna()).sum()),
        "s5": int((m & df[c15].notna()).sum()),
        "s6": int((m & df[c13].notna() & df[c15].notna()).sum()),
    }

F9 = flow(out, "co_9c9", "9", "cesd9")
F10 = flow(out, "co_main", "10", "cesd10")

# 队列差的来源分解
m9 = out["co_9c9"].eq(1)
m10c = out["co_main"].eq(1)
added = int((m9 & ~m10c).sum())
removed = int((m10c & ~m9).sum())
both = int((m9 & m10c).sum())

# 随访转化率（各自口径与各自结局计分一致）
conv = []
for flag, c13, c15, label in [("co_main", "dep10_13", "dep10_15", "10 条目 ≥10（现行）"),
                              ("co_9c9", "dep9_13", "dep9_15", "9 条目 ≥9（新主分析）")]:
    m = out[flag].eq(1)
    for col, yr in [(c13, 2013), (c15, 2015)]:
        d = out.loc[m, col].dropna()
        conv.append([label, yr, int(len(d)), round(100 * d.mean(), 1)])

# ---------------------------------------------------------------- 写表
with pd.ExcelWriter(XLSX, engine="openpyxl") as xw:
    pd.DataFrame([
        ["1", "条目与计分", "dc009–dc018 共 10 题，剔除 dc015（我的睡眠不好）；0–3 计分，dc013/dc016 反向；9 题满分 27"],
        ["2", "阈值", "9 题 ≥9 为有抑郁（等比例于 30 分制 ≥10：10/30×27=9.0）；另报 ≥10 供比较"],
        ["3", "队列重算", "基线短睡(<6h) 且 9 条目得分低于阈值；与现行 n=1,910 逐人比对"],
        ["4", "结论", "见 06 结论"],
    ], columns=["板块", "内容", "说明"]).to_excel(xw, "00 说明", index=False)

    rows = []
    for c in ITEMS:
        rows.append([c, ZH[c], "是" if c in REVERSED else "否", "剔除" if c == SLEEP_ITEM else "纳入",
                     "与暴露(睡眠时长)语义重叠，做为主分析会导致准则污染" if c == SLEEP_ITEM else ""])
    pd.DataFrame(rows, columns=["变量名", "条目内容", "是否反向计分", "处置", "说明"]
                 ).to_excel(xw, "01 条目核对", index=False)

    pd.DataFrame([
        ["条目数", 10, 9],
        ["计分范围", "0–30", "0–27"],
        ["计分公式", "sum(10 题) − 10", "sum(9 题) − 9"],
        ["抑郁阈值", "≥10", "≥9（等比例）；≥10 作敏感性"],
        ["Cronbach α", round(a10, 3), round(a9, 3)],
        ["条目齐备人数", int(base["cesd10"].notna().sum()), int(base["cesd9"].notna().sum())],
        ["均值±SD", "%.2f ± %.2f" % (base["cesd10"].mean(), base["cesd10"].std()),
         "%.2f ± %.2f" % (base["cesd9"].mean(), base["cesd9"].std())],
        ["中位数(IQR)", "%g (%g–%g)" % (base["cesd10"].median(),
                                       base["cesd10"].quantile(.25), base["cesd10"].quantile(.75)),
         "%g (%g–%g)" % (base["cesd9"].median(),
                         base["cesd9"].quantile(.25), base["cesd9"].quantile(.75))],
    ], columns=["指标", "10 条目（现行）", "9 条目（新）"]).to_excel(xw, "02 计分与阈值", index=False)

    prev = pd.DataFrame([
        ["10 条目 ≥10（现行）", int(base["dep10"].sum()), int(base["dep10"].notna().sum()),
         round(100 * base["dep10"].mean(), 1)],
        ["9 条目 ≥9（新）", int(base["dep9_c9"].sum()), int(base["dep9_c9"].notna().sum()),
         round(100 * base["dep9_c9"].mean(), 1)],
        ["9 条目 ≥10", int(base["dep9_c10"].sum()), int(base["dep9_c10"].notna().sum()),
         round(100 * base["dep9_c10"].mean(), 1)],
    ], columns=["口径", "判为有抑郁", "可评人数", "检出率%"])
    prev.to_excel(xw, "03 检出率对比", index=False)

    agree = pd.DataFrame([
        ["一致率", round(100 * po, 1)], ["加权前 kappa", round(kappa, 3)],
        ["两版得分相关 r", round(float(r_9_10), 3)],
        ["9 条目 ≥9 但 10 条目 <10", int(ct.loc[0.0, 1.0])],
        ["10 条目 ≥10 但 9 条目 <9", int(ct.loc[1.0, 0.0])],
    ], columns=["指标", "数值"])
    agree.to_excel(xw, "04 分类一致性", index=False)
    ct.rename(index={0.0: "10 条目 <10", 1.0: "10 条目 ≥10"},
              columns={0.0: "9 条目 <9", 1.0: "9 条目 ≥9"}).to_excel(
        xw, "04 分类一致性", startrow=len(agree) + 2)

    q = pd.DataFrame([
        ["10 条目 ≥10（现行）", n_main, 100.0, F10["s3_drop"]],
        ["9 条目 ≥9（新主分析）", n_9c9, round(100 * n_9c9 / n_main, 1), F9["s3_drop"]],
        ["9 条目 ≥10（敏感性）", n_9c10, round(100 * n_9c10 / n_main, 1), ""],
        ["与现行重叠", both, round(100 * both / n_main, 1), ""],
        ["新增（9 条目纳入、现行未纳入）", added, round(100 * added / n_main, 1), ""],
        ["移出（现行纳入、9 条目未纳入）", removed, round(100 * removed / n_main, 1), ""],
    ], columns=["队列口径", "n", "相对现行的%", "该口径下被剔除人数"])
    q.to_excel(xw, "05 队列重算", index=False)

    pd.DataFrame([
        ["现行 10 条目", F10["s0"], F10["s1"], F10["s2"], F10["s3"], F10["s4"], F10["s5"], F10["s6"]],
        ["9 条目 ≥9", F9["s0"], F9["s1"], F9["s2"], F9["s3"], F9["s4"], F9["s5"], F9["s6"]],
    ], columns=["口径", "S0 全部受访", "S1 睡眠有效", "S2 睡眠+CESD齐备",
                "S3 高危队列", "S4 2013可测", "S5 2015可测", "S6 三轮齐备"]
    ).to_excel(xw, "06 流程重算", index=False)

    pd.DataFrame(conv, columns=["队列口径", "随访年", "可测人数", "转化率%"]
                 ).to_excel(xw, "07 转化率重算", index=False)

    need = "需要重算" if (abs(n_9c9 - n_main) / n_main > 0.03 or added + removed > 50) else "基本不需要重算"
    pd.DataFrame([
        ["现行主分析 n", n_main],
        ["9 条目 ≥9 下 n", n_9c9],
        ["差异", n_9c9 - n_main],
        ["重叠比例%", round(100 * both / n_main, 1)],
        ["结论", need],
        ["处理建议", "主分析改用 9 条目 ≥9，队列、流程图、样本量表全部按新 n 重出；"
                     "10 条目 ≥10 保留为敏感性分析，两套结果并列报告"],
    ], columns=["项目", "结果"]).to_excel(xw, "08 结论", index=False)

json.dump({"F9": F9, "F10": F10, "n_main": n_main, "n_9c9": n_9c9, "n_9c10": n_9c10,
           "added": added, "removed": removed, "both": both,
           "alpha9": round(a9, 3), "alpha10": round(a10, 3),
           "r": round(float(r_9_10), 3), "prev9": round(100 * base["dep9_c9"].mean(), 1),
           "prev10": round(100 * base["dep10"].mean(), 1)},
          open(os.path.join(OUT, "flow_cesd9.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
out.to_csv(os.path.join(OUT, "cohort_cesd9.csv"), index=False, encoding="utf-8-sig")

print("alpha10=%.3f alpha9=%.3f r=%.3f" % (a10, a9, r_9_10))
print("检出率 10≥10 %.1f%% | 9≥9 %.1f%% | 9≥10 %.1f%%" %
      (100 * base["dep10"].mean(), 100 * base["dep9_c9"].mean(), 100 * base["dep9_c10"].mean()))
print("一致率 %.1f%% kappa %.3f" % (100 * po, kappa))
print("队列: 现行 %d | 9≥9 %d | 9≥10 %d | 重叠 %d | 新增 %d | 移出 %d" %
      (n_main, n_9c9, n_9c10, both, added, removed))
print("流程 F9", F9)
print("转化率", conv)
print("saved", XLSX)
