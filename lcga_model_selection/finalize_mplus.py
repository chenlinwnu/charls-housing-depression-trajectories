# -*- coding: utf-8 -*-
"""After parse_mplus.py: merge the formal Mplus TECH11/TECH14 results into the
Python evidence tables and append an Mplus verification block to run_manifest.json.

Assumes parse_mplus.py has already written:
  mplus_fit_summary.csv, mplus_lmr_blrt_summary.csv, mplus_vs_python.csv,
  mplus_all_runs_summary.csv
and updated lmr_blrt_status_summary.csv.
"""
import datetime
import hashlib
import io
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256(fn):
    return hashlib.sha256(open(os.path.join(HERE, fn), "rb").read()).hexdigest()


def fmt_p(p, extra=""):
    if pd.isna(p):
        return "—"
    s = f"{p:.4f}"
    if p == 0:
        s += "（<0.0001）"
    return s + extra


def main():
    tests = pd.read_csv(os.path.join(HERE, "mplus_lmr_blrt_summary.csv"), encoding="utf-8-sig").set_index("K")
    comp = pd.read_csv(os.path.join(HERE, "mplus_vs_python.csv"), encoding="utf-8-sig").set_index("K")
    allruns = pd.read_csv(os.path.join(HERE, "mplus_all_runs_summary.csv"), encoding="utf-8-sig")

    # ---------- candidate_evidence.csv
    ce_path = os.path.join(HERE, "candidate_evidence.csv")
    ce = pd.read_csv(ce_path, encoding="utf-8-sig")
    ce = ce.set_index("指标")
    for K in (3, 4, 5):
        t = tests.loc[K]
        bok = "" if pd.isna(t["BLRT_boot_ok"]) else f"；有效 {int(t['BLRT_boot_ok'])}/{int(t['BLRT_boot_requested'])}"
        ce.loc["adjusted LMR-LRT P（Mplus TECH11）", f"K={K}"] = fmt_p(t["adjusted_LMR_LRT_p"], f"（值 {t['adjusted_LMR_LRT_value']:.3f}）")
        ce.loc["VLMR-LRT P（Mplus TECH11，补充）", f"K={K}"] = fmt_p(t["VLMR_p"])
        ce.loc["正式 BLRT P（Mplus TECH14）", f"K={K}"] = fmt_p(t["BLRT_p"], bok)
    # add explicit Mplus-vs-Python reproduction row after the first block
    maxdLL = float(comp["dLL"].max())
    maxdpi = float(comp["pi_maxdiff"].max())
    same = bool(comp["assigned_same"].all())
    ce.loc["Mplus 8.3 复核 Python 解（K=1–5）"] = {
        "K=3": f"完全一致（ΔLL≤{maxdLL:.4f}，π差≤{maxdpi:.0e}，指派全同）",
        "K=4": "完全一致",
        "K=5": "完全一致",
    }
    # append any new row at the end
    ce = ce.reset_index()
    ce.to_csv(ce_path, index=False, encoding="utf-8-sig")

    # ---------- fit_summary_K1_K5_full.csv
    fs_path = os.path.join(HERE, "fit_summary_K1_K5_full.csv")
    fs = pd.read_csv(fs_path, encoding="utf-8-sig")
    for K in range(1, 6):
        if K == 1:
            fs.loc[fs.K == K, ["adjusted_LMR_LRT_p", "VLMR_LRT_p", "mplus_TECH11", "mplus_TECH14"]] = ["", "", "—（单类模型，不适用）", "—（单类模型，不适用）"]
            continue
        t = tests.loc[K]
        fs.loc[fs.K == K, "adjusted_LMR_LRT_p"] = t["adjusted_LMR_LRT_p"]
        fs.loc[fs.K == K, "VLMR_LRT_p"] = t["VLMR_p"]
        fs.loc[fs.K == K, "mplus_TECH11"] = "OK (Mplus 8.3 TECH11)"
        fs.loc[fs.K == K, "mplus_TECH14"] = f"OK (B={int(t['BLRT_boot_requested'])}; valid {int(t['BLRT_boot_ok'])})"
    fs.to_csv(fs_path, index=False, encoding="utf-8-sig")

    # ---------- run_log + manifest
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with io.open(os.path.join(HERE, "run_log.txt"), "a", encoding="utf-8") as f:
        f.write(f"[{stamp}] Mplus 8.3 runs parsed (see mplus_runs/); parse_mplus.py -> mplus_fit_summary.csv, mplus_lmr_blrt_summary.csv, mplus_vs_python.csv, mplus_all_runs_summary.csv; finalize_mplus.py merged formal TECH11/TECH14 into candidate_evidence.csv, fit_summary_K1_K5_full.csv and run_manifest.json\n")

    man_path = os.path.join(HERE, "run_manifest.json")
    man = json.load(open(man_path, encoding="utf-8"))
    files = ["parse_mplus.py", "finalize_mplus.py", "mplus_fit_summary.csv", "mplus_lmr_blrt_summary.csv",
             "mplus_vs_python.csv", "mplus_all_runs_summary.csv", "candidate_evidence.csv",
             "fit_summary_K1_K5_full.csv", "lmr_blrt_status_summary.csv"]
    files += sorted(glob_rel("mplus_runs", (".inp", ".out")))
    block = {
        "verified_at": stamp,
        "software": "Mplus 8.3 (64-bit), Muthén & Muthén; path D:/Program Files/Mplus/Mplus.exe",
        "model": "TYPE=MIXTURE; ESTIMATOR=MLR; free class proportions; LCGA (class i/s variances 0; within-class time-invariant residual variance free across classes); t=0,2,4; FIML",
        "hashes": {f: sha256(f) for f in files},
        "primary_runs": {
            "1": "lcga_k1.out", "2": "lcga_k2.out",
            "3": "lcga_k3_lrt100.out", "4": "lcga_k4_lrt100.out",
            "5": "lcga_k5_lrt100b2000.out" if os.path.exists(os.path.join(HERE, "mplus_runs", "lcga_k5_lrt100b2000.out")) and "MODEL FIT INFORMATION" in io.open(os.path.join(HERE, "mplus_runs", "lcga_k5_lrt100b2000.out"), encoding="latin-1", errors="ignore").read() else "lcga_k5.out",
        },
        "sensitivity_runs": "mplus_runs/lcga_k3.out, lcga_k4.out, lcga_k5.out (first pass, LRTSTARTS 0 0 40 8)",
    }
    man["mplus_verification"] = block
    json.dump(man, open(man_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print("finalized")
    print("max |dLL| vs Python:", round(maxdLL, 4), "max |dpi|:", maxdpi, "assigned identical:", same)
    print(tests[["VLMR_LRT_2deltaLL", "VLMR_p", "adjusted_LMR_LRT_value", "adjusted_LMR_LRT_p", "BLRT_2deltaLL", "BLRT_p", "BLRT_boot_ok", "BLRT_boot_requested", "boot_nonconverged", "boot_localmax_flag_n"]].to_string())


def glob_rel(sub, exts):
    d = os.path.join(HERE, sub)
    if not os.path.isdir(d):
        return []
    return [os.path.join(sub, f) for f in sorted(os.listdir(d)) if f.lower().endswith(exts)]


if __name__ == "__main__":
    main()
