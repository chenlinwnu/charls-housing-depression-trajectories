# -*- coding: utf-8 -*-
"""Sensitivity cohorts S1-S3 (alternative CES-D cut-points): re-screen the cohort and
re-estimate the 3-class LCGA plus the adjusted multinomial association with environment."""
import os
import sys
import json
import importlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import MNLogit

HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
sys.path.insert(0, UPSTREAM)
mm = importlib.import_module("lcga_core")

DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic"]
ALL = DEMO + BEH

SPECS = {
    "S1_cut12": dict(cols=["cesd10", "cesd10_13", "cesd10_15"], cond=("cesd10", 12), label="10-item >=12"),
    "S2_c9_10": dict(cols=["cesd9", "cesd9_13", "cesd9_15"], cond=("cesd9", 10), label="9-item >=10"),
    "S3_c9_9": dict(cols=["cesd9", "cesd9_13", "cesd9_15"], cond=("cesd9", 9), label="9-item >=9"),
}


def main():
    master = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                         dtype={"ID": str, "householdID": str, "communityID": str})
    master["ID"] = master["ID"].astype(str).str.zfill(11)
    c = pd.read_csv(os.path.join(UPSTREAM, "cohort_cesd9.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    c["ID"] = c["ID"].astype(str).str.zfill(11)
    # cohort_cesd9 already holds one row per baseline respondent; merge env + covariates from master
    keep = ["ID", "env_score", "env_level", "age2011", "female", "edu_jun", "edu_high", "married",
            "urban", "smoke", "drink", "n_chronic", "anx_dc014"]
    d = c.merge(master[keep], on="ID", how="left", suffixes=("", "_m"))
    print("merged", len(d), "env available", int(d.env_score.notna().sum()))
    d["short"] = pd.to_numeric(d["short"], errors="coerce")
    out = {}
    for key, sp in SPECS.items():
        col0, cut = sp["cond"]
        dd = d[(d["short"] == 1) & (d[col0] < cut)].reset_index(drop=True)
        Y = dd[sp["cols"]].to_numpy(float)
        dd["y3"] = pd.cut(Y[:, 0], [-1, 10 ** 6], labels=[1])  # placeholder
        print("\n%s n=%d  Y observed %s" % (key, len(dd), (~np.isnan(Y)).sum(0).tolist()), flush=True)
        r = mm.fit(Y, 3, n_starts=40, seed=2026)
        post = r["post"]
        beta = r["beta"]
        order = np.argsort(beta[:, 1])  # ascending slope -> class3 = fastest rise
        beta = beta[order]
        s2 = np.asarray(r["s2"])[order]
        post = post[:, order]
        dd["traj_class"] = post.argmax(1) + 1
        for g in range(3):
            dd["p%d" % (g + 1)] = post[:, g]
        shares = post.mean(0).tolist()
        n_asg = np.bincount(post.argmax(1), minlength=3).tolist()
        # multinomial association (same adjustment as main M3)
        dd["env_mid"] = np.where(dd.env_level == "中", 1.0, np.where(dd.env_level.notna(), 0.0, np.nan))
        dd["env_good"] = np.where(dd.env_level == "好", 1.0, np.where(dd.env_level.notna(), 0.0, np.nan))
        dd["env_trend"] = np.where(dd.env_level == "中", 1.0, np.where(dd.env_level == "好", 2.0,
                              np.where(dd.env_level == "差", 0.0, np.nan)))
        xs = ["env_mid", "env_good"] + ALL
        sub = dd.dropna(subset=["traj_class", "env_score"] + xs + ["householdID"]).copy()
        X = sm.add_constant(sub[xs].astype(float), has_constant="add")
        fitr = MNLogit(sub["traj_class"].astype(int) - 1, X).fit(
            disp=0, maxiter=2000, method="newton", cov_type="cluster",
            cov_kwds={"groups": sub["householdID"].astype(str).to_numpy()})
        par = {}
        for j, lab in [(0, "class2"), (1, "class3")]:
            for x in xs:
                b = float(fitr.params.loc[x].iloc[j])
                se = float(fitr.bse.loc[x].iloc[j])
                par["%s_%s" % (x, lab)] = dict(b=b, se=se, OR=float(np.exp(b)), lo=float(np.exp(b - 1.96 * se)),
                                               hi=float(np.exp(b + 1.96 * se)),
                                               p=float(fitr.pvalues.loc[x].iloc[j]))
        out[key] = dict(label=sp["label"], n=int(len(dd)), n_env=int(dd.env_score.notna().sum()),
                        n_analysed=int(len(sub)), shares=[float(x) for x in shares],
                        n_assigned=[int(x) for x in n_asg], beta=[list(map(float, row)) for row in beta],
                        s2=[float(x) for x in s2], ll=float(r["ll"]), params=par)
        print("%s shares %s | good_class3 OR %.3f (%.3f-%.3f) p=%.4g | trend good? n=%d" % (
            key, np.round(shares, 3), par["env_good_class3"]["OR"], par["env_good_class3"]["lo"],
            par["env_good_class3"]["hi"], par["env_good_class3"]["p"], len(sub)), flush=True)
        dd.to_csv(os.path.join(HERE, "sens_%s_posterior.csv" % key), index=False, encoding="utf-8-sig")
        with open(os.path.join(HERE, "results_sens_cohorts.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved results_sens_cohorts.json")


if __name__ == "__main__":
    main()
