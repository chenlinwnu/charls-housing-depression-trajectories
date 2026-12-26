# -*- coding: utf-8 -*-
"""Build Table 1-3 specifications, a standalone DOCX and Source Data workbooks (K = 4
free-pi LCGA main model; primary contrast high-steep rising class 4 vs moderate-decreasing
class 1)."""
import os
import json
import numpy as np
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
import docxkit

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def fp(p):
    return "<0.001" if p < 0.001 else "%.3f" % p


def fmt_or(d):
    return "%.2f (%.2f\u2013%.2f)" % (d["OR"], d["lo"], d["hi"])


def table1_spec(nums):
    t1 = nums["table1"]
    n = t1["n"]
    rows = []
    for r in t1["rows"]:
        if r["type"] == "cat3":
            rows.append(dict(type="row", cells=[r["label"] + ", n (%)", "", "", "", fp(r["p"])]))
            for i, lab in enumerate(["  Primary school or below", "  Junior high school", "  High school or above"]):
                rows.append(dict(type="row", cells=[lab, r["cells"]["差"][i], r["cells"]["中"][i],
                                                    r["cells"]["好"][i], ""]))
        else:
            rows.append(dict(type="row", cells=[r["label"], r["cells"]["差"], r["cells"]["中"],
                                                r["cells"]["好"], fp(r["p"])]))
    spec = dict(
        title="Table 1 \u2002 Baseline characteristics of the high-risk cohort by residential environmental quality",
        header=[["Characteristic", "Poor (n = %d)" % n["差"], "Middle (n = %d)" % n["中"],
                 "Good (n = %d)" % n["好"], "P value"]],
        rows=rows,
        widths=[62, 30, 30, 30, 22],
        font=8.5,
        note=("Values are mean \u00b1 s.d. for continuous variables and n (%) for categorical variables. "
              "P values are from one-way ANOVA (continuous) or \u03c7\u00b2 tests (categorical) across the three strata; "
              "age was also compared with the Kruskal\u2013Wallis test (P = 0.010) with the same conclusion. "
              "The environmental quality score = 100 \u00d7 mean of three equally weighted household indicators "
              "(cooking fuel, tap water and building structure), with strata defined as \u226433.33 (poor), "
              "33.34\u201366.66 (middle) and \u226566.67 (good); higher scores indicate better quality. "
              "Chronic diseases were counted from 14 self-reported conditions. "
              "Sleep duration is self-reported hours per night; all participants slept <6 h by design. "
              "Source data are provided as a Source Data file."))
    return spec


