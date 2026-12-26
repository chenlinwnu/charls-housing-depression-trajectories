# -*- coding: utf-8 -*-
"""K = 1-5 LCGA fit statistics (free mixing proportions), Mplus 8.3 LMR-LRT/BLRT,
K = 4 class parameters with household cluster-robust SEs, and the K = 4 posterior.

Primary model (frozen 2026-12-26): free-pi K = 4 linear LCGA, n = 1,910, FIML.
Inputs: upstream/cohort_with_env.csv; lcga_model_selection/fit_params.json (free-pi
solutions verified against Mplus 8.3) and lcga_model_selection/mplus_*.csv.
Outputs: results_lcga.json, traj_main_posterior.csv (p1-p4), and
lcga_model_selection/posterior_k4.csv.
"""
import os
import sys
import json
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
sys.path.insert(0, UPSTREAM)
import lcga_core as m  # noqa: E402

SEL = os.path.join(HERE, "lcga_model_selection")
DATA = os.path.join(UPSTREAM, "cohort_with_env.csv")
TIMES = m.TIMES
K_MAIN = 4

# Frozen labels (decided from K = 4 model-predicted means, observed means and threshold crossing)
LABELS = {
    1: dict(en="Moderate-decreasing", zh="中低起点下降类",
            short_en="Moderate-decreasing", short_zh="中低起点下降"),
    2: dict(en="Very-low slowly decreasing", zh="极低起点缓慢下降类",
            short_en="Very-low decreasing", short_zh="极低起点缓降"),
    3: dict(en="High-rising", zh="较高起点上升类",
            short_en="High-rising", short_zh="较高起点上升"),
    4: dict(en="High-steep rising", zh="较高起点快速上升类",
            short_en="High-steep rising", short_zh="较高起点快速上升"),
}


def fit_rows():
    """K = 1-5 fit statistics from the verified free-pi runs + Mplus TECH11/TECH14."""
    fs = pd.read_csv(os.path.join(SEL, "fit_summary.csv"))
    mp = pd.read_csv(os.path.join(SEL, "mplus_fit_summary.csv"), encoding="utf-8-sig")
    lr = pd.read_csv(os.path.join(SEL, "mplus_lmr_blrt_summary.csv"), encoding="utf-8-sig")
    lr = lr.set_index("K")
    rows = []
    for _, r in fs.iterrows():
        K = int(r["K"])
        row = dict(K=K, LL=float(r["LL"]), AIC=float(r["AIC"]), BIC=float(r["BIC"]),
                   aBIC=float(r["aBIC"]), entropy=float(r["entropy"]),
                   avepp=float(r["AvePP"]), min_share=float(r["min_class_share"]),
                   shares=[float(x) for x in json.loads(r["pi"])],
                   n_assigned=[int(x) for x in json.loads(r["assigned_n"])],
                   per_class_avepp=[float(x) for x in json.loads(r["per_class_AvePP"])],
                   occ_08=[float(x) for x in json.loads(r["occ_ge_0_8"])],
                   npar=int(r["npar"]), n=int(r["n"]),
                   n_starts=int(r["n_starts"]), n_starts_reached_best=int(r["n_starts_reached_best"]),
                   repl_starts=int(r["repl_starts"]), repl_reached_best=int(r["repl_reached_best"]),
                   hess_min_eig=float(r["hess_min_eig"]) if not pd.isna(r["hess_min_eig"]) else None)
        if K >= 2 and K in lr.index:
            t = lr.loc[K]
            row.update(dict(
                VLMR_stat=float(t["VLMR_LRT_2deltaLL"]), VLMR_p=float(t["VLMR_p"]),
                adjusted_LMR_stat=float(t["adjusted_LMR_LRT_value"]),
                adjusted_LMR_p=float(t["adjusted_LMR_LRT_p"]),
                BLRT_stat=float(t["BLRT_2deltaLL"]), BLRT_p=float(t["BLRT_p"]),
                BLRT_boot_ok=float(t["BLRT_boot_ok"]),
                BLRT_boot_requested=float(t["BLRT_boot_requested"]),
                BLRT_nonconverged=int(t["boot_nonconverged"]) if not pd.isna(t["boot_nonconverged"]) else 0,
                BLRT_localmax_flag_n=int(t["boot_localmax_flag_n"]) if not pd.isna(t["boot_localmax_flag_n"]) else 0,
                mplus_file=str(t["file"])))
        else:
            row.update(dict(VLMR_stat=None, VLMR_p=None, adjusted_LMR_stat=None, adjusted_LMR_p=None,
                            BLRT_stat=None, BLRT_p=None, BLRT_boot_ok=None,
                            BLRT_boot_requested=None, BLRT_nonconverged=None,
                            BLRT_localmax_flag_n=None, mplus_file=None))
        rows.append(row)
    # cross-check Python vs Mplus log-likelihoods and parameter counts
    for row in rows:
        q = mp.loc[mp["K"] == row["K"]].iloc[0]
        row["mplus_LL"] = float(q["LL"])
        row["mplus_dLL"] = abs(row["LL"] - float(q["LL"]))
        assert row["mplus_dLL"] < 0.001, row["K"]
        row["mplus_assigned"] = json.loads(q["assigned_n"])
        row["mplus_assigned_match_python"] = bool(row["mplus_assigned"] == row["n_assigned"])
    return rows


