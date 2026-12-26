# -*- coding: utf-8 -*-
"""Compare old (fixed 1/K prior) and corrected (free-pi) LCGA solutions, and compute a
preview of how downstream results would change if the corrected K=3 model were adopted.

Run after run_fit.py:  python compare.py
Outputs:
  compare_old_vs_new.csv        fit indices per K, old vs corrected
  compare_k3_params.csv         K=3 class parameters old vs corrected
  compare_k3_reassignment.csv   cross-tab old vs new modal class, n switching
  preview_corrected_k3.csv      downstream preview under the corrected K=3 solution
"""
import os, sys, json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import MNLogit

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.dirname(HERE)
OUT = ANALYSIS

new = pd.read_csv(os.path.join(HERE, "fit_summary.csv"), encoding="utf-8-sig")
old = json.load(open(os.path.join(OUT, "results_lcga.json"), encoding="utf-8"))["fit"]
newp = json.load(open(os.path.join(HERE, "fit_params.json"), encoding="utf-8"))

rows = []
for K in range(1, 6):
    o = old[K - 1]; nw = new[new.K == K].iloc[0]
    rows.append(dict(
        K=K, n=1910, npar_old=o.get("npar", np.nan), npar_new=int(nw["npar"]),
        LL_old=o["LL"], LL_new=nw["LL"], dLL=nw["LL"] - o["LL"],
        AIC_old=o["AIC"], AIC_new=nw["AIC"], BIC_old=o["BIC"], BIC_new=nw["BIC"],
        aBIC_old=o["aBIC"], aBIC_new=nw["aBIC"],
        entropy_old=o["entropy"], entropy_new=nw["entropy"],
        AvePP_old=o["avepp"], AvePP_new=nw["AvePP"],
        shares_old=" / ".join("%.4f" % x for x in o["shares"]),
        shares_new=" / ".join("%.4f" % x for x in json.loads(nw["pi"])),
        assigned_old=str(o["n_assigned"]), assigned_new=str(json.loads(nw["assigned_n"])),
        min_share_old=o["min_share"], min_share_new=float(nw["min_class_share"]),
    ))
pd.DataFrame(rows).round(4).to_csv(os.path.join(HERE, "compare_old_vs_new.csv"), index=False,
                                   encoding="utf-8-sig")

# K=3 parameters
op = json.load(open(os.path.join(OUT, "results_lcga.json"), encoding="utf-8"))["profile"]
np3 = newp["3"]
prow = []
for g in range(3):
    prow.append(dict(class_=g + 1,
                     b0_old=op[g]["b0"], b1_old=op[g]["b1"], s2_old=op[g]["s2"], pi_old=op[g]["share"],
                     b0_new=np3["beta"][g][0], b1_new=np3["beta"][g][1], s2_new=np3["s2"][g], pi_new=np3["pi"][g]))
pd.DataFrame(prow).round(4).to_csv(os.path.join(HERE, "compare_k3_params.csv"), index=False,
                                   encoding="utf-8-sig")

# reassignment
oldp = pd.read_csv(os.path.join(OUT, "traj_main_posterior.csv"), dtype={"ID": str}, encoding="utf-8-sig")
newp3 = pd.read_csv(os.path.join(HERE, "posterior_k3.csv"), dtype={"ID": str}, encoding="utf-8-sig")
oldp["ID"] = oldp["ID"].str.zfill(11); newp3["ID"] = newp3["ID"].str.zfill(11)
mm = oldp[["ID", "traj_class", "traj_prob"]].merge(newp3[["ID", "class_modal", "max_posterior"]], on="ID")
ct = pd.crosstab(mm["traj_class"], mm["class_modal"])
ct.index.name = "old_class"; ct.columns.name = "new_class"
ct.to_csv(os.path.join(HERE, "compare_k3_reassignment.csv"), encoding="utf-8-sig")
n_flip = int((mm["traj_class"] != mm["class_modal"]).sum())

