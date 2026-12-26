# -*- coding: utf-8 -*-
"""Main multinomial-logistic ladder (no anxiety proxy) for the K = 4 trajectory classes
and the sensitivity analyses that use the K = 4 posterior: PM2.5, indoor temperature,
baseline CES-D-10 adjustment, urban/sex stratification, multiple imputation, IPW for
loss to follow-up, approximate classification-error correction by posterior-probability
multiple imputation, the continuous CES-D-10 endpoint and the PCA-reweighted score.

Reference outcome class 1 = moderate-decreasing; primary contrast class 4 =
high-steep rising vs class 1.  All class contrasts are stored.
"""
import os
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import MNLogit
from scipy import stats
import wmnlogit

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261223)
M_DRAWS = 100

DEMO = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
BEH = ["smoke", "drink", "n_chronic"]
ALL = DEMO + BEH
LABS = [(0, "class2"), (1, "class3"), (2, "class4")]


def load():
    d = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    t = pd.read_csv(os.path.join(HERE, "traj_main_posterior.csv"),
                    dtype={"ID": str, "householdID": str}, encoding="utf-8-sig")
    d["ID"] = d["ID"].astype(str).str.zfill(11)
    t["ID"] = t["ID"].astype(str).str.zfill(11)
    m = d.merge(t[["ID", "traj_class", "p1", "p2", "p3", "p4", "traj_prob"]], on="ID", how="left")
    m = m[m.cohort_main == 1].copy()
    m["y"] = m["traj_class"] - 1
    m["env10"] = m["env_score"] / 10.0
    m["env_mid"] = np.where(m.env_level == "中", 1.0, np.where(m.env_level.notna(), 0.0, np.nan))
    m["env_good"] = np.where(m.env_level == "好", 1.0, np.where(m.env_level.notna(), 0.0, np.nan))
    m["env_trend"] = np.where(m.env_level == "中", 1.0, np.where(m.env_level == "好", 2.0,
                       np.where(m.env_level == "差", 0.0, np.nan)))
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


def pool(fits, keys):
    """Rubin's rules pooling of (b, se) pairs."""
    out = {}
    M = len(fits)
    for k in keys:
        bs = np.array([f[k]["b"] for f in fits])
        vs = np.array([f[k]["se"] ** 2 for f in fits])
        Q = bs.mean()
        U = vs.mean()
        B = bs.var(ddof=1) if M > 1 else 0.0
        T = U + (1 + 1.0 / M) * B
        se = float(np.sqrt(T))
        lam = (1 + 1.0 / M) * B / T if T > 0 else 0.0
        df_old = (M - 1) / max(lam, 1e-12) ** 2
        tstat = Q / se
        p = float(2 * stats.t.sf(abs(tstat), df=max(df_old, 3)))
        out[k] = dict(b=float(Q), se=se, OR=float(np.exp(Q)), lo=float(np.exp(Q - 1.96 * se)),
                      hi=float(np.exp(Q + 1.96 * se)), p=p, fmi=float(lam))
    return out


def impute_once(df, cols, iters=5):
    d = df.copy()
    for c in cols:
        d[c] = d[c].astype(float)
        d[c] = d[c].fillna(d[c].mean())
    for it in range(iters):
        for c in cols:
            pred = [x for x in cols if x != c]
            X = sm.add_constant(d[pred], has_constant="add")
            r = sm.OLS(d[c], X).fit()
            mu = np.asarray(X) @ np.asarray(r.params)
            sd = np.sqrt(r.mse_resid)
            mis = df[c].isna().to_numpy()
            if mis.any():
                d.loc[mis, c] = mu[mis] + rng.normal(0, sd, size=int(mis.sum()))
    return d