def main():
    d = pd.read_csv(DATA, encoding="utf-8-sig")
    d = d[d["cohort_main"] == 1].reset_index(drop=True)
    Y = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
    n = len(d)
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    clu = d["householdID"].astype(str).to_numpy()
    assert n == 1910

    params = json.load(open(os.path.join(SEL, "fit_params.json"), encoding="utf-8"))
    fp = params[str(K_MAIN)]
    r = m.fit_from_params(Y, K_MAIN, fp["beta"], fp["s2"], fp["pi"])
    post = r["post"]
    assigned = post.argmax(1)
    assert np.allclose(np.sort(np.unique(assigned)), np.arange(K_MAIN))
    print("K=4 LL %.4f  pi %s  assigned %s" % (
        r["ll"], np.round(post.mean(0), 4).tolist(), np.bincount(assigned, minlength=K_MAIN).tolist()))

    # ---------- profile parameters (cluster-robust SE by household) ----------
    theta = m.pack(fp["beta"], fp["s2"], pi=fp["pi"])
    V, A, meat = m.vcov_cluster(theta, Yf, mask, TIMES, K_MAIN, np.zeros((n, 0)), clu)
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    se_beta = se[:2 * K_MAIN].reshape(K_MAIN, 2)
    se_s2 = se[2 * K_MAIN:3 * K_MAIN]
    hess_eig = np.linalg.eigvalsh(A)
    assert (hess_eig > 0).all(), "Hessian of -logL not positive definite"
    prof = []
    for g in range(K_MAIN):
        b0, b1 = fp["beta"][g]
        sb0, sb1 = se_beta[g]
        pts = []
        for t in TIMES:
            mu = b0 + b1 * t
            v = np.array([1.0, t]) @ V[2 * g:2 * g + 2, 2 * g:2 * g + 2] @ np.array([1.0, t])
            se_mu = float(np.sqrt(max(v, 0)))
            pts.append(dict(t=float(t), mu=float(mu), se=se_mu,
                            lo=float(mu - 1.96 * se_mu), hi=float(mu + 1.96 * se_mu)))
        prof.append(dict(g=g + 1, label=LABELS[g + 1]["en"], label_zh=LABELS[g + 1]["zh"],
                         b0=float(b0), b1=float(b1), se_b0=float(sb0), se_b1=float(sb1),
                         p_b0=float(2 * (1 - stats.norm.cdf(abs(b0 / sb0)))),
                         p_b1=float(2 * (1 - stats.norm.cdf(abs(b1 / sb1)))),
                         s2=float(fp["s2"][g]), se_s2=float(se_s2[g]),
                         share=float(post[:, g].mean()), points=pts))
        print("class %d %-28s pi %.3f  b0 %.3f (%.3f)  b1 %.3f (%.3f) p=%.3g  s2 %.2f (%.2f)" % (
            g + 1, LABELS[g + 1]["en"], prof[-1]["share"], b0, sb0, b1, sb1, prof[-1]["p_b1"],
            fp["s2"][g], se_s2[g]))

    # ---------- observed class summaries ----------
    d["traj_class"] = assigned + 1
    d["traj_prob"] = post.max(1)
    for g in range(K_MAIN):
        d["p%d" % (g + 1)] = post[:, g]
    obs = []
    for g in range(1, K_MAIN + 1):
        s = d[d.traj_class == g]
        c15 = s["cesd15"].dropna()
        c13 = s["cesd13"].dropna()
        obs.append(dict(
            g=g, label=LABELS[g]["en"], label_zh=LABELS[g]["zh"], n=int(len(s)),
            share_assigned=float(len(s) / n),
            cesd11=float(s.cesd11.mean()), cesd13=float(s.cesd13.mean()), cesd15=float(s.cesd15.mean()),
            n11=int(s.cesd11.notna().sum()), n13=int(s.cesd13.notna().sum()),
            n15=int(s.cesd15.notna().sum()),
            dep13=float(s.dep13.mean()), dep15=float(s.dep15.mean()),
            n_ge10_2013=int((c13 >= 10).sum()), pct_ge10_2013=float((c13 >= 10).mean() * 100),
            n_ge10_2015=int((c15 >= 10).sum()), pct_ge10_2015=float((c15 >= 10).mean() * 100),
            mean_prob=float(s.traj_prob.mean()),
            avepp=float(post[assigned == g - 1, g - 1].mean()),
            occ_ge_0_8=float((post[assigned == g - 1, g - 1] >= 0.8).mean()),
            max_prob_median=float(s.traj_prob.median())))
        print(obs[-1])

    tab = pd.crosstab(d["env_level"], d["traj_class"])
    cross = {}
    for lv in ["差", "中", "好"]:
        cross[lv] = {str(c): int(tab.loc[lv, c]) for c in range(1, K_MAIN + 1)}
    env_counts = {str(k): int(v) for k, v in d.loc[d.env_level.notna(), "env_level"].value_counts().items()}

    fit = fit_rows()
    assert fit[K_MAIN - 1]["mplus_assigned"] == [999, 146, 596, 169]
    assert np.bincount(assigned, minlength=K_MAIN).tolist() == fit[K_MAIN - 1]["n_assigned"]

    res = dict(
        n=int(n), model=dict(
            K=K_MAIN, name="free-pi linear LCGA (3 waves, t = 0/2/4; within-class, time-invariant "
                          "residual variances that were allowed to differ across classes; FIML)",
            seed="verified multi-start EM (lcga_model_selection/run_fit.py); Mplus 8.3 cross-check",
            reference_class=1, primary_contrast="class 4 (high-steep rising) vs class 1 (moderate-decreasing)"),
        labels={str(k): v for k, v in LABELS.items()},
        fit=fit,
        profile=prof,
        obs=obs,
        cross_env_class=cross,
        env_counts=env_counts,
        agreement=dict(
            mplus_model_ll=fit[K_MAIN - 1]["mplus_LL"], python_ll=float(r["ll"]),
            abs_dLL=fit[K_MAIN - 1]["mplus_dLL"],
            assigned_counts_python=np.bincount(assigned, minlength=K_MAIN).tolist(),
            assigned_counts_mplus=fit[K_MAIN - 1]["mplus_assigned"],
            same_assigned_counts=bool(fit[K_MAIN - 1]["mplus_assigned"] ==
                                      np.bincount(assigned, minlength=K_MAIN).tolist()),
            hessian_min_eig=float(hess_eig.min()), hessian_n_positive=int((hess_eig > 0).sum()),
            hessian_npar=int(len(theta))))
    with open(os.path.join(HERE, "results_lcga.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    out = d[["ID", "householdID", "cesd11", "cesd13", "cesd15", "env_level", "env_score",
             "traj_class", "traj_prob", "p1", "p2", "p3", "p4"]]
    out.to_csv(os.path.join(HERE, "traj_main_posterior.csv"), index=False, encoding="utf-8-sig")
    # evidence copy for the model-selection folder
    ev = pd.DataFrame(dict(ID=d["ID"].astype(str), cesd11=d.cesd11, cesd13=d.cesd13, cesd15=d.cesd15,
                           class_modal=d["traj_class"].astype(int), max_posterior=d["traj_prob"],
                           post_class1=post[:, 0], post_class2=post[:, 1],
                           post_class3=post[:, 2], post_class4=post[:, 3]))
    ev.to_csv(os.path.join(SEL, "posterior_k4.csv"), index=False, encoding="utf-8-sig")
    print("saved results_lcga.json, traj_main_posterior.csv, posterior_k4.csv")


if __name__ == "__main__":
    main()
