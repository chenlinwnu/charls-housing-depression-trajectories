# -*- coding: utf-8 -*-
"""One-step joint LCGA + covariate models (K = 4, free mixing proportions via a
multinomial-logistic class-probability model with free class intercepts).

Class-probability model:  log P(c = k | X) / P(c = 1 | X) = alpha_k + X gamma_k
(k = 2, 3, 4 vs reference class 1 = moderate-decreasing), estimated jointly with the
trajectory parameters by EM (M step: weighted regression for beta/s2, Newton update for
alpha/gamma).  Class 4 (high-steep rising) vs class 1 is the primary contrast.
Standard errors: cluster-robust sandwich by household (numerical Hessian/scores).
"""
import os
import sys
import json
import time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
sys.path.insert(0, UPSTREAM)
import lcga_core as m  # noqa: E402
from scipy import stats

TIMES = m.TIMES
K = 4
DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic", "anx_dc014"]
LABS = [(0, "class2"), (1, "class3"), (2, "class4")]


def run(d, cols, label, init, n_starts=8, seed=20261226):
    Y = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    cov = d[cols].to_numpy(float)
    t0 = time.time()
    r, lls, _ = m.fit(Y, K, cov=cov, n_starts=n_starts, init=init, max_iter=1200, tol=1e-8,
                      seed=seed)
    Xcov = np.column_stack([np.ones(len(d)), cov])
    theta = m.pack(r["beta"], r["s2"], gamma=r["gamma"])
    V, A, meat = m.vcov_cluster(theta, Yf, mask, TIMES, K, Xcov,
                                d["householdID"].astype(str).to_numpy())
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    p = Xcov.shape[1]
    se_g = se[3 * K:].reshape(K - 1, p)
    eig = np.linalg.eigvalsh(A)
    if eig.min() <= 1e-4:
        print("      WARNING: near-singular Hessian (min eigenvalue %.2g); CI diagnostic only" % eig.min())
    n_best = int(np.sum(lls >= lls.max() - 1e-4))
    out = {"n": int(len(d)), "ll": float(r["ll"]), "ll_top": sorted([float(x) for x in lls], reverse=True)[:10],
           "n_starts": int(n_starts + (1 if init is not None else 0)), "n_reached_best": n_best,
           "n_iter_best": int(r["n_iter"]), "n_identifiable_ll": int(len(lls)),
           "hess_min_eig": float(eig.min()), "hess_n_positive": int((eig > 0).sum()),
           "hess_npar": int(len(theta)), "gamma": r["gamma"].tolist(), "pi": r["pi"].tolist(),
           "beta": r["beta"].tolist(), "s2": r["s2"].tolist(), "seconds": round(time.time() - t0, 1),
           "params": {}}
    print("%-20s n=%d LL=%.2f starts=%d hit=%d iters=%d hess=%.2g (%d/%d pos) %.0fs" % (
        label, len(d), r["ll"], out["n_starts"], n_best, r["n_iter"], eig.min(),
        out["hess_n_positive"], len(theta), out["seconds"]))
    for j, lab in LABS:
        for ci, cname in enumerate(cols):
            b = r["gamma"][j, ci + 1]
            s = se_g[j, ci + 1]
            z = b / s if s > 0 else np.nan
            out["params"]["%s_%s" % (cname, lab)] = dict(
                OR=float(np.exp(b)), lo=float(np.exp(b - 1.96 * s)), hi=float(np.exp(b + 1.96 * s)),
                p=float(2 * (1 - stats.norm.cdf(abs(z)))), b=float(b), se=float(s))
            if lab == "class4" and cname in ("env_good", "env10", "env_trend"):
                v = out["params"]["%s_%s" % (cname, lab)]
                print("      %-26s OR %.3f (%.3f-%.3f) p=%.4g" % (cname + "_class4", v["OR"], v["lo"],
                                                                 v["hi"], v["p"]))
    return out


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
    fp = json.load(open(os.path.join(HERE, "lcga_model_selection", "fit_params.json"),
                        encoding="utf-8"))["4"]
    init = dict(beta=np.array(fp["beta"]), s2=np.array(fp["s2"]), pi=np.array(fp["pi"]))
    dM1 = d.dropna(subset=["env_mid", "env_good"]).copy()
    dM2 = d.dropna(subset=["env_mid", "env_good"] + DEMO).copy()
    dM3 = d.dropna(subset=["env_mid", "env_good"] + covs).copy()
    print("n M1/M2/M3:", len(dM1), len(dM2), len(dM3))

    out = {}
    out["M1"] = run(dM1, ["env_mid", "env_good"], "M1 cat", init, 12, seed=20261231)
    out["M2"] = run(dM2, ["env_mid", "env_good"] + DEMO, "M2 cat", init, 8, seed=20261232)
    out["M3"] = run(dM3, ["env_mid", "env_good"] + covs, "M3 cat", init, 8, seed=20261233)
    out["M1_trend"] = run(dM1, ["env_trend"], "M1 trend", init, 12, seed=20261234)
    out["M2_trend"] = run(dM2, ["env_trend"] + DEMO, "M2 trend", init, 8, seed=20261235)
    out["M3_trend"] = run(dM3, ["env_trend"] + covs, "M3 trend", init, 8, seed=20261236)
    out["M1_cont"] = run(dM1, ["env10"], "M1 env10", init, 12, seed=20261237)
    out["M2_cont"] = run(dM2, ["env10"] + DEMO, "M2 env10", init, 8, seed=20261238)
    out["M3_cont"] = run(dM3, ["env10"] + covs, "M3 env10", init, 8, seed=20261239)

    with open(os.path.join(HERE, "results_onestep.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved results_onestep.json")


if __name__ == "__main__":
    main()
