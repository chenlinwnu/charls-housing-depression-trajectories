# -*- coding: utf-8 -*-
"""Build Figure 1-5 Source Data workbooks (one workbook per figure, one sheet per panel).

Every value plotted or printed in a figure is listed with outcome, contrast direction,
model, sample size, estimate, 95% CI and exact P value.
"""
import os
import json
import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
SD = os.path.join(HERE, "source_data")
os.makedirs(SD, exist_ok=True)

CLS_LAB = {1: "Moderate-decreasing", 2: "Very-low slowly decreasing", 3: "High-rising", 4: "High-steep rising"}


def load(name):
    with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def fp(p):
    return "<0.001" if p < 0.001 else "%.3f" % p


def fmt_sheets(path, widths):
    wb = load_workbook(path)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for i, w in enumerate(widths.get(ws.title, []), start=1):
            ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w
        for c in ws[1]:
            c.font = c.font.copy(bold=True)
    wb.save(path)


# ==========================================================================
# Figure 1: design timeline, sequential flow S0-S6, analytic samples
# ==========================================================================
def fig1():
    flow = pd.read_csv(os.path.join(HERE, "upstream", "flow.csv"), encoding="utf-8-sig")
    tl = pd.DataFrame([
        dict(Wave="Wave 1", Year=2011, Assessment="Residential environmental quality score; sleep duration; CES-D-10", Role="Baseline exposure and outcome"),
        dict(Wave="Wave 2", Year=2013, Assessment="CES-D-10", Role="Follow-up outcome (2 years after baseline)"),
        dict(Wave="Wave 3", Year=2015, Assessment="CES-D-10", Role="Follow-up outcome (4 years after baseline)"),
    ])
    fl = flow.rename(columns={"步骤": "Step", "人数": "n", "较上一步减少": "Excluded_from_previous_step"})
    fl["Step_code"] = fl["Step"].str.extract(r"^(S\d)")
    fl["Excluded_percent_of_previous"] = [
        np.nan if pd.isna(x) else round(100 * x / prev, 2)
        for x, prev in zip(fl["Excluded_from_previous_step"], fl["n"].shift(1))
    ]
    fl = fl[["Step_code", "Step", "n", "Excluded_from_previous_step", "Excluded_percent_of_previous"]]
    fl.columns = ["Step", "Description", "n", "Excluded_from_previous_step", "Excluded_percent_of_previous_step"]
    samples = pd.DataFrame([
        dict(Sample="High-risk cohort (S3)", Definition="Baseline short sleep (<6 h) and CES-D-10 <10; sleep duration in (0, 14] h; CES-D-10 complete", n=1910, Used_in="Latent-class growth model (FIML, all 1,910)"),
        dict(Sample="Both follow-ups available (S6)", Definition="CES-D-10 observed at 2013 and 2015", n=1193, Used_in="Descriptive complete-case sample; not a requirement for LCGA"),
        dict(Sample="2013 follow-up observed (S4)", Definition="High-risk cohort with CES-D-10 at 2013", n=1460, Used_in="Descriptive"),
        dict(Sample="2015 follow-up observed (S5)", Definition="High-risk cohort with CES-D-10 at 2015", n=1405, Used_in="Descriptive; post hoc continuous outcome"),
        dict(Sample="Environmental score available", Definition="High-risk cohort with all three household indicators (fuel, water, building structure)", n=1855, Used_in="Environmental-score models"),
        dict(Sample="Environmental stratum: poor", Definition="Environmental score <= 33.33", n=487, Used_in="Reference exposure stratum in multinomial models"),
        dict(Sample="Environmental stratum: middle", Definition="Environmental score 33.34-66.66", n=439, Used_in="Exposure stratum"),
        dict(Sample="Environmental stratum: good", Definition="Environmental score >= 66.67", n=929, Used_in="Exposure stratum"),
        dict(Sample="Model 1 (multinomial)", Definition="Crude; environmental score available", n=1855, Used_in="Table 3, Figure 4b"),
        dict(Sample="Model 2 (multinomial)", Definition="Model 1 + demographics (age, sex, education, marital status, urban/rural)", n=1853, Used_in="Table 3, Figure 4b"),
        dict(Sample="Model 3 (multinomial)", Definition="Model 2 + smoking, drinking, chronic disease count", n=1852, Used_in="Table 3, Figure 4b; main analysis"),
        dict(Sample="Model 3 + anxiety proxy", Definition="Model 3 + CES-D item 6 (feeling fearful)", n=1841, Used_in="Table 3, secondary specification"),
    ])
    path = os.path.join(SD, "Figure1_source_data.xlsx")
    with pd.ExcelWriter(path) as xw:
        tl.to_excel(xw, sheet_name="Panel_a_Timeline", index=False)
        fl.to_excel(xw, sheet_name="Panel_b_Flow_S0_S6", index=False)
        samples.to_excel(xw, sheet_name="Analytic_samples", index=False)
    fmt_sheets(path, {"Panel_a_Timeline": [10, 8, 62, 44], "Panel_b_Flow_S0_S6": [8, 60, 10, 22, 24],
                      "Analytic_samples": [34, 80, 8, 48]})
    return path


