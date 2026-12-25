# -*- coding: utf-8 -*-
"""Cross-sectional logistic models (2011): environment score -> short sleep / depressive symptoms."""
import os
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "master2011.csv")
RES = os.path.join(BASE, "results_cross.json")

DEMO = "age2011 + female + edu_jun + edu_high + married + urban"
BEH = "smoke + drink + n_chronic"


def fit_logit(df, formula, cluster="communityID"):
    d = df.dropna(subset=[c for c in df.columns if c in formula.replace("~", "+").replace("+", " ").split()] +
                  [cluster]) if False else df
    m = smf.logit(formula, data=df).fit(disp=0, cov_type="cluster",
                                        cov_kwds={"groups": df[cluster]})
    return m


def tidy(m, terms):
    out = {}
    ci = m.conf_int()
    for t in terms:
        b, se = m.params[t], m.bse[t]
        out[t] = dict(b=float(b), se=float(se), OR=float(np.exp(b)),
                      lo=float(np.exp(ci.loc[t, 0])), hi=float(np.exp(ci.loc[t, 1])),
                      p=float(m.pvalues[t]))
    out["_n"] = int(m.nobs)
    return out


def run_outcome(d, y, cov_blocks, extra=None, label=""):
    """cov_blocks: dict modelname -> covariate string or '' """
    res = {}
    # continuous per 10 points
    for name, rhs in cov_blocks.items():
        terms = ["env10"] + ([t.strip() for t in rhs.replace("+", " ").split()] if rhs else [])
        dd = d.dropna(subset=[y] + terms + ["communityID"]).copy()
        f = "%s ~ %s" % (y, " + ".join(terms))
        m = fit_logit(dd, f)
        res[name] = tidy(m, ["env10"])
        res[name]["_formula"] = f
        print("%-32s %-9s per10: OR %.3f (%.3f-%.3f) p=%.4g  n=%d" %
              (label, name, res[name]["env10"]["OR"], res[name]["env10"]["lo"],
               res[name]["env10"]["hi"], res[name]["env10"]["p"], res[name]["_n"]))
    # categorical env (REFERENCE LEVEL = GOOD; dummies are poor-vs-good and middle-vs-good)
    for name, rhs in cov_blocks.items():
        terms = ["env_diff_vs_good", "env_mid_vs_good"] + ([t.strip() for t in rhs.replace("+", " ").split()] if rhs else [])
        dd = d.dropna(subset=[y] + terms + ["communityID"]).copy()
        m = fit_logit(dd, "%s ~ %s" % (y, " + ".join(terms)))
        cat = tidy(m, ["env_diff_vs_good", "env_mid_vs_good"])
        cat["_n"] = int(m.nobs)
        cat["_reference"] = "good"
        cat["_contrasts"] = {"env_diff_vs_good": "poor vs good",
                             "env_mid_vs_good": "middle vs good"}
        cat["_direction"] = ("OR > 1 means higher odds in the named stratum (poor or middle) "
                             "than in the good reference stratum")
        res[name + "_cat"] = cat
        print("%-32s %-9s poor-vs-good OR %.3f (%.3f-%.3f) p=%.4g | middle-vs-good OR %.3f (%.3f-%.3f) p=%.4g | n=%d" %
              (label, name,
               cat["env_diff_vs_good"]["OR"], cat["env_diff_vs_good"]["lo"],
               cat["env_diff_vs_good"]["hi"], cat["env_diff_vs_good"]["p"],
               cat["env_mid_vs_good"]["OR"], cat["env_mid_vs_good"]["lo"],
               cat["env_mid_vs_good"]["hi"], cat["env_mid_vs_good"]["p"], cat["_n"]))
        # trend: env_trend 0/1/2 (good = 2)
        dd2 = d.dropna(subset=[y, "env_trend"] + ([t.strip() for t in rhs.replace("+", " ").split()] if rhs else []) + ["communityID"]).copy()
        m2 = fit_logit(dd2, "%s ~ env_trend%s" % (y, (" + " + rhs) if rhs else ""))
        t = tidy(m2, ["env_trend"])["env_trend"]
        t["_n"] = int(m2.nobs)
        t["_coding"] = "ordinal trend: poor = 0, middle = 1, good = 2"
        t["_direction"] = "OR < 1 indicates lower odds per grade towards better environmental quality"
        res[name + "_trend"] = t
        print("%-32s %-9s trend per level OR %.3f (%.3f-%.3f) p=%.4g | n=%d" %
              (label, name, t["OR"], t["lo"], t["hi"], t["p"], t["_n"]))
    return res


def prev_by_env(d, y):
    r = {}
    for g in ["差", "中", "好"]:
        s = d.loc[d.env_level == g, y].dropna()
        r[g] = dict(n=int(len(s)), events=int(s.sum()), pct=float(s.mean() * 100))
    return r


