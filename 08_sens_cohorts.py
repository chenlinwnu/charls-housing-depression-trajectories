# -*- coding: utf-8 -*-
"""Sensitivity cohorts S1-S3 (alternative CES-D cut-points): re-screen the cohort,
re-estimate the K = 4 free-pi LCGA (multi-start; records convergence, hits of the best
log-likelihood and minimum class share) and re-run the adjusted multinomial association
with environment (all three class contrasts vs reference class 1)."""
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
K = 4
LABS = [(0, "class2"), (1, "class3"), (2, "class4")]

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
    keep = ["ID", "env_score", "env_level", "age2011", "female", "edu_jun", "edu_high", "married",
            "urban", "smoke", "drink", "n_chronic", "anx_dc014"]
    d = c.merge(master[keep], on="ID", how="left", suffixes=("", "_m"))
    print("merged", len(d), "env available", int(d.env_score.notna().sum()))
    d["short"] = pd.to_numeric(d["short"], errors="coerce")
    out = {}
    for ki, (key, sp) in enumerate(SPECS.items()):
        col0, cut = sp["cond"]
        dd = d[(d["short"] == 1) & (d[col0] < cut)].reset_index(drop=True)
        Y = dd[sp["cols"]].to_numpy(float)
        print("\n%s n=%d  Y observed %s" % (key, len(dd), (~np.isnan(Y)).sum(0).tolist()), flush=True)
        n_starts = 30
        r, lls, _ = mm.fit(Y, K, n_starts=n_starts, max_iter=1500, tol=1e-10, seed=20261241 + ki)
        post = r["post"]
        beta = r["beta"]
        order = np.argsort(beta[:, 1], kind="stable")
        beta = beta[order]
        s2 = np.asarray(r["s2"])[order]
        pi = np.asarray(r["pi"])[order]
        post = post[:, order]
        dd["traj_class"] = post.argmax(1) + 1
        for g in range(K):
            dd["p%d" % (g + 1)] = post[:, g]
        shares = pi.tolist()
        n_asg = np.bincount(post.argmax(1), minlength=K).tolist()
        min_share = float(min(shares))
        hits = int(np.sum(lls >= lls.max() - 1e-4))
        ent = float(1 - (np.sum(-post * np.log(np.clip(post, 1e-12, 1)), axis=1)).sum()
                    / (len(dd) * np.log(K)))
        min_assigned = int(min(n_asg))
        print("  K=4 LL %.3f starts=%d hits=%d min_share=%.3f n_assigned=%s entropy=%.3f"
              % (r["ll"], n_starts, hits, min_share, n_asg, ent), flush=True)
        # multinomial association (same adjustment as main M3, no anxiety)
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
        for j, lab in LABS:
            for x in xs:
                b = float(fitr.params.loc[x].iloc[j])
                se = float(fitr.bse.loc[x].iloc[j])
                par["%s_%s" % (x, lab)] = dict(b=b, se=se, OR=float(np.exp(b)),
                                               lo=float(np.exp(b - 1.96 * se)),
                                               hi=float(np.exp(b + 1.96 * se)),
                                               p=float(fitr.pvalues.loc[x].iloc[j]))
        out[key] = dict(label=sp["label"], n=int(len(dd)), n_env=int(dd.env_score.notna().sum()),
                        n_analysed=int(len(sub)), shares=[float(x) for x in shares],
                        n_assigned=[int(x) for x in n_asg], beta=[list(map(float, row)) for row in beta],
                        s2=[float(x) for x in s2], pi=[float(x) for x in pi], ll=float(r["ll"]),
                        n_starts=n_starts, n_hits_best=hits, n_iter=int(r["n_iter"]),
                        min_share=min_share, min_assigned=min_assigned, entropy=ent,
                        ll_top=sorted([float(x) for x in lls], reverse=True)[:5], params=par)
        print("%s good_class4 OR %.3f (%.3f-%.3f) p=%.4g | class3 %.3f | class2 %.3f | n=%d" % (
            key, par["env_good_class4"]["OR"], par["env_good_class4"]["lo"],
            par["env_good_class4"]["hi"], par["env_good_class4"]["p"],
            par["env_good_class3"]["OR"], par["env_good_class2"]["OR"], len(sub)), flush=True)
        dd.to_csv(os.path.join(HERE, "sens_%s_posterior.csv" % key), index=False, encoding="utf-8-sig")
        with open(os.path.join(HERE, "results_sens_cohorts.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved results_sens_cohorts.json")


if __name__ == "__main__":
    main()
