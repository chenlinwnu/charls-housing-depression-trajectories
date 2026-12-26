# -*- coding: utf-8 -*-
"""Multinomial logistic models (two-step / modal assignment) for the K = 4 trajectory
classes (reference class 1 = moderate-decreasing; primary contrast class 4 =
high-steep rising vs class 1), including the early specification with the anxiety proxy.

All class contrasts (class 2, 3, 4 vs class 1) are saved in results_mnlogit.json;
the primary contrast in the manuscript is class 4 vs class 1.
"""
import os
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import MNLogit
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results_mnlogit.json")

COV_DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
COV_BEH = ["smoke", "drink", "n_chronic", "anx_dc014"]


def fit_mn(df, xs, label):
    """df has y (0..3), all xs, householdID. Return dict for each contrast class k vs class 1."""
    dd = df.dropna(subset=["y"] + xs + ["householdID"]).reset_index(drop=True)
    X = sm.add_constant(dd[xs].astype(float), has_constant="add")
    mod = MNLogit(dd["y"].astype(int), X)
    res = mod.fit(disp=0, maxiter=3000, method="newton", cov_type="cluster",
                  cov_kwds={"groups": dd["householdID"]})
    out = {"n": int(len(dd)), "llf": float(res.llf), "params": {}}
    for j, lab in [(0, "class2"), (1, "class3"), (2, "class4")]:
        for x in xs:
            b = float(res.params.loc[x].iloc[j])
            se = float(res.bse.loc[x].iloc[j])
            out["params"][x + "_" + lab] = dict(b=b, se=se, OR=float(np.exp(b)),
                                                lo=float(np.exp(b - 1.96 * se)),
                                                hi=float(np.exp(b + 1.96 * se)),
                                                p=float(res.pvalues.loc[x].iloc[j]))
    print("%-30s n=%d " % (label, len(dd)), end="")
    for key in ["env_good_class4", "env_good_class3", "env_good_class2"]:
        if key in out["params"]:
            t = out["params"][key]
            print("%s %.3f (%.3f-%.3f) p=%.4g | " % (key, t["OR"], t["lo"], t["hi"], t["p"]), end="")
    print()
    return out