def main():
    d = pd.read_csv(OUT, dtype={"ID": str, "k": str, "communityID": str})
    # env categorical dummies, ref = good
    # Reference stratum = good ("好"); the two dummies are poor-vs-good and middle-vs-good.
    d["env_diff_vs_good"] = np.where(d["env_level"] == "差", 1.0,
                                     np.where(d["env_level"].notna(), 0.0, np.nan))
    d["env_mid_vs_good"] = np.where(d["env_level"] == "中", 1.0,
                                    np.where(d["env_level"].notna(), 0.0, np.nan))
    d["short"] = d["sleep_short"]
    d["dep11"] = np.where(d["cesd11"].notna(), (d["cesd11"] >= 10).astype(float), np.nan)
    d["env_sd"] = (d["env_score"] - d["env_score"].mean()) / d["env_score"].std()

    out = {}
    out["_meta"] = {
        "model_definitions": {
            "short sleep outcome": {"M1": "crude", "M2": "M1 + age, sex, education, marital status, urban/rural", "M3": "M2 + smoking, drinking, chronic disease count"},
            "depression outcome": {"M1": "crude", "M2": "M1 + age, sex, education, marital status, urban/rural", "M3": "M2 + smoking, drinking, chronic disease count (NO short sleep)", "M3b": "M3 + short sleep"},
        },
        "categorical_exposure_reference": "good",
        "categorical_contrasts": {"env_diff_vs_good": "poor vs good", "env_mid_vs_good": "middle vs good"},
        "ordinal_trend_coding": "poor=0, middle=1, good=2",
    }

    # ---------- short sleep (all with valid sleep) ----------
    blocks_s = {"M1": "", "M2": DEMO, "M3": DEMO + " + " + BEH}
    out["short"] = run_outcome(d, "short", blocks_s, label="short-sleep")
    out["short_prev"] = prev_by_env(d, "short")

    # ---------- depression (all with CES-D) ----------
    blocks_d = {"M1": "", "M2": DEMO, "M3": DEMO + " + " + BEH,
                "M3b": DEMO + " + " + BEH + " + short"}
    out["dep"] = run_outcome(d, "dep11", blocks_d, label="depression")
    out["dep_prev"] = prev_by_env(d, "dep11")

    # ---------- interaction env x short sleep -> depression ----------
    need = ["dep11", "env10", "short", "communityID"] + [x.strip() for x in (DEMO + " + " + BEH).replace("+", " ").split()]
    dd = d.dropna(subset=need).copy()
    f = "dep11 ~ env10 * short + " + DEMO + " + " + BEH
    mi = smf.logit(f, data=dd).fit(disp=0, cov_type="cluster", cov_kwds={"groups": dd["communityID"]})
    out["interaction"] = dict(
        n=int(mi.nobs),
        env10=dict(OR=float(np.exp(mi.params["env10"])), lo=float(np.exp(mi.conf_int().loc["env10", 0])),
                   hi=float(np.exp(mi.conf_int().loc["env10", 1])), p=float(mi.pvalues["env10"])),
        short=dict(OR=float(np.exp(mi.params["short"])), lo=float(np.exp(mi.conf_int().loc["short", 0])),
                   hi=float(np.exp(mi.conf_int().loc["short", 1])), p=float(mi.pvalues["short"])),
        prod=dict(OR=float(np.exp(mi.params["env10:short"])),
                  lo=float(np.exp(mi.conf_int().loc["env10:short", 0])),
                  hi=float(np.exp(mi.conf_int().loc["env10:short", 1])),
                  p=float(mi.pvalues["env10:short"])))
    print("\nInteraction env10 x short on depression (n=%d): OR %.3f (%.3f-%.3f) p=%.4g" %
          (mi.nobs, out["interaction"]["prod"]["OR"], out["interaction"]["prod"]["lo"],
           out["interaction"]["prod"]["hi"], out["interaction"]["prod"]["p"]))

    # stratified env OR by short sleep status (M3 covariates)
    strat = {}
    for lab, cond in [("non_short", dd.short == 0), ("short", dd.short == 1)]:
        s = dd[cond].copy()
        m = smf.logit("dep11 ~ env10 + " + DEMO + " + " + BEH, data=s).fit(
            disp=0, cov_type="cluster", cov_kwds={"groups": s["communityID"]})
        strat[lab] = dict(n=int(m.nobs), OR=float(np.exp(m.params["env10"])),
                          lo=float(np.exp(m.conf_int().loc["env10", 0])),
                          hi=float(np.exp(m.conf_int().loc["env10", 1])),
                          p=float(m.pvalues["env10"]))
        print("  stratified %-9s OR %.3f (%.3f-%.3f) p=%.4g n=%d" %
              (lab, strat[lab]["OR"], strat[lab]["lo"], strat[lab]["hi"], strat[lab]["p"], strat[lab]["n"]))
    out["interaction_strat"] = strat

    # interaction p via LRT (likelihood ratio test) as well
    m0 = smf.logit("dep11 ~ env10 + short + " + DEMO + " + " + BEH, data=dd).fit(disp=0)
    m1 = smf.logit(f, data=dd).fit(disp=0)
    lr = 2 * (m1.llf - m0.llf)
    out["interaction"]["lrt"] = dict(stat=float(lr), df=1, p=float(1 - stats.chi2.cdf(lr, 1)))
    print("  LRT interaction: chi2=%.3f p=%.4g" % (lr, out["interaction"]["lrt"]["p"]))

    with open(RES, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("\nsaved", RES)


if __name__ == "__main__":
    main()
