# -*- coding: utf-8 -*-
"""Build Table 1-3 specifications, a standalone DOCX and Source Data workbooks."""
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
        cells = [str(f["K"]), "%.1f" % f["AIC"], "%.1f" % f["BIC"], "%.1f" % f["aBIC"],
                 "%.3f" % f["entropy"], "%.3f" % f["avepp"], "%.1f" % (f["min_share"] * 100),
                 "NA", "NA"]
        rows.append(dict(type="row", cells=cells, bold=(f["K"] == 3)))
    spec = dict(
        title="Table 2 \u2002 Fit statistics of latent-class growth models with 1\u20135 classes (n = 1,910)",
        header=[["Classes", "AIC", "BIC", "aBIC", "Entropy", "AvePP", "Smallest class (%)",
                 "LMR-LRT P", "BLRT P"]],
        rows=rows,
        widths=[16, 24, 24, 24, 18, 16, 24, 20, 18],
        font=8.5,
        note=("Models were fitted to CES-D-10 scores at 2011, 2013 and 2015 with a linear latent growth form, "
              "class-specific intercepts and slopes, class-invariant residual variances, and full-information "
              "maximum likelihood (FIML) under missing at random; n = number of participants contributing at least "
              "one wave (1,910). AIC, Akaike information criterion; aBIC, sample-size-adjusted BIC; "
              "AvePP, average posterior probability of the assigned class. The three-class solution (bold) was "
              "selected on the joint basis of information criteria, entropy/AvePP, smallest class size and "
              "substantive interpretability; BIC plateaus across 4 (26,350.6) and 5 (26,350.1) classes, with 5 classes "
              "lower by only 0.5, and entropy/AvePP peak at 2 classes, so the 3-class solution rests on parsimony, class "
              "interpretability and the smallest-class criterion rather than on a clear optimum. All models used the "
              "same analytic sample (n = 1,910), the same FIML treatment and the same linear specification. NA, not "
              "computed: the Lo\u2013Mendell\u2013Rubin adjusted likelihood ratio test and the bootstrap likelihood "
              "ratio test require Mplus (not licensed in the present computing environment); these two columns are a "
              "submission-blocking item to be completed before submission."))
    return spec


def table3_spec(nums):
    m2 = nums["results_main2"]
    m = m2["main"]
    s = m2["sens"]
    onc = load("results_onestep")

    def row(model, contrast, p2, p3):
        return dict(type="row", cells=[model, contrast, fmt_or(p2), fp(p2["p"]), fmt_or(p3), fp(p3["p"])])

    rows = []
    # Model 1
    rows.append(dict(type="block", text="Model 1 (unadjusted), n = 1,855"))
    rows.append(row("", "Middle vs poor", m["M1"]["params"]["env_mid_class2"], m["M1"]["params"]["env_mid_class3"]))
    rows.append(row("", "Good vs poor", m["M1"]["params"]["env_good_class2"], m["M1"]["params"]["env_good_class3"]))
    rows.append(dict(type="block", text="Model 2 (+ age, sex, education, marital status, urban/rural), n = 1,853"))
    rows.append(row("", "Middle vs poor", m["M2"]["params"]["env_mid_class2"], m["M2"]["params"]["env_mid_class3"]))
    rows.append(row("", "Good vs poor", m["M2"]["params"]["env_good_class2"], m["M2"]["params"]["env_good_class3"]))
    rows.append(dict(type="block", text="Model 3 (+ smoking, drinking, number of chronic diseases), n = 1,852"))
    rows.append(row("", "Middle vs poor", m["M3"]["params"]["env_mid_class2"], m["M3"]["params"]["env_mid_class3"]))
    rows.append(row("", "Good vs poor", m["M3"]["params"]["env_good_class2"], m["M3"]["params"]["env_good_class3"]))
    rows.append(dict(type="block", text="Model 3 + anxiety proxy, n = 1,841"))
    rows.append(row("", "Good vs poor", m["M3_anx"]["params"]["env_good_class2"], m["M3_anx"]["params"]["env_good_class3"]))
    rows.append(dict(type="block", text="Dose\u2013response, Model 3"))
    rows.append(row("", "Trend per grade", m["M3_trend"]["params"]["env_trend_class2"],
                    m["M3_trend"]["params"]["env_trend_class3"]))
    rows.append(row("", "Per 10 points", m["M3_cont"]["params"]["env10_class2"], m["M3_cont"]["params"]["env10_class3"]))
    rows.append(dict(type="block", text="Alternative estimators of classification error, good vs poor"))
    rows.append(row("", "One-step joint model (n = 1,841)", onc["M3"]["params"]["env_good_class2"],
                    onc["M3"]["params"]["env_good_class3"]))
    rows.append(row("", "Posterior-draw imputation (n = 1,852)", s["S_corr"]["env_good_class2"],
                    s["S_corr"]["env_good_class3"]))
    spec = dict(
        title=("Table 3 \u2002 Multinomial logistic regression of depressive-symptom trajectory class on "
               "residential environmental quality"),
        header=[["Model", "Contrast", "Stable-moderate vs low-decreasing\nOR (95% CI)", "P value",
                 "Rising-high vs low-decreasing\nOR (95% CI)", "P value"]],
        rows=rows,
        widths=[16, 30, 42, 14, 42, 14],
        font=8.0,
        note=("Odds ratios (OR) with 95% confidence intervals (CI) from multinomial logistic regression with the "
              "low-decreasing class as the reference outcome and the poor stratum as the reference exposure; "
              "standard errors are cluster-robust by household. Model 2 adds age (continuous), sex, education "
              "(junior high, high school or above vs primary school or below), marital status and urban/rural "
              "residence; Model 3 further adds current smoking, alcohol use in the past year and the number of "
              "chronic diseases. The anxiety proxy is CES-D item 6 (feeling fearful). Trend per grade treats the "
              "three strata as an ordinal variable (0, 1, 2); per 10 points uses the continuous score "
              "(0\u2013100, divided by 10). The two alternative estimators address classification error of the "
              "latent classes: a one-step joint latent-class growth model with covariates entered into the class "
              "probability model, and an approximate classification-error correction based on posterior-probability "
              "multiple imputation (30 random draws from the individual posterior probability vectors, seed 20261223, "
              "combined with Rubin's rules); this is an approximation to, not an implementation of, the BCH or "
              "three-step method. Exact P values are shown; P < 0.001 is displayed as such."))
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
    pd.DataFrame(lc["fit"])[["K", "LL", "AIC", "BIC", "aBIC", "entropy", "avepp", "min_share"]].to_excel(
        xw2 := pd.ExcelWriter(os.path.join(src, "Table2_source_data.xlsx")), sheet_name="Table2", index=False)
    xw2.close()

    spec3 = specs["table3"]
    pd.DataFrame([r["cells"] for r in spec3["rows"] if r["type"] == "row"],
                 columns=["Model", "Contrast", "Class2 OR (95% CI)", "P", "Class3 OR (95% CI)", "P"]).to_excel(
        xw3 := pd.ExcelWriter(os.path.join(src, "Table3_source_data.xlsx")), sheet_name="Table3", index=False)
    xw3.close()
    print("saved source_data workbooks")


if __name__ == "__main__":
    main()