def table2_spec(nums):
    lc = nums["results_lcga"]
    rows = []
    for f in lc["fit"]:
        if f["K"] == 1 or f["VLMR_p"] is None:
            vlmr = almr = blrt = "\u2014"
        else:
            vlmr = fp(f["VLMR_p"])
            almr = fp(f["adjusted_LMR_p"])
            blrt = fp(f["BLRT_p"])
        cells = [str(f["K"]), "%.1f" % f["AIC"], "%.1f" % f["BIC"], "%.1f" % f["aBIC"],
                 "%.3f" % f["entropy"], "%.3f" % f["avepp"], "%.1f" % (f["min_share"] * 100),
                 vlmr, almr, blrt]
        rows.append(dict(type="row", cells=cells, bold=(f["K"] == 4)))
    spec = dict(
        title="Table 2 \u2002 Fit statistics of latent-class growth models with 1\u20135 classes (n = 1,910)",
        header=[["Classes", "AIC", "BIC", "aBIC", "Entropy", "AvePP", "Smallest class (%)",
                 "VLMR-LRT P", "Adjusted LMR-LRT P", "BLRT P"]],
        rows=rows,
        widths=[11, 19, 19, 19, 14, 14, 20, 16, 20, 15],
        font=7.5,
        note=("Models were fitted to CES-D-10 scores at 2011, 2013 and 2015 (t = 0, 2, 4) with a linear latent "
              "growth form, class-specific intercepts and slopes, within-class, time-invariant residual variances "
              "that were allowed to differ across classes, free mixing proportions and full-information maximum "
              "likelihood (FIML) under missing at random; n = 1,910 participants contributing at least one wave. "
              "Estimation was performed in Mplus 8.3 (TYPE = MIXTURE, ESTIMATOR = MLR) with STARTS = 1,000 200 "
              "(500 100 for K = 1); the Vuong\u2013Lo\u2013Mendell\u2013Rubin (VLMR) and adjusted Lo\u2013Mendell\u2013Rubin "
              "(LMR) likelihood ratio tests and the bootstrap likelihood ratio test (BLRT) used LRTSTARTS = 0 0 100 20 "
              "for K = 3\u20135 (0 0 40 8 for K = 2), with 1,000 bootstrap draws for K = 2\u20134 (valid draws 1,000, "
              "990, 979) and 2,000 for K = 5 (1,973 valid; 27 non-converged; local-maximum warnings in 1,113 of the "
              "1,973 valid draws). The Mplus solutions were reproduced by an independent Python implementation of the "
              "same free-proportion LCGA (all |\u0394LL| \u2264 0.0004; identical modal class assignment; "
              "relative entropy 0.556 and AvePP 0.727 for K = 4 in both). LMR and BLRT tests are not applicable to "
              "K = 1 (shown as \u2014; not applicable). The four-class solution (bold) is the final selected main model. "
              "Model selection was a joint judgement rather than a uniform optimum: K = 3 was rejected by information "
              "criteria and by the K = 4 versus K = 3 VLMR/LMR/BLRT tests (P = 0.007 / 0.008 / <0.001); K = 5 had a "
              "nominally lower BIC (26,280.1 vs 26,285.8) and a significant BLRT (P = 0.008), but its VLMR and adjusted "
              "LMR tests were not significant (P = 0.723 and 0.726), local maxima occurred in more than half of the "
              "bootstrap draws and its smallest class was 3.7% (n = 69); K = 5 was therefore judged unstable. Not all "
              "indices favour K = 4 (entropy was 0.625 at K = 5 and 0.587 at K = 2 versus 0.556 at K = 4), so the "
              "choice rests on the combination of information criteria, the K = 4 versus K = 3 tests, class size and "
              "stability. AIC, Akaike information criterion; BIC, Bayesian information criterion; aBIC, sample-size-adjusted "
              "BIC; AvePP, average posterior probability of the assigned class; LMR, Lo\u2013Mendell\u2013Rubin; "
              "BLRT, bootstrap likelihood ratio test."))
    return spec


def table3_spec(nums):
    m2 = nums["results_main2"]
    m = m2["main"]
    s = m2["sens"]
    onc = load("results_onestep")

    def row(model, contrast, p4):
        return dict(type="row", cells=[model, contrast, fmt_or(p4), fp(p4["p"])])

    rows = []
    rows.append(dict(type="block", text="Model 1 (unadjusted), n = 1,855"))
    rows.append(row("", "Middle vs poor", m["M1"]["params"]["env_mid_class4"]))
    rows.append(row("", "Good vs poor", m["M1"]["params"]["env_good_class4"]))
    rows.append(dict(type="block", text="Model 2 (+ age, sex, education, marital status, urban/rural), n = 1,853"))
    rows.append(row("", "Middle vs poor", m["M2"]["params"]["env_mid_class4"]))
    rows.append(row("", "Good vs poor", m["M2"]["params"]["env_good_class4"]))
    rows.append(dict(type="block", text="Model 3 (+ smoking, drinking, number of chronic diseases), n = 1,852"))
    rows.append(row("", "Middle vs poor", m["M3"]["params"]["env_mid_class4"]))
    rows.append(row("", "Good vs poor", m["M3"]["params"]["env_good_class4"]))
    rows.append(dict(type="block", text="Model 3 + anxiety proxy, n = 1,841"))
    rows.append(row("", "Good vs poor", m["M3_anx"]["params"]["env_good_class4"]))
    rows.append(dict(type="block", text="Dose\u2013response, Model 3"))
    rows.append(row("", "Trend per grade", m["M3_trend"]["params"]["env_trend_class4"]))
    rows.append(row("", "Per 10 points", m["M3_cont"]["params"]["env10_class4"]))
    rows.append(dict(type="block", text="Alternative estimators of classification error, good vs poor"))
    rows.append(row("", "One-step joint model, exploratory (n = 1,841)\u2020", onc["M3"]["params"]["env_good_class4"]))
    rows.append(row("", "Posterior-draw imputation (n = 1,852)", s["S_corr"]["env_good_class4"]))
    spec = dict(
        title=("Table 3 \u2002 Multinomial logistic regression of the high-steep rising trajectory class "
               "(versus the moderate-decreasing reference class) on residential environmental quality"),
        header=[["Model", "Contrast", "High-steep rising vs moderate-decreasing\nOR (95% CI)", "P value"]],
        rows=rows,
        widths=[42, 30, 62, 20],
        font=8.0,
        note=("Odds ratios (OR) with 95% confidence intervals (CI) from multinomial logistic regression of the "
              "K = 4 free-proportion latent-class trajectory assignment (modal class from the main model) on "
              "baseline environmental quality, with the moderate-decreasing class (class 1; the largest class, "
              "43.7%) as the reference outcome, the high-steep rising class (class 4) as the primary "
              "contrast in the selected four-class model, and the poor stratum as the reference exposure. Contrasts for the very-low decreasing "
              "class (class 2) and the high-rising class (class 3) versus class 1 are reported in the Source Data "
              "and supplement. Standard errors are cluster-robust by household. Model 2 adds age (continuous), sex, "
              "education (junior high, high school or above vs primary school or below), marital status and "
              "urban/rural residence; Model 3 further adds current smoking, alcohol use in the past year and the "
              "number of chronic diseases. The anxiety proxy is CES-D item 6 (feeling fearful). Trend per grade "
              "treats the three strata as an ordinal variable (0, 1, 2); per 10 points uses the continuous score "
              "(0\u2013100, divided by 10). The two alternative estimators address classification error: a one-step "
              "joint latent-class growth model in which covariates (including a free class intercept) enter the "
              "class-probability model, and an approximate classification-error correction based on posterior-probability "
              "multiple imputation (100 random draws from the individual posterior probability vectors, seed "
              "20261223, combined with Rubin's rules); this is an approximation to, not an implementation of, the "
              "BCH or ML3 method. \u2020 The one-step estimate is an exploratory numerical estimate: with the anxiety proxy in the "
              "class-probability model the covariance was near-singular (smallest Hessian eigenvalue \u22482.3\u00d710\u207b\u2078; "
              "the trend and continuous specifications each had one non-positive eigenvalue), and Mplus 8.3 one-step fits did not "
              "converge to a stable non-degenerate solution; its interval is diagnostic only. Exact P values are shown; P < 0.001 "
              "is displayed as such."))
    return spec


