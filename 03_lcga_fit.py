# -*- coding: utf-8 -*-
"""LCGA fit statistics, class parameters with cluster-robust SEs, and (optional) BLRT bootstrap."""
import os
import sys
import json
import time
import importlib
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
sys.path.insert(0, UPSTREAM)
m = importlib.import_module("lcga_core")

TIMES = np.array([0.0, 2.0, 4.0])
DATA = os.path.join(UPSTREAM, "cohort_with_env.csv")

np.set_printoptions(suppress=True)


def fit_all(Y, seed0=20261029):
    out = {}
    for K in range(1, 6):
        r = m.fit(Y, K, n_starts=80, seed=seed0 + K)
        out[K] = r
        print("K=%d LL=%.3f" % (K, r["ll"]), flush=True)
    return out


def main():
    d = pd.read_csv(DATA, encoding="utf-8-sig")
    d = d[d["cohort_main"] == 1].reset_index(drop=True)
    Y = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
    n = len(d)
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    clu = d["householdID"].astype(str).to_numpy()

    fits = fit_all(Y)
    rows = []
    post_info = {}
    for K, r in fits.items():
        met = m.metrics(r, n, K)
        post = r["post"]
        avepp = float(post.max(1).mean())
        assigned = post.argmax(1)
        per_class_avepp = [float(post[assigned == g, g].mean()) for g in range(K)]
        occ = [float((post[assigned == g, g] >= 0.8).mean()) for g in range(K)]
        rows.append(dict(K=K, LL=float(r["ll"]), AIC=float(met["AIC"]), BIC=float(met["BIC"]),
                         aBIC=float(met["aBIC"]), entropy=float(met["entropy"]),
                         min_share=float(met["最小组占比"]), avepp=avepp,
                         shares=[float(x) for x in post.mean(0)],
                         n_assigned=[int((assigned == g).sum()) for g in range(K)],
                         per_class_avepp=per_class_avepp, occ_08=occ))
        post_info[K] = dict(shares=[float(x) for x in post.mean(0)],
                            n_assigned=[int((assigned == g).sum()) for g in range(K)])
        print("K=%d AIC %.1f BIC %.1f aBIC %.1f entropy %.3f AvePP %.3f min %.3f shares %s" %
              (K, met["AIC"], met["BIC"], met["aBIC"], met["entropy"], avepp,
               met["最小组占比"], np.round(post.mean(0), 3)))

    # K=3 profile SEs (cluster-robust by household)
    r3 = fits[3]
    X0 = np.zeros((n, 0))
    theta = m.pack(r3["beta"], r3["s2"], None)
    V, A, meat = m.vcov_cluster(theta, Yf, mask, TIMES, 3, X0, clu)
    K = 3
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    se_beta = se[:2 * K].reshape(K, 2)
    se_s2 = se[2 * K:3 * K]
    from scipy import stats
    prof = []
    for g in range(3):
        b0, b1 = r3["beta"][g]
        sb0, sb1 = se_beta[g]
        pts = []
        for t in TIMES:
            mu = b0 + b1 * t
            v = np.array([1.0, t]) @ V[2 * g:2 * g + 2, 2 * g:2 * g + 2] @ np.array([1.0, t])
            se_mu = float(np.sqrt(max(v, 0)))
            pts.append(dict(t=float(t), mu=float(mu), se=float(se_mu),
                            lo=float(mu - 1.96 * se_mu), hi=float(mu + 1.96 * se_mu)))
        prof.append(dict(g=g + 1, b0=float(b0), b1=float(b1), se_b0=float(sb0), se_b1=float(sb1),
                         p_b0=float(2 * (1 - stats.norm.cdf(abs(b0 / sb0)))),
                         p_b1=float(2 * (1 - stats.norm.cdf(abs(b1 / sb1)))),
                         s2=float(r3["s2"][g]), se_s2=float(se_s2[g]),
                         share=float(r3["post"][:, g].mean()),
                         points=pts))
        print("class %d: b0 %.3f (SE %.3f) b1 %.3f (SE %.3f) p_slope %.3g s2 %.2f" %
              (g + 1, b0, sb0, b1, sb1, prof[-1]["p_b1"], r3["s2"][g]))

    # hard-classification by env group, and observed class means
    d["traj_class"] = r3["post"].argmax(1) + 1
    d["traj_prob"] = r3["post"].max(1)
    for g in range(3):
        d["p%d" % (g + 1)] = r3["post"][:, g]
    tab = pd.crosstab(d["env_level"], d["traj_class"], margins=True)
    print("\nHard-class by env:\n", tab)
    obs = []
    for g in [1, 2, 3]:
        s = d[d.traj_class == g]
        obs.append(dict(g=g, n=int(len(s)), share_assigned=float(len(s) / n),
                        cesd11=float(s.cesd11.mean()), cesd13=float(s.cesd13.mean()),
                        cesd15=float(s.cesd15.mean()),
                        n11=int(s.cesd11.notna().sum()), n13=int(s.cesd13.notna().sum()),
                        n15=int(s.cesd15.notna().sum()),
                        dep13=float(s.dep13.mean()), dep15=float(s.dep15.mean()),
                        n_ge10_2015=int((s.cesd15 >= 10).sum()),
                        pct_ge10_2015=float((s.cesd15.dropna() >= 10).mean() * 100),
                        n_ge10_2013=int((s.cesd13 >= 10).sum()),
                        pct_ge10_2013=float((s.cesd13.dropna() >= 10).mean() * 100),
                        mean_prob=float(s.traj_prob.mean())))
    for o in obs:
        print(o)

    res = dict(n=int(n), fit=rows, profile=prof, obs=obs,
               cross_env_class={str(k): {str(c): int(v) for c, v in row.items() if c != "All"}
                                for k, row in tab.drop("All").drop("All", axis=1).to_dict("index").items()},
               env_counts={str(k): int(v) for k, v in d.loc[d.env_level.notna(), "env_level"].value_counts().items()})
    with open(os.path.join(HERE, "results_lcga.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    d[["ID", "householdID", "cesd11", "cesd13", "cesd15", "env_level", "env_score",
       "traj_class", "traj_prob", "p1", "p2", "p3"]].to_csv(
        os.path.join(HERE, "traj_main_posterior.csv"), index=False, encoding="utf-8-sig")
    print("\nsaved results_lcga.json")


if __name__ == "__main__":
    main()
