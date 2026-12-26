# -*- coding: utf-8 -*-
"""Assemble LCGA_model_selection_source_data.xlsx from the model-selection outputs."""
import os, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.dirname(HERE)

f = pd.read_csv(os.path.join(HERE, "fit_summary.csv"), encoding="utf-8-sig")
cmp_ = pd.read_csv(os.path.join(HERE, "compare_old_vs_new.csv"), encoding="utf-8-sig")
p3 = pd.read_csv(os.path.join(HERE, "compare_k3_params.csv"), encoding="utf-8-sig")
reass = pd.read_csv(os.path.join(HERE, "compare_k3_reassignment.csv"), encoding="utf-8-sig")
desc = pd.read_csv(os.path.join(HERE, "preview_corrected_k3_classdesc.csv"), encoding="utf-8-sig")
mn = pd.read_csv(os.path.join(HERE, "preview_corrected_k3_mnlogit.csv"), encoding="utf-8-sig")

fit = pd.DataFrame({
    "K": f["K"], "n": f["n"], "n_free_parameters": f["npar"],
    "LogL": f["LL"], "AIC": f["AIC"], "BIC": f["BIC"], "aBIC": f["aBIC"],
    "Entropy": f["entropy"], "AvePP": f["AvePP"], "Min_class_share": f["min_class_share"],
    "Class_proportions_pi": f["pi"], "Modal_assigned_n": f["assigned_n"],
    "Starts": f["n_starts"], "Starts_reaching_best": f["n_starts_reached_best"],
    "Replication_starts": f["repl_starts"], "Replication_LL": f["repl_LL"],
    "Replication_reaching_best": f["repl_reached_best"],
    "Distinct_LL_modes": f["distinct_modes"],
    "Max_abs_gradient": f["max_abs_grad"], "Hessian_min_eigenvalue": f["hess_min_eig"],
    "Hessian_positive_eigenvalues": f["hess_n_positive"], "n_parameters_Hessian": f["npar_hess"],
})
fit.insert(0, "Model", ["LCGA free mixing proportions, " + str(k) + " class(es)" for k in f["K"]])

out = os.path.join(HERE, "LCGA_model_selection_source_data.xlsx")
with pd.ExcelWriter(out) as xw:
    pd.DataFrame([
        dict(Field="Data", Value="CHARLS 2011/2013/2015 CES-D-10, baseline high-risk cohort"),
        dict(Field="n", Value=1910),
        dict(Field="Observed 2011/2013/2015", Value="1910 / 1460 / 1405"),
        dict(Field="Missing patterns (000/001/010/011)", Value="1193 / 267 / 212 / 238"),
        dict(Field="Growth shape", Value="linear, t = 0, 2, 4 years"),
        dict(Field="Within-class growth variances", Value="fixed to 0 (LCGA)"),
        dict(Field="Residual variances", Value="constant across time within class, free across classes, covariance 0"),
        dict(Field="Mixing proportions", Value="free (estimated)"),
        dict(Field="Missing data", Value="FIML (observed-data likelihood)"),
        dict(Field="Estimator", Value="maximum likelihood via EM"),
        dict(Field="Software", Value="Python 3.8.8, NumPy 1.24.4, pandas 2.0.3; Mplus 8.3 (64-bit) used for independent verification and formal TECH11/TECH14 (2026-12-26)"),
        dict(Field="Starts K=1..5", Value="1 / 400 / 800 / 800 / 2400, random initial values"),
        dict(Field="Independent replication starts K=1..5", Value="1 / 200 / 400 / 400 / 800"),
        dict(Field="Correction vs previous version", Value="previously pi_k was fixed at 1/K; now estimated in the M step"),
        dict(Field="Mplus 8.3 verification (2026-12-26)", Value="K=1-5 reproduced Python fitted values (|dLL|<=0.0004; pi difference <=1e-5; class assignment identical); formal TECH11/TECH14 available"),
        dict(Field="Model selection (2026-12-26)", Value="K=3 rejected; K=4 recommended (pending PI approval); K=5 not adopted; see LCGA_Mplus复核与模型选择结论_1226.md"),
    ]).to_excel(xw, sheet_name="Notes", index=False)
    fit.to_excel(xw, sheet_name="Fit_indices_K1_K5", index=False)
    cmp_.to_excel(xw, sheet_name="Old_vs_corrected", index=False)
    p3.to_excel(xw, sheet_name="K3_class_parameters", index=False)
    reass.to_excel(xw, sheet_name="K3_reassignment_old_vs_new", index=False)
    desc.to_excel(xw, sheet_name="Preview_corrected_K3_classes", index=False)
    mn.to_excel(xw, sheet_name="Preview_corrected_K3_MNLogit", index=False)
    bl = os.path.join(HERE, "blrt_summary.csv")
    if os.path.exists(bl):
        b = pd.read_csv(bl, encoding="utf-8-sig")
        b = b.drop(columns=[c for c in b.columns if c.startswith("Unnamed")], errors="ignore")
        b.to_excel(xw, sheet_name="BLRT", index=False)
    for fn, sheet in (("mplus_fit_summary.csv", "Mplus_fit_K1_K5"),
                      ("mplus_lmr_blrt_summary.csv", "Mplus_TECH11_TECH14"),
                      ("mplus_vs_python.csv", "Mplus_vs_Python")):
        fp = os.path.join(HERE, fn)
        if os.path.exists(fp):
            pd.read_csv(fp, encoding="utf-8-sig").to_excel(xw, sheet_name=sheet, index=False)

# column widths
from openpyxl import load_workbook
wb = load_workbook(out)
for ws in wb.worksheets:
    for col in ws.columns:
        L = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(10, L * 0.9), 70)
wb.save(out)
print("saved", out)