def main():
    d = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                    dtype={"ID": str, "k": str, "communityID": str, "householdID": str})
    t = pd.read_csv(os.path.join(HERE, "traj_main_posterior.csv"),
                    dtype={"ID": str, "householdID": str}, encoding="utf-8-sig")
    t["ID"] = t["ID"].astype(str).str.zfill(11)
    t["householdID"] = t["householdID"].astype(str).str.zfill(9)
    d["ID"] = d["ID"].astype(str).str.zfill(11)
    m = d.merge(t[["ID", "traj_class", "traj_prob", "p1", "p2", "p3", "p4"]], on="ID", how="inner")
    print("merged cohort rows", len(m), "traj non-missing", m.traj_class.notna().sum())
    m["y"] = m["traj_class"] - 1
    m["env_mid"] = np.where(m["env_level"] == "中", 1.0, np.where(m["env_level"].notna(), 0.0, np.nan))
    m["env_good"] = np.where(m["env_level"] == "好", 1.0, np.where(m["env_level"].notna(), 0.0, np.nan))
    m["env_trend"] = np.where(m["env_level"] == "中", 1.0, np.where(m["env_level"] == "好", 2.0,
                       np.where(m["env_level"] == "差", 0.0, np.nan)))
    cov_all = COV_DEMO + COV_BEH
    mm = m.dropna(subset=["y", "env_score"] + cov_all).copy()
    print("analysis sample (complete cov incl. anxiety proxy) n =", len(mm),
          "class counts:", mm.groupby("traj_class").size().to_dict())

    out = {}
    out["M1"] = fit_mn(mm, ["env_mid", "env_good"], "M1 unadj")
    out["M2"] = fit_mn(mm, ["env_mid", "env_good"] + COV_DEMO, "M2 +demo")
    out["M3"] = fit_mn(mm, ["env_mid", "env_good"] + COV_DEMO + COV_BEH, "M3 +beh+anx")
    out["M3_noanx"] = fit_mn(mm, ["env_mid", "env_good"] + COV_DEMO + ["smoke", "drink", "n_chronic"],
                             "M3 without anx")
    out["M1_trend"] = fit_mn(mm, ["env_trend"], "M1 trend")
    out["M2_trend"] = fit_mn(mm, ["env_trend"] + COV_DEMO, "M2 trend")
    out["M3_trend"] = fit_mn(mm, ["env_trend"] + COV_DEMO + COV_BEH, "M3 trend")
    out["M1_cont"] = fit_mn(mm, ["env10"], "M1 env10")
    out["M2_cont"] = fit_mn(mm, ["env10"] + COV_DEMO, "M2 env10")
    out["M3_cont"] = fit_mn(mm, ["env10"] + COV_DEMO + COV_BEH, "M3 env10")
    mm2 = mm.copy()
    mm2["env_mid_vs_good"] = np.where(mm2.env_level == "中", 1.0, 0.0)
    mm2["env_poor_vs_good"] = np.where(mm2.env_level == "差", 1.0, 0.0)
    out["M1_refgood"] = fit_mn(mm2, ["env_mid_vs_good", "env_poor_vs_good"], "M1 ref good")
    out["M2_refgood"] = fit_mn(mm2, ["env_mid_vs_good", "env_poor_vs_good"] + COV_DEMO, "M2 ref good")
    out["M3_refgood"] = fit_mn(mm2, ["env_mid_vs_good", "env_poor_vs_good"] + COV_DEMO + COV_BEH,
                               "M3 ref good")

    # ---------- exploratory interactions under the early specification ----------
    mi = mm.copy()
    mi["env10_female"] = mi["env10"] * mi["female"]
    inter_sex = fit_mn(mi, ["env10", "female", "env10_female"] + COV_DEMO[2:] + COV_BEH,
                       "interaction env10 x female")
    m0 = MNLogit(mi["y"].astype(int), sm.add_constant(mi[["env10", "female"] + COV_DEMO[2:] + COV_BEH].astype(float))).fit(disp=0, maxiter=3000)
    m1 = MNLogit(mi["y"].astype(int), sm.add_constant(mi[["env10", "female", "env10_female"] + COV_DEMO[2:] + COV_BEH].astype(float))).fit(disp=0, maxiter=3000)
    lr = 2 * (m1.llf - m0.llf)
    out["inter_sex"] = dict(res=inter_sex, lrt_chi2=float(lr), df=3, p=float(1 - stats.chi2.cdf(lr, 3)))

    ms = mm.dropna(subset=["sleep_h"]).copy()
    ms["sleep_c"] = ms["sleep_h"] - ms["sleep_h"].mean()
    ms["env10_sleep"] = ms["env10"] * ms["sleep_c"]
    inter_sleep = fit_mn(ms, ["env10", "sleep_c", "env10_sleep"] + COV_DEMO + COV_BEH,
                         "interaction env10 x sleep_h")
    m0 = MNLogit(ms["y"].astype(int), sm.add_constant(ms[["env10", "sleep_c"] + COV_DEMO + COV_BEH].astype(float))).fit(disp=0, maxiter=3000)
    m1 = MNLogit(ms["y"].astype(int), sm.add_constant(ms[["env10", "sleep_c", "env10_sleep"] + COV_DEMO + COV_BEH].astype(float))).fit(disp=0, maxiter=3000)
    lr = 2 * (m1.llf - m0.llf)
    out["inter_sleep"] = dict(res=inter_sleep, lrt_chi2=float(lr), df=3, p=float(1 - stats.chi2.cdf(lr, 3)),
                              sleep_mean=float(ms["sleep_h"].mean()), n=int(len(ms)))

    strat = {}
    for lab, cond in [("male", mm.female == 0), ("female", mm.female == 1)]:
        s = mm[cond]
        strat[lab] = fit_mn(s, ["env10"] + COV_DEMO[2:] + COV_BEH, "strat %s" % lab)
    out["strat_sex"] = strat

    desc = {}
    for g in ["差", "中", "好"]:
        s = mm[mm.env_level == g]
        desc[g] = dict(n=int(len(s)), y11=float(s.cesd11.mean()), y13=float(s.cesd13.mean()),
                       y15=float(s.cesd15.mean()),
                       n13=int(s.cesd13.notna().sum()), n15=int(s.cesd15.notna().sum()),
                       dep13=float(s.dep13.mean() * 100), dep15=float(s.dep15.mean() * 100))
    out["desc_env"] = desc

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved", OUT)


if __name__ == "__main__":
    main()