# ==========================================================================
# Figure 2: cross-sectional models, prevalence, interaction
# ==========================================================================
def fig2():
    cr = load("results_cross")

    def rows_for(outcome, label):
        block = cr[outcome]
        rows = []
        mods = ["M1", "M2", "M3"] + (["M3b"] if outcome == "dep" else [])
        for m in mods:
            r = block[m]["env10"]
            rows.append(dict(Outcome=label, Contrast="per 10-point increase in environmental quality score",
                             Model=m, n=block[m]["_n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"],
                             P_value=r["p"], P_display=fp(r["p"]), Reference_or_coding="continuous score (0-100)/10"))
        cat = block["M3_cat"]
        assert cat["_reference"] == "good"
        for contrast, key in [("middle vs good", "env_mid_vs_good"), ("poor vs good", "env_diff_vs_good")]:
            r = cat[key]
            rows.append(dict(Outcome=label, Contrast=contrast, Model="M3", n=cat["_n"], OR=r["OR"],
                             CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"], P_display=fp(r["p"]),
                             Reference_or_coding="reference = good; OR > 1 = higher odds than good"))
        tr = block["M3_trend"]
        rows.append(dict(Outcome=label, Contrast="ordinal trend, poor -> middle -> good", Model="M3",
                         n=tr["_n"], OR=tr["OR"], CI_low=tr["lo"], CI_high=tr["hi"], P_value=tr["p"],
                         P_display=fp(tr["p"]), Reference_or_coding="ordinal 0=poor, 1=middle, 2=good; OR < 1 = lower odds per grade"))
        return pd.DataFrame(rows)

    a = rows_for("short", "Short sleep (<6 h)")
    b = rows_for("dep", "Depressive symptoms (CES-D-10 >= 10)")

    prev = []
    for outcome, label in [("short", "Short sleep (<6 h)"), ("dep", "Depressive symptoms (CES-D-10 >= 10)")]:
        for g_zh, g_en in [("差", "poor"), ("中", "middle"), ("好", "good")]:
            v = cr[outcome + "_prev"][g_zh]
            prev.append(dict(Outcome=label, Stratum=g_en, n=v["n"], Events=v["events"],
                             Prevalence_percent=v["pct"]))
    prev = pd.DataFrame(prev)

    it = cr["interaction"]
    inter = pd.DataFrame([
        dict(Outcome="Depressive symptoms (CES-D-10 >= 10)", Term="Environmental score per 10 points (main effect at short sleep = 0)",
             Model="Model 3 + short sleep", n=it["n"], OR=it["env10"]["OR"], CI_low=it["env10"]["lo"],
             CI_high=it["env10"]["hi"], P_value=it["env10"]["p"]),
        dict(Outcome="Depressive symptoms (CES-D-10 >= 10)", Term="Short sleep",
             Model="Model 3 + short sleep", n=it["n"], OR=it["short"]["OR"], CI_low=it["short"]["lo"],
             CI_high=it["short"]["hi"], P_value=it["short"]["p"]),
        dict(Outcome="Depressive symptoms (CES-D-10 >= 10)", Term="Environmental score x short sleep (product term)",
             Model="Model 3 + short sleep", n=it["n"], OR=it["prod"]["OR"], CI_low=it["prod"]["lo"],
             CI_high=it["prod"]["hi"], P_value=it["prod"]["p"]),
    ])
    lrt = pd.DataFrame([dict(Test="Likelihood-ratio test for product term", Chi2=it["lrt"]["stat"],
                             df=it["lrt"]["df"], P_value=it["lrt"]["p"], n=it["n"])])
    strat = pd.DataFrame([
        dict(Outcome="Depressive symptoms (CES-D-10 >= 10)", Stratum=lab,
             Contrast="per 10-point increase in environmental quality score",
             Model="Model 3 covariates, stratified", n=cr["interaction_strat"][lab]["n"],
             OR=cr["interaction_strat"][lab]["OR"], CI_low=cr["interaction_strat"][lab]["lo"],
             CI_high=cr["interaction_strat"][lab]["hi"], P_value=cr["interaction_strat"][lab]["p"])
        for lab in ("short", "non_short")
    ])
    path = os.path.join(SD, "Figure2_source_data.xlsx")
    with pd.ExcelWriter(path) as xw:
        a.to_excel(xw, sheet_name="Panel_a_Short_sleep", index=False)
        b.to_excel(xw, sheet_name="Panel_b_Depression", index=False)
        prev.to_excel(xw, sheet_name="Crude_prevalence", index=False)
        inter.to_excel(xw, sheet_name="Interaction_terms", index=False)
        lrt.to_excel(xw, sheet_name="Interaction_LRT", index=False)
        strat.to_excel(xw, sheet_name="Interaction_stratified", index=False)
    w = [42, 52, 10, 8, 8, 8, 8, 10, 10, 42]
    fmt_sheets(path, {"Panel_a_Short_sleep": w, "Panel_b_Depression": w, "Crude_prevalence": [42, 10, 8, 8, 20],
                      "Interaction_terms": [42, 56, 24, 8, 8, 8, 8, 8],
                      "Interaction_LRT": [38, 10, 6, 10, 8],
                      "Interaction_stratified": [42, 12, 52, 32, 8, 8, 8, 8, 8]})
    return path


