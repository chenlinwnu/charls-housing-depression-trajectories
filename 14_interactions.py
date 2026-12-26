# -*- coding: utf-8 -*-
"""Exploratory interactions under the MAIN (no-anxiety) specification, K = 4 free-pi
LCGA (primary contrast: high-steep rising class 4 vs reference class 1).
Sex x continuous environment score (per 10 points) and environment score x sleep hours
(centred); sex-stratified continuous association.  LRT df = 3 (one interaction term per
non-reference class).  Writes results_inter.json.
"""
import os
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import MNLogit
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic"]
ALL = DEMO + BEH
K = 4
LABS = [(0, "class2"), (1, "class3"), (2, "class4")]


def load():
    d = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    t = pd.read_csv(os.path.join(HERE, "traj_main_posterior.csv"),
                    dtype={"ID": str, "householdID": str}, encoding="utf-8-sig")
    d["ID"] = d["ID"].astype(str).str.zfill(11)
    t["ID"] = t["ID"].astype(str).str.zfill(11)
    m = d.merge(t[["ID", "traj_class", "traj_prob", "p1", "p2", "p3", "p4"]], on="ID", how="left")
    m = m[m.cohort_main == 1].copy()
    m["y"] = m["traj_class"] - 1
    m["env10"] = m["env_score"] / 10.0
    return m


def fit(df, xs, cluster=True):
    dd = df.dropna(subset=["y"] + xs + ["householdID"]).copy()
    X = sm.add_constant(dd[xs].astype(float), has_constant="add")
    kw = dict(disp=0, maxiter=3000, method="newton")
    if cluster:
        kw.update(cov_type="cluster", cov_kwds={"groups": dd["householdID"].astype(str).to_numpy()})
    r = MNLogit(dd["y"].astype(int), X).fit(**kw)
    out = {"n": int(len(dd)), "llf": float(r.llf), "params": {}}
    for j, lab in LABS:
        for x in xs:
            b = float(r.params.loc[x].iloc[j])
            se = float(r.bse.loc[x].iloc[j])
            out["params"][x + "_" + lab] = dict(b=b, se=se, OR=float(np.exp(b)),
                                                lo=float(np.exp(b - 1.96 * se)),
                                                hi=float(np.exp(b + 1.96 * se)),
                                                p=float(r.pvalues.loc[x].iloc[j]))
    return out


def lrt(df, xs0, xs1):
    dd = df.dropna(subset=["y"] + xs1 + ["householdID"]).copy()
    r0 = MNLogit(dd["y"].astype(int), sm.add_constant(dd[xs0].astype(float), has_constant="add")).fit(disp=0, maxiter=3000)
    r1 = MNLogit(dd["y"].astype(int), sm.add_constant(dd[xs1].astype(float), has_constant="add")).fit(disp=0, maxiter=3000)
    chi2 = 2 * (r1.llf - r0.llf)
    df_ = K - 1
    return dict(chi2=float(chi2), df=int(df_), p=float(1 - stats.chi2.cdf(chi2, df_)),
                n=int(len(dd)), ll0=float(r0.llf), ll1=float(r1.llf))


def main():
    m = load()
    assert m["y"].notna().all(), "traj_class missing"
    out = {}

    # ---- sex x env10 ----
    mi = m.copy()
    mi["env10_female"] = mi["env10"] * mi["female"]
    base = ["env10", "female", "age2011"] + DEMO[2:] + BEH
    out["inter_sex"] = dict(res=fit(mi, base + ["env10_female"]),
                            lrt=lrt(mi, base, base + ["env10_female"]))

    # ---- env10 x sleep hours (centred) ----
    ms = m.dropna(subset=["sleep_h"]).copy()
    ms["sleep_c"] = ms["sleep_h"] - ms["sleep_h"].mean()
    ms["env10_sleep"] = ms["env10"] * ms["sleep_c"]
    base = ["env10", "sleep_c"] + ALL
    out["inter_sleep"] = dict(res=fit(ms, base + ["env10_sleep"]),
                              lrt=lrt(ms, base, base + ["env10_sleep"]),
                              sleep_mean=float(ms["sleep_h"].mean()),
                              sleep_sd=float(ms["sleep_h"].std()),
                              n=int(len(ms)))

    # ---- sex-stratified continuous env10 ----
    strat = {}
    for lab, cond in [("male", m.female == 0), ("female", m.female == 1)]:
        s = m[cond]
        strat[lab] = fit(s, ["env10", "age2011"] + DEMO[2:] + BEH)
        print("strat %s n=%d OR %.3f (%.3f-%.3f) p=%.4f" % (
            lab, strat[lab]["n"], strat[lab]["params"]["env10_class4"]["OR"],
            strat[lab]["params"]["env10_class4"]["lo"], strat[lab]["params"]["env10_class4"]["hi"],
            strat[lab]["params"]["env10_class4"]["p"]))
    out["strat_sex"] = strat

    with open(os.path.join(HERE, "results_inter.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    a = out["inter_sex"]["res"]["params"]["env10_female_class4"]
    print("sex product  OR %.3f (%.3f-%.3f) p=%.4f n=%d LRT chi2=%.3f df=%d p=%.3f" % (
        a["OR"], a["lo"], a["hi"], a["p"], out["inter_sex"]["res"]["n"],
        out["inter_sex"]["lrt"]["chi2"], out["inter_sex"]["lrt"]["df"], out["inter_sex"]["lrt"]["p"]))
    b = out["inter_sleep"]["res"]["params"]["env10_sleep_class4"]
    print("sleep product OR %.3f (%.3f-%.3f) p=%.4f n=%d LRT chi2=%.3f df=%d p=%.3f mean %.2f sd %.2f" % (
        b["OR"], b["lo"], b["hi"], b["p"], out["inter_sleep"]["res"]["n"],
        out["inter_sleep"]["lrt"]["chi2"], out["inter_sleep"]["lrt"]["df"], out["inter_sleep"]["lrt"]["p"],
        out["inter_sleep"]["sleep_mean"], out["inter_sleep"]["sleep_sd"]))
    print("saved results_inter.json")


if __name__ == "__main__":
    main()