def main():
    nums = load("numbers")
    specs = {"table1": table1_spec(nums), "table2": table2_spec(nums), "table3": table3_spec(nums)}

    out = os.path.join(HERE, "tables")
    os.makedirs(out, exist_ok=True)
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(1.9)
    for k in ["table1", "table2", "table3"]:
        docxkit.add_three_line(doc, specs[k])
    doc.save(os.path.join(out, "Tables_1-3.docx"))
    print("saved tables/Tables_1-3.docx")

    # ---------- source data workbook ----------
    src = os.path.join(HERE, "source_data")
    os.makedirs(src, exist_ok=True)
    with pd.ExcelWriter(os.path.join(src, "Table1_source_data.xlsx")) as xw:
        t1 = nums["table1"]
        rows = []
        for r in t1["rows"]:
            if r["type"] == "cat3":
                for i, lab in enumerate(["Primary school or below", "Junior high", "High school or above"]):
                    rows.append(dict(Characteristic="Education: " + lab,
                                     Poor=r["cells"]["差"][i], Middle=r["cells"]["中"][i],
                                     Good=r["cells"]["好"][i], P_value=r["p"]))
            else:
                rows.append(dict(Characteristic=r["label"], Poor=r["cells"]["差"], Middle=r["cells"]["中"],
                                 Good=r["cells"]["好"], P_value=r["p"]))
        pd.DataFrame(rows).to_excel(xw, sheet_name="Table1", index=False)

    lc = nums["results_lcga"]
    t2 = pd.DataFrame(lc["fit"])
    cols = ["K", "LL", "AIC", "BIC", "aBIC", "entropy", "avepp", "min_share", "n_assigned", "shares",
            "npar", "n", "VLMR_stat", "VLMR_p", "adjusted_LMR_stat", "adjusted_LMR_p",
            "BLRT_stat", "BLRT_p", "BLRT_boot_ok", "BLRT_boot_requested", "BLRT_nonconverged",
            "BLRT_localmax_flag_n", "mplus_LL", "mplus_dLL", "mplus_assigned", "mplus_assigned_match_python"]
    t2 = t2[[c for c in cols if c in t2.columns]]
    with pd.ExcelWriter(os.path.join(src, "Table2_source_data.xlsx")) as xw:
        t2.to_excel(xw, sheet_name="Table2_fit", index=False)
        pd.DataFrame([
            dict(Item="Software", Value="Mplus 8.3 (TYPE=MIXTURE, ESTIMATOR=MLR)"),
            dict(Item="FIML", Value="yes; all 1,910 participants with >=1 wave"),
            dict(Item="Mixing proportions", Value="free (class-specific intercepts)"),
            dict(Item="STARTS", Value="1000 200 (K=2-5); 500 100 (K=1)"),
            dict(Item="LRTSTARTS", Value="0 0 100 20 (K=3-5); 0 0 40 8 (K=2)"),
            dict(Item="BLRT draws", Value="1000 (K=2-4); 2000 (K=5)"),
            dict(Item="K=4 vs 3", Value="VLMR P=0.0073; adjusted LMR P=0.0083; BLRT P<0.0001"),
            dict(Item="K=5", Value="BIC 26280.1 (lower by 5.7); adjusted LMR P=0.7264; local maxima 1113/1973; smallest class 3.7% (n=69)")
        ]).to_excel(xw, sheet_name="Table2_notes", index=False)

    # Table 3 source data: primary contrast + all other class contrasts
    def block_rows(model, label, params, n):
        out_ = []
        for x in ("env_mid", "env_good", "env_trend", "env10"):
            for j, cl in [(2, "class2"), (3, "class3"), (4, "class4")]:
                k = "%s_%s" % (x, cl)
                if k in params:
                    v = params[k]
                    out_.append(dict(Model=model, n=n, Exposure=x, Class="class%d" % j,
                                     OR=v["OR"], lo=v["lo"], hi=v["hi"], p=v["p"],
                                     Primary_contrast=(j == 4 and x in ("env_mid", "env_good"))))
        return out_

    m2 = nums["results_main2"]
    m = m2["main"]
    s = m2["sens"]
    onc = load("results_onestep")
    sd = []
    for key, lab in [("M1", "Model 1 (crude)"), ("M2", "Model 2 (+demographics)"),
                     ("M3", "Model 3 (+behaviours)"), ("M3_anx", "Model 3 + anxiety proxy")]:
        sd += block_rows(lab, None, m[key]["params"], m[key]["n"])
    for key, lab in [("M3_trend", "Model 3 trend per grade"), ("M3_cont", "Model 3 per 10 points")]:
        for j, cl in [(2, "class2"), (3, "class3"), (4, "class4")]:
            for x in ("env_trend", "env10"):
                k = "%s_%s" % (x, cl)
                if k in m[key]["params"]:
                    v = m[key]["params"][k]
                    sd.append(dict(Model=lab, n=m[key]["n"], Exposure=x, Class="class%d" % j,
                                   OR=v["OR"], lo=v["lo"], hi=v["hi"], p=v["p"],
                                   Primary_contrast=(j == 4)))
    sd += block_rows("One-step joint model (exploratory; near-singular covariance)", None, onc["M3"]["params"], onc["M3"]["n"])
    for x in ("env_mid", "env_good"):
        for j in (2, 3, 4):
            v = s["S_corr"]["%s_class%d" % (x, j)]
            sd.append(dict(Model="Posterior-draw imputation (M=100)", n=s["S_corr"]["n"], Exposure=x,
                           Class="class%d" % j, OR=v["OR"], lo=v["lo"], hi=v["hi"], p=v["p"],
                           Primary_contrast=(j == 4)))
    sd_df = pd.DataFrame(sd)
    with pd.ExcelWriter(os.path.join(src, "Table3_source_data.xlsx")) as xw:
        sd_df.to_excel(xw, sheet_name="All_class_contrasts", index=False)
        sd_df[sd_df.Primary_contrast].to_excel(xw, sheet_name="Primary_class4_vs_class1", index=False)
        pd.DataFrame([
            dict(Item="Reference class", Value="class 1 Moderate-decreasing (43.7%, n=999 assigned)"),
            dict(Item="Primary contrast", Value="class 4 High-steep rising (12.1%, n=169 assigned) vs class 1"),
            dict(Item="Reference exposure", Value="poor environmental quality"),
            dict(Item="Class shares", Value="0.437 / 0.089 / 0.353 / 0.121"),
            dict(Item="Posterior-draw correction", Value="M=100 draws, seed 20261223, Rubin's rules"),
            dict(Item="One-step model", Value="exploratory numerical estimate; near-singular covariance (smallest Hessian eigenvalue ~2.3e-8); CI diagnostic only; Mplus 8.3 one-step fits did not converge to a stable non-degenerate solution"),
        ]).to_excel(xw, sheet_name="Notes", index=False)
    print("saved source_data workbooks")


if __name__ == "__main__":
    main()
