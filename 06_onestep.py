# -*- coding: utf-8 -*-
"""One-step joint LCGA + covariate (Nagin risk) models: categorical, trend, continuous env."""
import os
import sys
import json
import importlib
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
sys.path.insert(0, UPSTREAM)
m = importlib.import_module("lcga_core")
TIMES = np.array([0.0, 2.0, 4.0])

DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic", "anx_dc014"]


def run(d, cols, label, init, n_starts=8):
    Y = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    cov = d[cols].to_numpy(float)
    r = m.fit(Y, 3, cov=cov, n_starts=n_starts, init=init, max_iter=400)
    Xcov = np.column_stack([np.ones(len(d)), cov])
    theta = m.pack(r["beta"], r["s2"], r["gamma"])
    V, _, _ = m.vcov_cluster(theta, Yf, mask, TIMES, 3, Xcov, d["householdID"].astype(str).to_numpy())
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    p = Xcov.shape[1]
    se_g = se[3 * 3:].reshape(2, p)
    print("%-18s n=%d LL=%.1f" % (label, len(d), r["ll"]))
    out = {"n": int(len(d)), "params": {}}
    for j, lab in [(0, "class2"), (1, "class3")]:
        for ci, cname in enumerate(cols):
            b = r["gamma"][j, ci + 1]
            s = se_g[j, ci + 1]
            out["params"]["%s_%s" % (cname, lab)] = dict(
                OR=float(np.exp(b)), lo=float(np.exp(b - 1.96 * s)), hi=float(np.exp(b + 1.96 * s)),
                p=float(2 * (1 - 0.5 * (1 + np.math.erf(abs(b / s) / np.sqrt(2))))),
                b=float(b), se=float(s))
    for k, v in out["params"].items():
        if k.endswith("class3"):
            print("    %-28s OR %.3f (%.3f-%.3f) p=%.4g" % (k, v["OR"], v["lo"], v["hi"], v["p"]))
    return out, r


def main():
    d = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    d = d[d["cohort_main"] == 1].copy()
    d = d[d["env_level"].notna()].copy()
    d["env_mid"] = (d["env_level"] == "中").astype(float)
    d["env_good"] = (d["env_level"] == "好").astype(float)
    d["env_trend"] = np.where(d["env_level"] == "中", 1.0, np.where(d["env_level"] == "好", 2.0, 0.0))
    d["env10"] = d["env_score"] / 10.0
    d["householdID"] = d["householdID"].astype(str).str.zfill(9)
    covs = DEMO + BEH
    base = m.fit(d[["cesd11", "cesd13", "cesd15"]].to_numpy(float), 3, n_starts=60)
    init = (base["beta"], base["s2"])
    dM1 = d.dropna(subset=["env_mid", "env_good"]).copy()
    dM2 = d.dropna(subset=["env_mid", "env_good"] + DEMO).copy()
    dM3 = d.dropna(subset=["env_mid", "env_good"] + covs).copy()
    print("n M1/M2/M3:", len(dM1), len(dM2), len(dM3))

    out = {}
    out["M1"], _ = run(dM1, ["env_mid", "env_good"], "M1 cat", init, 12)
    out["M2"], _ = run(dM2, ["env_mid", "env_good"] + DEMO, "M2 cat", init, 8)
    out["M3"], _ = run(dM3, ["env_mid", "env_good"] + covs, "M3 cat", init, 8)
    out["M1_trend"], _ = run(dM1, ["env_trend"], "M1 trend", init, 12)
    out["M2_trend"], _ = run(dM2, ["env_trend"] + DEMO, "M2 trend", init, 8)
    out["M3_trend"], _ = run(dM3, ["env_trend"] + covs, "M3 trend", init, 8)
    out["M1_cont"], _ = run(dM1, ["env10"], "M1 env10", init, 12)
    out["M2_cont"], _ = run(dM2, ["env10"] + DEMO, "M2 env10", init, 8)
    out["M3_cont"], _ = run(dM3, ["env10"] + covs, "M3 env10", init, 8)

    with open(os.path.join(HERE, "results_onestep.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved results_onestep.json")


if __name__ == "__main__":
    main()