# ---------------- downstream preview (corrected K=3) ----------------
d = pd.read_csv(os.path.join(OUT, "master2011.csv"), dtype={"ID": str, "householdID": str, "communityID": str})
d["ID"] = d["ID"].str.zfill(11)
d = d.merge(newp3[["ID", "class_modal", "max_posterior"]], on="ID", how="inner")
d["y"] = d["class_modal"] - 1
prev = []
for g in [1, 2, 3]:
    s = d[d["class_modal"] == g]
    o13 = s.cesd13.dropna(); o15 = s.cesd15.dropna()
    prev.append(dict(level="class", name="class%d" % g, n=len(s), share_n=len(s) / 1910,
                     mean_posterior=s["max_posterior"].mean(),
                     cesd11=s.cesd11.mean(), cesd13=s.cesd13.mean(), cesd15=s.cesd15.mean(),
                     obs2015=len(o15), ge10_2015=int((o15 >= 10).sum()), pct_ge10_2015=100 * (o15 >= 10).mean(),
                     obs2013=len(o13), ge10_2013=int((o13 >= 10).sum()), pct_ge10_2013=100 * (o13 >= 10).mean(),
                     env_poor=100 * (s.env_level == "差").mean(), env_mid=100 * (s.env_level == "中").mean(),
                     env_good=100 * (s.env_level == "好").mean()))
prev_df = pd.DataFrame(prev)
prev_df.round(3).to_csv(os.path.join(HERE, "preview_corrected_k3_classdesc.csv"), index=False,
                        encoding="utf-8-sig")

DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic"]
d["env_mid"] = np.where(d.env_level == "中", 1.0, np.where(d.env_level.notna(), 0.0, np.nan))
d["env_good"] = np.where(d.env_level == "好", 1.0, np.where(d.env_level.notna(), 0.0, np.nan))
d["env_trend"] = np.where(d.env_level == "中", 1.0, np.where(d.env_level == "好", 2.0,
                   np.where(d.env_level == "差", 0.0, np.nan)))
d["env10"] = d["env_score"] / 10.0
orow = []
for lab, xs in [("M1", ["env_mid", "env_good"]), ("M2", ["env_mid", "env_good"] + DEMO),
                ("M3", ["env_mid", "env_good"] + DEMO + BEH),
                ("M1_trend", ["env_trend"]), ("M2_trend", ["env_trend"] + DEMO),
                ("M3_trend", ["env_trend"] + DEMO + BEH),
                ("M1_cont", ["env10"]), ("M2_cont", ["env10"] + DEMO), ("M3_cont", ["env10"] + DEMO + BEH)]:
    dd = d.dropna(subset=["y"] + xs + ["householdID"]).copy()
    X = sm.add_constant(dd[xs].astype(float), has_constant="add")
    r = MNLogit(dd["y"].astype(int), X).fit(disp=0, maxiter=3000, method="newton",
                                            cov_type="cluster", cov_kwds={"groups": dd["householdID"]})
    for j, cl in [(0, "class2_vs_class1"), (1, "class3_vs_class1")]:
        for x in xs:
            if x not in r.params.index:
                continue
            b = float(r.params.loc[x].iloc[j]); se = float(r.bse.loc[x].iloc[j])
            orow.append(dict(model=lab, contrast=cl, term=x, n=len(dd), b=b, se=se, OR=float(np.exp(b)),
                             lo=float(np.exp(b - 1.96 * se)), hi=float(np.exp(b + 1.96 * se)),
                             p=float(r.pvalues.loc[x].iloc[j])))
pd.DataFrame(orow).round(4).to_csv(os.path.join(HERE, "preview_corrected_k3_mnlogit.csv"), index=False,
                                   encoding="utf-8-sig")
print(pd.DataFrame(rows)[["K", "LL_old", "LL_new", "BIC_old", "BIC_new", "entropy_old", "entropy_new"]]
      .round(2).to_string(index=False))
print("\nreassignment cross-tab (old x new):\n", ct)
print("n switched class:", n_flip, "of", len(mm))
print("\npreview class description:\n", prev_df.round(2).to_string(index=False))
print("\npreview MNLogit key rows:\n",
      pd.DataFrame([r for r in orow if r["term"] in ("env_good", "env10", "env_trend")
                    and r["contrast"] == "class3_vs_class1"]).round(3).to_string(index=False))
