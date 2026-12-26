"""Parse Mplus 8.3 .out files (LCGA K=1..5) -> CSV summary + Python-vs-Mplus comparison.

Reads   mplus_runs/lcga_k{K}.out
Writes  mplus_fit_summary.csv, mplus_lmr_blrt_summary.csv, mplus_vs_python.csv
No estimation is done here; only text parsing of the completed .out files.
"""
import glob
import io
import json
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "mplus_runs")


def fnum(s):
    return float(s.replace("D", "E")) if s is not None else np.nan


def parse_out(path):
    txt = io.open(path, encoding="latin-1", errors="ignore").read()
    lines = txt.splitlines()
    res = dict(file=os.path.basename(path), status="OK")

    def m1(pat, cast=float, default=np.nan, flags=0):
        m = re.search(pat, txt, flags)
        return cast(m.group(1)) if m else default

    res["n"] = m1(r"Number of observations\s+(\d+)", int, None)
    res["npar"] = m1(r"Number of Free Parameters\s+(\d+)", int, None)
    res["LL"] = m1(r"H0 Value\s+(-?\d+\.\d+)")
    res["scaling_factor"] = m1(r"H0 Scaling Correction Factor\s+([0-9.]+)")
    res["AIC"] = m1(r"Akaike \(AIC\)\s+(-?\d+\.\d+)")
    res["BIC"] = m1(r"Bayesian \(BIC\)\s+(-?\d+\.\d+)")
    res["aBIC"] = m1(r"Sample-Size Adjusted BIC\s+(-?\d+\.\d+)")
    res["entropy"] = m1(r"Entropy\s+([0-9.]+)")
    te = re.search(r"Elapsed Time:\s+(\d+):(\d+):(\d+)", txt)
    res["elapsed_sec"] = (int(te.group(1)) * 3600 + int(te.group(2)) * 60 + int(te.group(3))) if te else None
    # Mplus warnings can wrap over several lines; capture each block until a blank line.
    warns = []
    for i, ln in enumerate(lines):
        if ln.strip().startswith("WARNING:"):
            blk = [ln.strip()]
            for nx in lines[i + 1:]:
                if nx.strip() == "":
                    break
                blk.append(nx.strip())
            warns.append(" ".join(blk))
    # de-duplicate while keeping order
    seen = set()
    res["warnings"] = [w for w in warns if not (w in seen or seen.add(w))]
    res["warning"] = " || ".join(res["warnings"])[:2000]
    m = re.search(r"(\d+) OUT OF (\d+) BOOTSTRAP DRAWS DID NOT CONVERGE", txt)
    res["boot_nonconverged"] = int(m.group(1)) if m else None
    res["boot_requested_in_warning"] = int(m.group(2)) if m else None
    m = re.search(r"OF THE (\d+) BOOTSTRAP DRAWS, (\d+) DRAWS HAD BOTH A SMALLER LRT", txt)
    res["boot_localmax_flag_n"] = int(m.group(2)) if m else None
    res["boot_localmax_total"] = int(m.group(1)) if m else None
    res["error"] = "; ".join(re.findall(r"\*\*\* ERROR[^\n]*", txt))[:300]

    # ---- class proportions from the estimated model
    K = m1(r"CLASSES = c\((\d+)\)", int, 1)
    if K == 1 and np.isnan(res["entropy"]):
        res["entropy"] = 1.0

    def count_rows(start_idx, K):
        rows = []
        for ln in lines[start_idx:start_idx + 120]:
            m = re.match(r"^\s*(\d+)\s+((?:-?[\d.]+\s*)+)$", ln)
            if m and len(rows) < K:
                vals = [float(x) for x in m.group(2).split()]
                if len(vals) == 2 and int(m.group(1)) == len(rows) + 1:
                    rows.append([int(m.group(1))] + vals)
                    continue
            if rows and ln.strip() == "":
                break
        return rows

    est = []
    for k in range(len(lines) - 1):
        if "FINAL CLASS COUNTS AND PROPORTIONS FOR THE LATENT CLASSES" in lines[k] and "BASED ON THE ESTIMATED MODEL" in lines[k + 1]:
            est = count_rows(k, K)
            break
    res["pi"] = [r[2] for r in est]
    res["est_counts"] = [r[1] for r in est]

    ml = []
    for k in range(len(lines) - 1):
        if "BASED ON THEIR MOST LIKELY LATENT CLASS MEMBERSHIP" in lines[k]:
            for j in range(k, min(k + 30, len(lines))):
                if "Class Counts and Proportions" in lines[j]:
                    ml = count_rows(j, K)
                    break
            break
    res["assigned_n"] = [int(r[1]) for r in ml]

    # ---- AvePP matrix (rows have exactly K+1 numbers: row label + K probabilities)
    rowdiag = []
    for k in range(len(lines) - 1):
        if "Average Latent Class Probabilities for Most Likely Latent Class Membership (Row)" in lines[k]:
            j = k + 1
            while j < len(lines) and "by Latent Class (Column)" not in lines[j]:
                j += 1
            j += 1
            while j < min(len(lines), k + 4 + 3 * K) and len(rowdiag) < K:
                m = re.match(r"^\s*(\d+)\s+((?:[\d.]+\s*)+)$", lines[j])
                if m:
                    vals = [float(x) for x in m.group(2).split()]
                    if len(vals) == K and int(m.group(1)) == len(rowdiag) + 1:
                        rowdiag.append(vals)
                j += 1
            break
    res["class_avg_post"] = [rowdiag[i][i] for i in range(len(rowdiag))]
    res["avepp_matrix"] = rowdiag

    # ---- class parameters
    params = []
    if "MODEL RESULTS" in txt:
        idx = [k for k, l in enumerate(lines) if l.strip() == "MODEL RESULTS"]
        st = idx[0] if idx else 0
        cur = None
        block = None
        for ln in lines[st:]:
            m = re.match(r"^Latent Class (\d+)\s*$", ln)
            if m:
                cur = dict(Mplus_class=int(m.group(1)), beta0=np.nan, beta1=np.nan, s2=np.nan)
                params.append(cur)
                block = None
                continue
            if cur is None:
                continue
            if ln.strip().startswith("Means"):
                block = "means"
                continue
            if ln.strip().startswith("Residual Variances"):
                block = "resid"
                continue
            if ln.strip() in ("Intercepts", "Variances", "Categorical Latent Variables"):
                block = None
                continue
            if block == "means":
                mm = re.match(r"^\s*I\s+(-?[\d.]+)\s", ln)
                if mm:
                    cur["beta0"] = float(mm.group(1))
                mm = re.match(r"^\s*S\s+(-?[\d.]+)\s", ln)
                if mm:
                    cur["beta1"] = float(mm.group(1))
            if block == "resid":
                mm = re.match(r"^\s*Y11\s+(-?[\d.]+)\s", ln)
                if mm:
                    cur["s2"] = float(mm.group(1))
    res["mplus_params"] = params

    # ---- TECH11
    tech11 = dict(VLMR_diff=np.nan, VLMR_mean=np.nan, VLMR_sd=np.nan, VLMR_p=np.nan,
                  adjusted_value=np.nan, adjusted_p=np.nan)
    m = re.search(r"VUONG-LO-MENDELL-RUBIN LIKELIHOOD RATIO TEST[^\n]*\n(.*?)(?=LO-MENDELL-RUBIN ADJUSTED|\Z)", txt, re.S)
    if m:
        blk = m.group(1)
        tech11["VLMR_diff"] = fnum((re.search(r"2 Times the Loglikelihood Difference\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech11["VLMR_mean"] = fnum((re.search(r"Mean\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech11["VLMR_sd"] = fnum((re.search(r"Standard Deviation\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech11["VLMR_p"] = fnum((re.search(r"P-Value\s+(-?[\d.]+)", blk) or [None, None])[1])
    m = re.search(r"LO-MENDELL-RUBIN ADJUSTED LRT TEST\s*\n(.*?)(?=TECHNICAL 14|\Z)", txt, re.S)
    if m:
        blk = m.group(1)
        tech11["adjusted_value"] = fnum((re.search(r"Value\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech11["adjusted_p"] = fnum((re.search(r"P-Value\s+(-?[\d.]+)", blk) or [None, None])[1])
    res.update(tech11)
    res["has_tech11"] = bool(m)

    # ---- TECH14
    tech14 = dict(BLRT_diff=np.nan, BLRT_df=np.nan, BLRT_p=np.nan, BLRT_boot_ok=np.nan,
                  BLRT_boot_requested=np.nan)
    m = re.search(r"PARAMETRIC BOOTSTRAPPED LIKELIHOOD RATIO TEST[^\n]*\n(.*?)(?=Beginning Time|\Z)", txt, re.S)
    if m:
        blk = m.group(1)
        tech14["BLRT_diff"] = fnum((re.search(r"2 Times the Loglikelihood Difference\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech14["BLRT_df"] = fnum((re.search(r"Difference in the Number of Parameters\s+(\d+)", blk) or [None, None])[1])
        tech14["BLRT_p"] = fnum((re.search(r"Approximate P-Value\s+(-?[\d.]+)", blk) or [None, None])[1])
        tech14["BLRT_boot_ok"] = fnum((re.search(r"Successful Bootstrap Draws\s+(\d+)", blk) or [None, None])[1])
    tech14["BLRT_boot_requested"] = fnum((re.search(r"Number of bootstrap draws requested\s+(\d+)", txt) or [None, None])[1])
    res.update(tech14)
    res["has_tech14"] = bool(re.search(r"TECHNICAL 14 OUTPUT", txt))

    # LRT settings
    res["lrtstarts"] = (re.search(r"LRTSTARTS\s*=\s*([^;]+);", txt) or [None, None])[1]
    res["lrtbootstrap"] = (re.search(r"LRTBOOTSTRAP\s*=\s*([^;]+);", txt) or [None, None])[1]
    res["starts"] = (re.search(r"STARTS\s*=\s*([^;]+);", txt) or [None, None])[1]
    return res


def align_by_slope(params, pi, assigned, diag):
    """Sort classes by slope ascending so order matches the Python fit (sorted by slope)."""
    order = sorted(range(len(params)), key=lambda i: params[i]["beta1"])
    p2 = [dict(beta0=params[i]["beta0"], beta1=params[i]["beta1"], s2=params[i]["s2"]) for i in order]
    return p2, [pi[i] for i in order], [assigned[i] for i in order], [diag[i] for i in order] if diag else []


PRIMARY_CANDIDATES = {
    1: ["lcga_k1.out"],
    2: ["lcga_k2.out"],
    3: ["lcga_k3_lrt100.out", "lcga_k3.out"],
    4: ["lcga_k4_lrt100.out", "lcga_k4.out"],
    5: ["lcga_k5_lrt100b2000.out", "lcga_k5_lrt100.out", "lcga_k5.out"],
}


def pick_primary(K):
    for name in PRIMARY_CANDIDATES[K]:
        p = os.path.join(RUNS, name)
        if os.path.exists(p) and "MODEL FIT INFORMATION" in io.open(p, encoding="latin-1", errors="ignore").read():
            return p
    return None


def all_completed():
    out = []
    for p in sorted(glob.glob(os.path.join(RUNS, "lcga_k*.out"))):
        t = io.open(p, encoding="latin-1", errors="ignore").read()
        if "MODEL FIT INFORMATION" in t and "Elapsed Time" in t:
            out.append(p)
    return out


def main():
    rows, lr_rows, cmp_rows = [], [], []
    py_sum = pd.read_csv(os.path.join(HERE, "fit_summary.csv"))
    py_par = json.load(open(os.path.join(HERE, "fit_params.json"), encoding="utf-8"))
    for K in range(1, 6):
        path = pick_primary(K)
        if path is None:
            rows.append(dict(K=K, status="MISSING_OUT"))
            continue
        r = parse_out(path)
        r["K"] = K
        r["note"] = "parsed from mplus_runs/lcga_k%d.out" % K
        rows.append(r)

        # ---------- Python vs Mplus comparison (classes aligned by slope ascending)
        params, pi, assigned, diag = align_by_slope(r["mplus_params"], r["pi"], r["assigned_n"], r["class_avg_post"])
        r2 = dict(K=K, n=r["n"], npar=r["npar"], LL=r["LL"], AIC=r["AIC"], BIC=r["BIC"], aBIC=r["aBIC"],
                  entropy=r["entropy"], pi=json.dumps([round(x, 5) for x in pi]),
                  assigned_n=json.dumps(assigned),
                  beta=json.dumps([[round(p["beta0"], 4), round(p["beta1"], 4)] for p in params]),
                  s2=json.dumps([round(p["s2"], 4) for p in params]),
                  per_class_AvePP=json.dumps([round(x, 3) for x in diag]),
                  scaling_factor=r["scaling_factor"], tech11=r["has_tech11"], tech14=r["has_tech14"],
                  VLMR_diff=r["VLMR_diff"], VLMR_p=r["VLMR_p"],
                  adjusted_LMR_value=r["adjusted_value"], adjusted_LMR_p=r["adjusted_p"],
                  BLRT_diff=r["BLRT_diff"], BLRT_p=r["BLRT_p"], BLRT_boot_ok=r["BLRT_boot_ok"],
                  BLRT_boot_requested=r["BLRT_boot_requested"], elapsed_sec=r["elapsed_sec"],
                  boot_nonconverged=r["boot_nonconverged"],
                  boot_localmax_flag_n=r["boot_localmax_flag_n"],
                  warning=r["warning"], error=r["error"], file=r["file"])
        for k_ in ("VLMR_diff", "BLRT_diff"):
            pass
        rows[-1] = r2

        # compare against Python fit
        p = py_sum[py_sum.K == K].iloc[0]
        pp = py_par[str(K)]
        # Python classes already sorted by slope ascending (verified in run_fit)
        d = dict(
            K=K,
            LL_python=round(float(p.LL), 4), LL_mplus=r["LL"], dLL=round(abs(float(p.LL) - r["LL"]), 4),
            AIC_python=round(float(p.AIC), 3), AIC_mplus=r["AIC"], dAIC=round(abs(float(p.AIC) - r["AIC"]), 3),
            BIC_python=round(float(p.BIC), 3), BIC_mplus=r["BIC"], dBIC=round(abs(float(p.BIC) - r["BIC"]), 3),
            aBIC_python=round(float(p.aBIC), 3), aBIC_mplus=r["aBIC"], daBIC=round(abs(float(p.aBIC) - r["aBIC"]), 3),
            npar_python=int(p.npar), npar_mplus=r["npar"],
            entropy_python=round(float(p.entropy), 3), entropy_mplus=r["entropy"],
            pi_maxdiff=round(float(np.max(np.abs(np.array(py_par[str(K)]["pi"]) - np.array(pi)))), 5),
            assigned_python=json.dumps(json.loads(str(p.assigned_n))),
            assigned_mplus=json.dumps(assigned),
            assigned_same=bool(json.loads(str(p.assigned_n)) == assigned),
            beta0_maxdiff=round(float(np.max(np.abs(np.array([b[0] for b in pp["beta"]]) - np.array([x["beta0"] for x in params])))), 3),
            beta1_maxdiff=round(float(np.max(np.abs(np.array([b[1] for b in pp["beta"]]) - np.array([x["beta1"] for x in params])))), 3),
            s2_maxdiff=round(float(np.max(np.abs(np.array(pp["s2"]) - np.array([x["s2"] for x in params])))), 3),
            per_class_AvePP_python=str(p.per_class_AvePP),
            per_class_AvePP_mplus=json.dumps([round(x, 3) for x in diag]),
        )
        cmp_rows.append(d)

        if K >= 2:
            lr_rows.append(dict(
                K=K, K0=K - 1, status="OK",
                VLMR_LRT_2deltaLL=r["VLMR_diff"], VLMR_mean=r["VLMR_mean"], VLMR_sd=r["VLMR_sd"], VLMR_p=r["VLMR_p"],
                adjusted_LMR_LRT_value=r["adjusted_value"], adjusted_LMR_LRT_p=r["adjusted_p"],
                BLRT_2deltaLL=r["BLRT_diff"], BLRT_df=r["BLRT_df"], BLRT_p=r["BLRT_p"],
                BLRT_boot_ok=r["BLRT_boot_ok"], BLRT_boot_requested=r["BLRT_boot_requested"],
                LRTSTARTS=r["lrtstarts"], STARTS=r["starts"], elapsed_sec=r["elapsed_sec"], file=r["file"],
                boot_nonconverged=r["boot_nonconverged"], boot_localmax_flag_n=r["boot_localmax_flag_n"],
                note="Mplus 8.3, TYPE=MIXTURE, ESTIMATOR=MLR, free class proportions, LCGA (class variances 0, residual variances time-invariant within class, free across classes); parsed from .out",
            ))

    fit_df = pd.DataFrame(rows)
    fit_df.to_csv(os.path.join(HERE, "mplus_fit_summary.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(lr_rows).to_csv(os.path.join(HERE, "mplus_lmr_blrt_summary.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(cmp_rows).to_csv(os.path.join(HERE, "mplus_vs_python.csv"), index=False, encoding="utf-8-sig")

    # ---------- all completed runs (primary + sensitivity variants)
    all_rows = []
    for p in all_completed():
        r = parse_out(p)
        K_ = r["npar"]
        m = re.search(r"lcga_k(\d+)", os.path.basename(p))
        all_rows.append(dict(
            file=os.path.basename(p), K=int(m.group(1)) if m else np.nan,
            STARTS=r["starts"], LRTSTARTS=r["lrtstarts"], LRTBOOTSTRAP=r["lrtbootstrap"],
            LL=r["LL"], AIC=r["AIC"], BIC=r["BIC"], aBIC=r["aBIC"], entropy=r["entropy"],
            pi=json.dumps(r["pi"]), VLMR_diff=r["VLMR_diff"], VLMR_p=r["VLMR_p"],
            adjusted_LMR_value=r["adjusted_value"], adjusted_LMR_p=r["adjusted_p"],
            BLRT_diff=r["BLRT_diff"], BLRT_p=r["BLRT_p"], BLRT_boot_ok=r["BLRT_boot_ok"],
            BLRT_boot_requested=r["BLRT_boot_requested"], boot_nonconverged=r["boot_nonconverged"],
            boot_localmax_flag_n=r["boot_localmax_flag_n"], elapsed_sec=r["elapsed_sec"],
            warnings=" || ".join(r["warnings"])[:1200],
        ))
    pd.DataFrame(all_rows).to_csv(os.path.join(HERE, "mplus_all_runs_summary.csv"), index=False, encoding="utf-8-sig")

    # ---------- merge formal Mplus tests into lmr_blrt_status_summary.csv
    st_path = os.path.join(HERE, "lmr_blrt_status_summary.csv")
    if os.path.exists(st_path) and lr_rows:
        st = pd.read_csv(st_path, encoding="utf-8-sig")
        lr = pd.DataFrame(lr_rows).set_index("K")
        extra_cols = ["formal_VLMR_2deltaLL", "formal_adjusted_LMR_value", "formal_BLRT_2deltaLL",
                      "formal_BLRT_B_ok", "formal_BLRT_B_requested", "formal_BLRT_failed",
                      "formal_BLRT_localmax_flag_n", "formal_run_file"]
        for c in extra_cols:
            if c not in st.columns:
                st[c] = ""
        for i, row in st.iterrows():
            K = int(row.K)
            if K in lr.index:
                t = lr.loc[K]
                st.loc[i, "Mplus_TECH11_status"] = "OK (Mplus 8.3 TECH11)"
                st.loc[i, "adjusted_LMR_LRT_p"] = t["adjusted_LMR_LRT_p"]
                st.loc[i, "VLMR_LRT_p"] = t["VLMR_p"]
                st.loc[i, "Mplus_TECH14_status"] = "OK (Mplus 8.3 TECH14)"
                st.loc[i, "formal_BLRT_p"] = t["BLRT_p"]
                st.loc[i, "formal_VLMR_2deltaLL"] = t["VLMR_LRT_2deltaLL"]
                st.loc[i, "formal_adjusted_LMR_value"] = t["adjusted_LMR_LRT_value"]
                st.loc[i, "formal_BLRT_2deltaLL"] = t["BLRT_2deltaLL"]
                st.loc[i, "formal_BLRT_B_ok"] = t["BLRT_boot_ok"]
                st.loc[i, "formal_BLRT_B_requested"] = t["BLRT_boot_requested"]
                st.loc[i, "formal_BLRT_failed"] = t["boot_nonconverged"] if "boot_nonconverged" in lr.columns else ""
                st.loc[i, "formal_BLRT_localmax_flag_n"] = t["boot_localmax_flag_n"] if "boot_localmax_flag_n" in lr.columns else ""
                st.loc[i, "formal_run_file"] = t["file"]
                st.loc[i, "note"] = "Mplus formal TECH11/TECH14 values from mplus_runs/%s; Python BLRT remains supplementary" % t["file"]
        st.to_csv(st_path, index=False, encoding="utf-8-sig")

    cols = ["K", "LL", "AIC", "BIC", "aBIC", "entropy", "pi", "assigned_n", "VLMR_p", "adjusted_LMR_p", "BLRT_p", "BLRT_boot_ok", "boot_nonconverged", "boot_localmax_flag_n"]
    print(fit_df[[c for c in cols if c in fit_df.columns]].to_string(index=False))
    print("\n--- comparison")
    print(pd.DataFrame(cmp_rows)[["K", "dLL", "dAIC", "dBIC", "daBIC", "pi_maxdiff", "assigned_same", "beta0_maxdiff", "beta1_maxdiff", "s2_maxdiff"]].to_string(index=False))
    print("\n--- tests")
    print(pd.DataFrame(lr_rows)[["K", "VLMR_LRT_2deltaLL", "VLMR_p", "adjusted_LMR_LRT_value", "adjusted_LMR_LRT_p", "BLRT_2deltaLL", "BLRT_p", "BLRT_boot_ok"]].to_string(index=False))


if __name__ == "__main__":
    main()