def main():
    m = load()
    print("cohort", len(m), "env", int(m.env_score.notna().sum()))
    res = {}

    # ---------------- main ladder (no anxiety) ----------------
    main = {}
    main["M1"] = fit(m, ["env_mid", "env_good"])
    main["M2"] = fit(m, ["env_mid", "env_good"] + DEMO)
    main["M3"] = fit(m, ["env_mid", "env_good"] + ALL)
    main["M3_anx"] = fit(m, ["env_mid", "env_good"] + ALL + ["anx_dc014"])
    main["M1_trend"] = fit(m, ["env_trend"])
    main["M2_trend"] = fit(m, ["env_trend"] + DEMO)
    main["M3_trend"] = fit(m, ["env_trend"] + ALL)
    main["M1_cont"] = fit(m, ["env10"])
    main["M2_cont"] = fit(m, ["env10"] + DEMO)
    main["M3_cont"] = fit(m, ["env10"] + ALL)
    res["main"] = main
    for k, v in main.items():
        g = (v["params"].get("env_good_class4") or v["params"].get("env10_class4")
             or v["params"].get("env_trend_class4"))
        print("%-10s n=%d  %s" % (k, v["n"], {a: round(b, 4) for a, b in g.items()}))

    # ---------------- S4: PM2.5 / indoor temperature ----------------
    s = {}
    s["S4a_pm25"] = fit(m, ["env_mid", "env_good"] + ALL + ["pm2011"])
    s["S4b_temp"] = fit(m, ["env_mid", "env_good"] + ALL + ["therm_i026"])
    # ---------------- S5: adjust baseline CES-D continuous ----------------
    s["S5_basecesd"] = fit(m, ["env_mid", "env_good"] + ALL + ["cesd11"])
    # ---------------- S6: stratified urban / sex ----------------
    s["S6_rural"] = fit(m[m.urban == 0], ["env_mid", "env_good"] + [c for c in ALL if c != "urban"])
    s["S6_urban"] = fit(m[m.urban == 1], ["env_mid", "env_good"] + [c for c in ALL if c != "urban"])
    s["S6_male"] = fit(m[m.female == 0], ["env_mid", "env_good"] + [c for c in ALL if c != "female"])
    s["S6_female"] = fit(m[m.female == 1], ["env_mid", "env_good"] + [c for c in ALL if c != "female"])

    # ---------------- S9: sleep-aid users ----------------
    s["S9_info"] = dict(sleep_pill_sum=int(pd.to_numeric(m.sleep_pill, errors="coerce").fillna(0).sum()),
                        sleep_pill_nonzero_reported=int((pd.to_numeric(m.sleep_pill, errors="coerce").fillna(0) > 0).sum()),
                        note="CHARLS 2011 did not ask sleep-aid use for the whole sample")
    print("S9 sleep pill:", s["S9_info"])

    # ---------------- S7: multiple imputation ----------------
    imp_cols = ALL + ["pm2011"]
    dmi = m[m.y.notna()].copy()
    fits = []
    for i in range(20):
        di = impute_once(dmi[["y"] + imp_cols + ["householdID", "env_mid", "env_good"]].copy(), imp_cols)
        r = fit(di, ["env_mid", "env_good"] + ALL)
        fits.append(r["params"])
        if i == 0:
            s["S7_n"] = r["n"]
    keys7 = ["%s_%s" % (x, lab) for x in ("env_mid", "env_good") for _, lab in LABS]
    s["S7_MI"] = pool(fits, keys7)
    s["S7_MI"]["n"] = s["S7_n"]
    print("S7 MI n=%d good_class4 OR %.3f (%.3f-%.3f) p=%.4f" % (
        s["S7_n"], s["S7_MI"]["env_good_class4"]["OR"], s["S7_MI"]["env_good_class4"]["lo"],
        s["S7_MI"]["env_good_class4"]["hi"], s["S7_MI"]["env_good_class4"]["p"]))

    # ---------------- S8: IPW for loss to follow-up ----------------
    d = m[m.env_score.notna()].copy()
    d["resp"] = (d.cesd13.notna() & d.cesd15.notna()).astype(int)
    xs = ["age2011", "female", "edu_jun", "edu_high", "married", "urban", "smoke", "drink",
          "n_chronic", "cesd11", "sleep_h", "env10"]
    dd = d.dropna(subset=xs + ["resp"]).copy()
    Xr = sm.add_constant(dd[xs].astype(float), has_constant="add")
    lr = sm.Logit(dd["resp"].astype(float), Xr).fit(disp=0, maxiter=200)
    p_hat = lr.predict(Xr)
    w = 1.0 / np.clip(p_hat, 0.05, 1.0)
    w = np.minimum(w, np.percentile(w, 99))
    dd["ipw"] = w
    X = sm.add_constant(dd[["env_mid", "env_good"] + ALL].astype(float), has_constant="add").to_numpy()
    rw = wmnlogit.fit(dd["y"].astype(int).to_numpy(), X, w=dd["ipw"].to_numpy(),
                      cluster=dd["householdID"].astype(str).to_numpy())
    idx = {c: i + 1 for i, c in enumerate(["env_mid", "env_good"] + ALL)}
    s["S8_IPW"] = {"n": int(len(dd)), "resp_rate": float(dd["resp"].mean()),
                   "w_mean": float(w.mean()), "w_max": float(w.max()), "params": {}}
    for c in ["env_mid", "env_good"]:
        for j, lab in LABS:
            b = rw["params"][j, idx[c]]
            se = rw["se"][j, idx[c]]
            s["S8_IPW"]["params"][c + "_" + lab] = dict(b=float(b), se=float(se), OR=float(np.exp(b)),
                                                        lo=float(np.exp(b - 1.96 * se)),
                                                        hi=float(np.exp(b + 1.96 * se)),
                                                        p=float(rw["p"][j, idx[c]]))
    print("S8 IPW n=%d resp=%.3f w_mean=%.3f good_class4 OR %.3f (%.3f-%.3f) p=%.4f" % (
        s["S8_IPW"]["n"], s["S8_IPW"]["resp_rate"], s["S8_IPW"]["w_mean"],
        s["S8_IPW"]["params"]["env_good_class4"]["OR"], s["S8_IPW"]["params"]["env_good_class4"]["lo"],
        s["S8_IPW"]["params"]["env_good_class4"]["hi"], s["S8_IPW"]["params"]["env_good_class4"]["p"]))

    # ---------------- approximate classification-error correction: posterior-draw MI ----------------
    dp = m.dropna(subset=["y", "env_mid", "env_good"] + ALL).copy()
    P = dp[["p1", "p2", "p3", "p4"]].to_numpy(float)
    P = P / P.sum(axis=1, keepdims=True)
    M = M_DRAWS
    fits = []
    shares = []
    for i in range(M):
        u = rng.random(len(dp))[:, None]
        draw = (u > np.cumsum(P, axis=1)).sum(axis=1)
        draw = np.clip(draw, 0, 3)
        di = dp.copy()
        di["y"] = draw
        r = fit(di, ["env_mid", "env_good"] + ALL)
        fits.append(r["params"])
        shares.append(np.bincount(draw, minlength=4) / len(dp))
    corr = pool(fits, keys7)
    corr["n"] = int(len(dp))
    corr["M"] = M
    corr["seed"] = 20261223
    corr["shares"] = (np.mean(shares, axis=0)).tolist()
    corr["hard_shares"] = (np.bincount(dp["y"].astype(int), minlength=4) / len(dp)).tolist()
    s["S_corr"] = corr
    print("S_corr n=%d hard shares %s draws %s" % (len(dp), np.round(corr["hard_shares"], 3),
                                                   np.round(corr["shares"], 3)))
    print("S_corr good_class4 OR %.3f (%.3f-%.3f) p=%.4f" % (
        corr["env_good_class4"]["OR"], corr["env_good_class4"]["lo"],
        corr["env_good_class4"]["hi"], corr["env_good_class4"]["p"]))

    # ---------------- continuous CES-D at 2015 (linear endpoint) ----------------
    dc = m.dropna(subset=["cesd15"]).copy()
    out_c = {}
    for lab, xs2 in [("M1", ["env10"]), ("M3", ["env10"] + ALL)]:
        dd = dc.dropna(subset=xs2 + ["cesd15", "householdID"])
        X = sm.add_constant(dd[xs2].astype(float), has_constant="add")
        r = sm.OLS(dd["cesd15"].astype(float), X).fit(cov_type="cluster",
                                                      cov_kwds={"groups": dd["householdID"].astype(str).to_numpy()})
        out_c[lab] = dict(b=float(r.params["env10"]), se=float(r.bse["env10"]),
                          lo=float(r.params["env10"] - 1.96 * r.bse["env10"]),
                          hi=float(r.params["env10"] + 1.96 * r.bse["env10"]),
                          p=float(r.pvalues["env10"]), n=int(len(dd)))
        print("cont CESD15 %s n=%d beta=%.3f (%.3f %.3f) p=%.4f" % (
            lab, out_c[lab]["n"], out_c[lab]["b"], out_c[lab]["lo"], out_c[lab]["hi"], out_c[lab]["p"]))
    s["S3_cont_cesd15"] = out_c

    # ---------------- PCA-reweighted environmental score ----------------
    comp = m[["fuel", "water", "struct"]].dropna()
    Z = (comp - comp.mean()) / comp.std(ddof=0)
    cov = np.cov(Z.to_numpy().T)
    wv, vec = np.linalg.eigh(cov)
    v1 = vec[:, np.argmax(wv)]
    if v1.sum() < 0:
        v1 = -v1
    s["PCA"] = dict(weights=v1.tolist(), var_explained=float(wv.max() / wv.sum()))
    score = 100 * (Z.to_numpy() @ v1 - (Z.to_numpy() @ v1).min()) / ((Z.to_numpy() @ v1).max() - (Z.to_numpy() @ v1).min())
    m.loc[comp.index, "env_pca10"] = score / 10.0
    r = fit(m, ["env_pca10"] + ALL)
    s["PCA"]["fit"] = {"n": r["n"], "env_pca10_class4": r["params"]["env_pca10_class4"],
                       "env_pca10_class3": r["params"]["env_pca10_class3"],
                       "env_pca10_class2": r["params"]["env_pca10_class2"]}
    print("PCA weights", np.round(v1, 3), "var", round(s["PCA"]["var_explained"], 3),
          "OR(c4)", round(r["params"]["env_pca10_class4"]["OR"], 3),
          "p", round(r["params"]["env_pca10_class4"]["p"], 4))

    res["sens"] = s
    with open(os.path.join(HERE, "results_main2.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("saved results_main2.json")


if __name__ == "__main__":
    main()