# ==========================================================================
# Figure 3: LCGA trajectories and posterior probabilities
# ==========================================================================
def fig3():
    lc = load("results_lcga")
    tp = pd.read_csv(os.path.join(HERE, "traj_main_posterior.csv"), encoding="utf-8-sig")
    par, pts, post, cross = [], [], [], []
    for p in lc["profile"]:
        g = p["g"]
        obs = [o for o in lc["obs"] if o["g"] == g][0]
        n_ass = int((tp["traj_class"] == g).sum())
        par.append(dict(Class=g, Label=CLS_LAB[g], Intercept=p["b0"], Intercept_SE=p["se_b0"],
                        Intercept_P=p["p_b0"], Slope_per_year=p["b1"], Slope_SE=p["se_b1"], Slope_P=p["p_b1"],
                        Residual_variance=p["s2"],
                        Share_model_estimated=p["share"], Share_model_estimated_percent=100 * p["share"],
                        N_assigned_modal=n_ass, Share_assigned=obs["share_assigned"],
                        Share_assigned_percent=100 * obs["share_assigned"],
                        Mean_posterior_among_assigned=obs["mean_prob"],
                        **{"Proportion_with_posterior_ge_0.8": lc["fit"][3]["occ_08"][g - 1]}))
        for pt in p["points"]:
            pts.append(dict(Class=g, Label=CLS_LAB[g], Year={0.0: 2011, 2.0: 2013, 4.0: 2015}[pt["t"]],
                            Predicted_CESD10=pt["mu"], SE=pt["se"], CI_low=pt["lo"], CI_high=pt["hi"]))
    for g in (1, 2, 3, 4):
        d = tp.loc[tp["traj_class"] == g, "traj_prob"].to_numpy()
        post.append(dict(Class=g, Label=CLS_LAB[g], Assigned_n=len(d),
                         Mean_posterior_among_assigned=d.mean(),
                         Median=np.median(d), Q1=np.percentile(d, 25), Q3=np.percentile(d, 75),
                         Min=d.min(), Max=d.max(),
                         **{"Proportion_with_posterior_ge_0.8": float((d >= 0.8).mean())}))
    d = tp["traj_prob"].to_numpy()
    post.append(dict(Class="Overall", Label="All participants", Assigned_n=len(d),
                     Mean_posterior_among_assigned=d.mean(),
                     Median=np.median(d), Q1=np.percentile(d, 25), Q3=np.percentile(d, 75),
                     Min=d.min(), Max=d.max(),
                     **{"Proportion_with_posterior_ge_0.8": float((d >= 0.8).mean())}))
    for g in (1, 2, 3, 4):
        s = tp[tp["traj_class"] == g]
        for yr, col, vcol in [(2013, "cesd13", None), (2015, "cesd15", None)]:
            obs = s[col].notna()
            n_obs = int(obs.sum())
            ev = int((s.loc[obs, col] >= 10).sum())
            cross.append(dict(Class=g, Label=CLS_LAB[g], Year=yr, Assigned_n=len(s), Observed_n=n_obs,
                              Above_threshold_n=ev, Percent_of_observed=100 * ev / n_obs if n_obs else np.nan,
                              Percent_of_all_assigned=100 * ev / len(s)))
    # 2011 all below threshold by design
    par = pd.DataFrame(par)
    pts = pd.DataFrame(pts)
    post = pd.DataFrame(post)
    cross = pd.DataFrame(cross)
    notes = pd.DataFrame([
        dict(Item="Slope_per_year", Note="Annual change in CES-D-10 per 1 year; temporal loadings t = 0, 2, 4 years (2011, 2013, 2015)."),
        dict(Item="Intercept", Note="Model-predicted CES-D-10 at baseline (2011, t = 0)."),
        dict(Item="Residual_variance", Note="Within-class residual variance (time-invariant within class, allowed to differ across classes)."),
    ])
    path = os.path.join(SD, "Figure3_source_data.xlsx")
    fitdf = pd.DataFrame(lc["fit"])[["K", "LL", "AIC", "BIC", "aBIC", "entropy", "avepp", "min_share",
                                     "n_assigned", "VLMR_stat", "VLMR_p", "adjusted_LMR_stat",
                                     "adjusted_LMR_p", "BLRT_stat", "BLRT_p", "BLRT_boot_ok",
                                     "BLRT_boot_requested", "BLRT_nonconverged", "mplus_LL", "mplus_dLL"]]
    with pd.ExcelWriter(path) as xw:
        pts.to_excel(xw, sheet_name="Panel_a_Trajectories", index=False)
        post.to_excel(xw, sheet_name="Panel_c_Posterior", index=False)
        par.to_excel(xw, sheet_name="Class_parameters", index=False)
        cross.to_excel(xw, sheet_name="Threshold_crossing", index=False)
        fitdf.to_excel(xw, sheet_name="Model_selection_K1_K5", index=False)
        notes.to_excel(xw, sheet_name="Notes", index=False)
    fmt_sheets(path, {"Panel_a_Trajectories": [8, 18, 8, 16, 10, 10, 10],
                      "Panel_c_Posterior": [9, 18, 10, 28, 10, 10, 10, 8, 8, 32],
                      "Class_parameters": [8, 18, 10, 10, 12, 12, 10, 10, 16, 20, 24, 15, 15, 28, 32],
                      "Threshold_crossing": [8, 18, 8, 10, 10, 16, 18, 20],
                      "Model_selection_K1_K5": [6, 12, 12, 12, 12, 10, 10, 12, 16, 12, 12, 16, 16, 12, 12, 14, 16, 16, 14, 14],
                      "Notes": [22, 110]})
    return path


# ==========================================================================
# Figure 4: composition and multinomial models
# ==========================================================================
def fig4():
    lc = load("results_lcga")
    m2 = load("results_main2")
    onc = load("results_onestep")
    rows = []
    for g_zh, g_en in [("差", "poor"), ("中", "middle"), ("好", "good")]:
        tot = sum(lc["cross_env_class"][g_zh][str(c)] for c in (1, 2, 3, 4))
        for c in (1, 2, 3, 4):
            n = lc["cross_env_class"][g_zh][str(c)]
            rows.append(dict(Stratum=g_en, Stratum_n=tot, Class=c, Class_label=CLS_LAB[c], n=n,
                             Percent_within_stratum=100 * n / tot))
    comp = pd.DataFrame(rows)
    mm = m2["main"]
    mod = []
    for m, n in [("M1", mm["M1"]["n"]), ("M2", mm["M2"]["n"]), ("M3", mm["M3"]["n"])]:
        r = mm[m]["params"]["env_good_class4"]
        mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="good vs poor",
                        Model=m, n=n, OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                        Estimator="Multinomial logistic, modal class assignment"))
    r = mm["M3"]["params"]["env_mid_class4"]
    mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="middle vs poor",
                    Model="M3", n=mm["M3"]["n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                    Estimator="Multinomial logistic, modal class assignment"))
    r = mm["M3_trend"]["params"]["env_trend_class4"]
    mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="trend per grade (poor->middle->good)",
                    Model="M3", n=mm["M3_trend"]["n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                    Estimator="Multinomial logistic, modal class assignment"))
    r = mm["M3_cont"]["params"]["env10_class4"]
    mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="per 10 points",
                    Model="M3", n=mm["M3_cont"]["n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                    Estimator="Multinomial logistic, modal class assignment"))
    r = onc["M3"]["params"]["env_good_class4"]
    mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="good vs poor",
                    Model="M3", n=onc["M3"]["n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                    Estimator="One-step joint LCGA (exploratory numerical estimate; covariates in class-probability model; near-singular covariance, smallest Hessian eigenvalue ~2.3e-8; CI diagnostic only)"))
    r = m2["sens"]["S_corr"]["env_good_class4"]
    mod.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure_contrast="good vs poor",
                    Model="M3", n=m2["sens"]["S_corr"]["n"], OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"],
                    P_value=r["p"], Estimator="Approximate classification-error correction (posterior-draw MI, 100 draws, seed 20261223)"))
    mod = pd.DataFrame(mod)
    # shares under the three assignment/correction schemes
    sh = pd.DataFrame([
        dict(Scheme="Model-estimated shares", Class=CLS_LAB[c], Percent=100 * lc["profile"][c - 1]["share"])
        for c in (1, 2, 3, 4)
    ] + [
        dict(Scheme="Modal assignment (n=1,910)", Class=CLS_LAB[c], Percent=100 * lc["obs"][c - 1]["share_assigned"])
        for c in (1, 2, 3, 4)
    ] + [
        dict(Scheme="Modal assignment, Model 3 sample (n=1,852)", Class=CLS_LAB[c],
             Percent=100 * m2["sens"]["S_corr"]["hard_shares"][c - 1]) for c in (1, 2, 3, 4)
    ] + [
        dict(Scheme="Posterior-draw MI, Model 3 sample (n=1,852)", Class=CLS_LAB[c],
             Percent=100 * m2["sens"]["S_corr"]["shares"][c - 1]) for c in (1, 2, 3, 4)
    ])
    oth = []
    for key, lab in [("M1", "Model 1"), ("M2", "Model 2"), ("M3", "Model 3"), ("M3_anx", "Model 3 + anxiety proxy")]:
        for cl in (2, 3, 4):
            for x, xl in [("env_mid", "middle vs poor"), ("env_good", "good vs poor")]:
                r = mm[key]["params"]["%s_class%d" % (x, cl)]
                oth.append(dict(Model=lab, n=mm[key]["n"], Outcome_contrast="class %d vs class 1" % cl,
                                Exposure_contrast=xl, OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"],
                                P_value=r["p"], Primary_contrast=(cl == 4 and x == "env_good")))
    oth = pd.DataFrame(oth)
    path = os.path.join(SD, "Figure4_source_data.xlsx")
    with pd.ExcelWriter(path) as xw:
        comp.to_excel(xw, sheet_name="Panel_a_Composition", index=False)
        mod.to_excel(xw, sheet_name="Panel_b_Models", index=False)
        sh.to_excel(xw, sheet_name="Class_shares_by_scheme", index=False)
        oth.to_excel(xw, sheet_name="Panel_b_Other_class_contrasts", index=False)
    fmt_sheets(path, {"Panel_a_Composition": [10, 10, 7, 18, 8, 22],
                      "Panel_b_Models": [32, 34, 8, 8, 8, 8, 8, 10, 62],
                      "Class_shares_by_scheme": [46, 18, 10],
                      "Panel_b_Other_class_contrasts": [16, 8, 24, 18, 8, 8, 8, 8, 16]})
    return path


# ==========================================================================
# Figure 5: interactions, sex-stratified estimates, sensitivity analyses
# ==========================================================================
def fig5():
    m2 = load("results_main2")
    it = load("results_inter")
    sc = load("results_sens_cohorts")
    s = m2["sens"]

    inter = []
    for key, term in [("inter_sex", "Environmental score x female (product term)"),
                      ("inter_sleep", "Environmental score x sleep hours (centred; product term)")]:
        p = it[key]["res"]["params"]["env10_female_class4" if key == "inter_sex" else "env10_sleep_class4"]
        lrt = it[key]["lrt"]
        extra = ""
        if key == "inter_sleep":
            extra = "Sleep hours centred at mean %.3f h (s.d. %.3f); n in model = %d" % (
                it[key]["sleep_mean"], it[key]["sleep_sd"], it[key]["res"]["n"])
        inter.append(dict(Outcome_contrast="High-steep rising vs moderate-decreasing", Term=term, n=it[key]["res"]["n"],
                          OR=p["OR"], CI_low=p["lo"], CI_high=p["hi"], P_value=p["p"],
                          LR_chi2=lrt["chi2"], LR_df=lrt["df"], LR_P=lrt["p"], Notes=extra))
    inter = pd.DataFrame(inter)

    strat = []
    for lab in ("male", "female"):
        d = it["strat_sex"][lab]
        p = d["params"]["env10_class4"]
        strat.append(dict(Stratum=lab.capitalize(), n=d["n"], Contrast="per 10-point increase in environmental quality score",
                          Model="Model 3 covariates, sex-stratified", OR=p["OR"], CI_low=p["lo"],
                          CI_high=p["hi"], P_value=p["p"]))
    strat = pd.DataFrame(strat)

    sens = []

    def add(item, analysis, n, r, status=None, ref="poor", outcome="High-steep rising vs moderate-decreasing"):
        if status is None:
            status = "Completed as pre-specified (item %s of 9)" % item.strip("()")
        sens.append(dict(Item=item, Analysis=analysis, Outcome_contrast=outcome, Exposure_contrast="good vs " + ref,
                         Model="Model 3", n=n, OR=r["OR"], CI_low=r["lo"], CI_high=r["hi"], P_value=r["p"],
                         Status=status))
    r = m2["main"]["M3"]["params"]["env_good_class4"]
    add("Main", "Main analysis (Model 3)", m2["main"]["M3"]["n"], r, status="Main analysis")
    add("(1)", "CES-D-10 >=12 cut-off, re-screened cohort, refitted 4-class free-pi LCGA", sc["S1_cut12"]["n_analysed"],
        sc["S1_cut12"]["params"]["env_good_class4"])
    add("(2)", "9-item CES-D >=10, re-screened cohort, refitted 4-class free-pi LCGA", sc["S2_c9_10"]["n_analysed"],
        sc["S2_c9_10"]["params"]["env_good_class4"])
    add("(2)", "9-item CES-D >=9, re-screened cohort, refitted 4-class free-pi LCGA", sc["S3_c9_9"]["n_analysed"],
        sc["S3_c9_9"]["params"]["env_good_class4"])
    add("(4)", "Additional adjustment for PM2.5", s["S4a_pm25"]["n"], s["S4a_pm25"]["params"]["env_good_class4"])
    add("(4)", "Additional adjustment for indoor temperature", s["S4b_temp"]["n"], s["S4b_temp"]["params"]["env_good_class4"])
    add("(5)", "Additional adjustment for baseline CES-D-10 (continuous)", s["S5_basecesd"]["n"], s["S5_basecesd"]["params"]["env_good_class4"])
    add("(6)", "Stratum: rural residents", s["S6_rural"]["n"], s["S6_rural"]["params"]["env_good_class4"])
    add("(6)", "Stratum: urban residents", s["S6_urban"]["n"], s["S6_urban"]["params"]["env_good_class4"])
    add("(6)", "Stratum: men", s["S6_male"]["n"], s["S6_male"]["params"]["env_good_class4"])
    add("(6)", "Stratum: women", s["S6_female"]["n"], s["S6_female"]["params"]["env_good_class4"])
    add("(7)", "Multiple imputation of covariates (20 imputations, Rubin's rules)", s["S7_MI"]["n"], s["S7_MI"]["env_good_class4"])
    add("(8)", "Inverse-probability weighting for loss to follow-up", s["S8_IPW"]["n"], s["S8_IPW"]["params"]["env_good_class4"])
    sens.append(dict(Item="(9)", Analysis="Exclusion of baseline sleep-aid users", Outcome_contrast="High-steep rising vs moderate-decreasing",
                     Exposure_contrast="good vs poor", Model="Model 3", n=np.nan, OR=np.nan, CI_low=np.nan,
                     CI_high=np.nan, P_value=np.nan,
                     Status="Not estimable (item 9 of 9): CHARLS 2011 did not ask sleep-aid use of the full cohort"))
    sens = pd.DataFrame(sens)

    status_summary = pd.DataFrame([
        dict(Item="1", Pre_specified_analysis="CES-D-10 >=12 cut-off, re-screened cohort, refitted trajectories",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="2", Pre_specified_analysis="9-item CES-D >=10 and >=9 (two cut-points within one item)",
             Status="Completed as pre-specified (two sensitivity estimates)", Result_in_Figure5b="Yes"),
        dict(Item="3", Pre_specified_analysis="Continuous-score trajectory model",
             Status="Not completed; replaced by a post hoc linear regression of CES-D-10 at 2015 (beta per 10 points)",
             Result_in_Figure5b="No (reported below the panel as post hoc)"),
        dict(Item="4", Pre_specified_analysis="Additional adjustment for PM2.5 and indoor temperature",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="5", Pre_specified_analysis="Additional adjustment for baseline CES-D-10",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="6", Pre_specified_analysis="Stratification by urban/rural residence and sex",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="7", Pre_specified_analysis="Multiple imputation of covariates (20 imputations, Rubin's rules)",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="8", Pre_specified_analysis="Inverse-probability weighting for loss to follow-up",
             Status="Completed as pre-specified", Result_in_Figure5b="Yes"),
        dict(Item="9", Pre_specified_analysis="Exclusion of baseline sleep-aid users",
             Status="Not estimable: CHARLS 2011 asked sleep-aid use of only 87 participants and none reported use",
             Result_in_Figure5b="No (marked not estimable)"),
    ])

    # sensitivity-cohort overlap (computed from upstream/cohort_cesd9.csv, not hard-coded)
    coh = pd.read_csv(os.path.join(HERE, "upstream", "cohort_cesd9.csv"), dtype={"ID": str})
    coh["ID"] = coh["ID"].astype(str).str.zfill(11)
    for col in ("cesd10", "cesd9", "short"):
        coh[col] = pd.to_numeric(coh[col], errors="coerce")
    sets = {
        "CES-D-10 >=12 (10-item; S1_cut12)": set(coh.loc[(coh["short"] == 1) & coh["cesd10"].notna() & (coh["cesd10"] < 12), "ID"]),
        "9-item CES-D >=10 (S2_c9_10)": set(coh.loc[(coh["short"] == 1) & coh["cesd9"].notna() & (coh["cesd9"] < 10), "ID"]),
        "9-item CES-D >=9 (S3_c9_9)": set(coh.loc[(coh["short"] == 1) & coh["cesd9"].notna() & (coh["cesd9"] < 9), "ID"]),
    }
    assert len(sets["CES-D-10 >=12 (10-item; S1_cut12)"]) == 2379
    assert len(sets["9-item CES-D >=10 (S2_c9_10)"]) == 2378
    assert len(sets["9-item CES-D >=9 (S3_c9_9)"]) == 2120
    assert sets["9-item CES-D >=9 (S3_c9_9)"] <= sets["9-item CES-D >=10 (S2_c9_10)"]
    pairs = [("CES-D-10 >=12 (10-item; S1_cut12)", "9-item CES-D >=10 (S2_c9_10)"),
             ("9-item CES-D >=10 (S2_c9_10)", "9-item CES-D >=9 (S3_c9_9)"),
             ("CES-D-10 >=12 (10-item; S1_cut12)", "9-item CES-D >=9 (S3_c9_9)")]
    ov = []
    for a, b in pairs:
        n_inter = len(sets[a] & sets[b])
        ov.append(dict(Cohort_A=a, Cohort_A_n=len(sets[a]), Cohort_B=b, Cohort_B_n=len(sets[b]),
                       Intersection_n=n_inter,
                       Percent_of_smaller_cohort=round(100 * n_inter / min(len(sets[a]), len(sets[b])), 1)))
    overlap = pd.DataFrame(ov)

    cont = pd.DataFrame([
        dict(Outcome="CES-D-10 continuous score at 2015", Contrast="per 10-point increase in environmental quality score",
             Model=m, n=s["S3_cont_cesd15"][m]["n"], Beta=s["S3_cont_cesd15"][m]["b"],
             SE=s["S3_cont_cesd15"][m]["se"], CI_low=s["S3_cont_cesd15"][m]["lo"],
             CI_high=s["S3_cont_cesd15"][m]["hi"], P_value=s["S3_cont_cesd15"][m]["p"],
             Status="Post hoc replacement for pre-specified item 3 (not completed); not one of the seven completed pre-specified analyses")
        for m in ("M1", "M3")
    ])
    pca = s["PCA"]["fit"]["env_pca10_class4"]
    pca_df = pd.DataFrame([dict(
        Outcome_contrast="High-steep rising vs moderate-decreasing", Exposure="PCA-reweighted environmental score, per 10 points",
        Model="Model 3", n=s["PCA"]["fit"]["n"], OR=pca["OR"], CI_low=pca["lo"], CI_high=pca["hi"],
        P_value=pca["p"], Weight_fuel=s["PCA"]["weights"][0], Weight_water=s["PCA"]["weights"][1],
        Weight_structure=s["PCA"]["weights"][2], Variance_explained_first_PC=s["PCA"]["var_explained"],
        Status="Separate scoring sensitivity; not one of the nine pre-specified analyses")])
    path = os.path.join(SD, "Figure5_source_data.xlsx")
    with pd.ExcelWriter(path) as xw:
        inter.to_excel(xw, sheet_name="Panel_a_Interactions", index=False)
        strat.to_excel(xw, sheet_name="Panel_a_Sex_stratified", index=False)
        sens.to_excel(xw, sheet_name="Panel_b_Sensitivity", index=False)
        status_summary.to_excel(xw, sheet_name="Sensitivity_status_summary", index=False)
        overlap.to_excel(xw, sheet_name="Cohort_overlap", index=False)
        cont.to_excel(xw, sheet_name="Post_hoc_Continuous", index=False)
        pca_df.to_excel(xw, sheet_name="PCA_Scoring", index=False)
    fmt_sheets(path, {"Panel_a_Interactions": [32, 56, 8, 8, 8, 8, 8, 8, 8, 8, 44],
                      "Panel_a_Sex_stratified": [10, 8, 52, 32, 8, 8, 8, 8],
                      "Panel_b_Sensitivity": [7, 58, 32, 20, 8, 8, 8, 8, 8, 10, 66],
                      "Sensitivity_status_summary": [6, 72, 80, 34],
                      "Cohort_overlap": [36, 12, 34, 12, 14, 26],
                      "Post_hoc_Continuous": [32, 52, 8, 8, 10, 9, 9, 9, 9, 10, 80],
                      "PCA_Scoring": [32, 44, 8, 8, 8, 8, 8, 8, 10, 10, 10, 12, 44]})
    return path


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5):
        print("wrote", f())
