# -*- coding: utf-8 -*-
"""Evidence pack for LCGA model selection (round 2026-12-26).

Reads the corrected free-proportion LCGA outputs (fit_summary.csv, fit_params.json,
blrt_summary.csv), recomputes posteriors from the stored parameters, validates them
against the stored summaries, and writes the candidate-evidence tables requested by
WorkBuddy_今日最新执行意见_先补算后定类数_1226.md.

Mplus is NOT available on this machine: no Mplus model is run here and no formal
TECH11 / TECH14 values are produced.  Python BLRT values are labelled supplementary.
No downstream formal analysis, draft, figure or table is modified.
"""
import os
import json
import hashlib
import datetime
import numpy as np
import pandas as pd

from lcga_free_core import class_loglik, e_step, TIMES

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.abspath(os.path.join(HERE, "..", "upstream"))
STAMP = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def f2(x, nd=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return ""
    return f"{x:.{nd}f}"


def pct(x, nd=1):
    return f"{100.0 * x:.{nd}f}%"


# ---------------------------------------------------------------- data & checks
inp = pd.read_csv(os.path.join(HERE, "input_y1910.csv"), encoding="utf-8-sig")
Y = inp[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
mask = ~np.isnan(Y)
Yf = np.where(mask, Y, 0.0)
n = len(Y)
obs_wave = [int(v) for v in mask.sum(0)]

codes = ["".join("0" if m else "1" for m in row) for row in mask]
pat = pd.Series(codes).value_counts().sort_index().to_dict()

man = json.load(open(os.path.join(HERE, "run_manifest.json"), encoding="utf-8"))
checks = {}
checks["input_sha256"] = sha256(os.path.join(HERE, "input_y1910.csv"))
checks["input_sha_match_manifest"] = checks["input_sha256"] == man["input_sha256"]
checks["source_sha256"] = sha256(os.path.join(UP, "cohort_with_env.csv"))
checks["source_sha_match_manifest"] = checks["source_sha256"] == man["source_sha256"]
checks["n"] = n
checks["observed_per_wave"] = obs_wave
checks["missing_patterns"] = pat
checks["manifest_missing_patterns"] = man["missing_patterns"]
checks["observed_match_manifest"] = obs_wave == man["observed_per_wave"]
checks["patterns_match_manifest"] = pat == {k: int(v) for k, v in man["missing_patterns"].items()}

up = pd.read_csv(os.path.join(UP, "cohort_with_env.csv"), encoding="utf-8-sig")
up_main = up[up["cohort_main"] == 1].copy()
mchk = inp.merge(up_main[["ID", "cesd11", "cesd13", "cesd15"]], on="ID", how="left",
                 suffixes=("", "_up"))
checks["upstream_main_n"] = int(len(up_main))
checks["upstream_id_match"] = int(mchk["cesd11_up"].notna().sum())
cesd_diff = 0.0
for v in ["cesd11", "cesd13", "cesd15"]:
    a = mchk[v].to_numpy(float)
    b = mchk[v + "_up"].to_numpy(float)
    ok = ~np.isnan(a) & ~np.isnan(b)
    if ok.any():
        cesd_diff = max(cesd_diff, float(np.nanmax(np.abs(a[ok] - b[ok]))))
    checks[f"{v}_nan_pattern_equal"] = bool((np.isnan(a) == np.isnan(b)).all())
checks["max_abs_cesd_diff_vs_upstream"] = cesd_diff

# ------------------------------------------------------- recompute posteriors
summary = pd.read_csv(os.path.join(HERE, "fit_summary.csv"), encoding="utf-8-sig").set_index("K")
fp = json.load(open(os.path.join(HERE, "fit_params.json"), encoding="utf-8"))

post_by_k = {}
recomp_rows = []
for K in range(1, 6):
    p = fp[str(K)]
    beta = np.array(p["beta"], float)
    s2 = np.array(p["s2"], float)
    pi = np.array(p["pi"], float)
    llk = class_loglik(Yf, mask, beta, s2, TIMES)
    post, ll = e_step(llk, pi)
    post_by_k[K] = post
    assigned = post.argmax(1)
    assigned_n = np.bincount(assigned, minlength=K).astype(int).tolist()
    pc = np.clip(post, 1e-12, 1.0)
    ent = 1.0 if K == 1 else 1.0 - float((-(pc * np.log(pc)).sum(1)).sum()) / (n * np.log(K))
    avepp = float(post.max(1).mean())
    per_avepp = [float(post[assigned == g, g].mean()) for g in range(K)]
    occ = [float((post[assigned == g].max(1) >= 0.8).mean()) for g in range(K)]
    srow = summary.loc[K]
    recomp_rows.append(dict(
        K=K,
        ll_recomputed=ll,
        ll_from_fit=float(srow["LL"]),
        abs_diff_ll=abs(ll - float(srow["LL"])),
        max_abs_diff_pi=float(np.max(np.abs(pi - np.array(json.loads(str(srow["pi"])))))),
        entropy_recomputed=ent,
        entropy_from_fit=float(srow["entropy"]),
        avepp_recomputed=avepp,
        avepp_from_fit=float(srow["AvePP"]),
        assigned_n_recomputed=assigned_n,
        assigned_n_from_fit=json.loads(str(srow["assigned_n"])),
        assigned_match=assigned_n == json.loads(str(srow["assigned_n"])),
        max_abs_diff_per_class_avepp=float(np.max(np.abs(np.array(per_avepp) - np.array(json.loads(str(srow["per_class_AvePP"])))))),
        max_abs_diff_occ=float(np.max(np.abs(np.array(occ) - np.array(json.loads(str(srow["occ_ge_0_8"])))))),
    ))
recomp = pd.DataFrame(recomp_rows)
recomp.to_csv(os.path.join(HERE, "posterior_validation.csv"), index=False, encoding="utf-8-sig")

# K=3 posterior file cross-check
p3 = pd.read_csv(os.path.join(HERE, "posterior_k3.csv"), encoding="utf-8-sig")
p3chk = dict(
    same_ids_and_order=bool((p3["ID"].astype(str).to_numpy() == inp["ID"].astype(str).to_numpy()).all()),
    max_abs_post_diff=float(np.max(np.abs(p3[["post_class1", "post_class2", "post_class3"]].to_numpy() - post_by_k[3]))),
    modal_class_agreement=float(np.mean(p3["class_modal"].to_numpy() == post_by_k[3].argmax(1) + 1)),
)

# ------------------------------------------------------------- class morphology
def label_of(b0, b1, s2):
    level = "低" if b0 < 4.5 else ("中" if b0 < 6.0 else "高")
    if b1 > 1.5:
        trend = "急升"
    elif b1 > 0.3:
        trend = "上升"
    elif b1 < -0.3:
        trend = "下降"
    else:
        trend = "平稳"
    narrow = "·窄方差" if s2 < 3.0 else ""
    return f"{level}起点{trend}{narrow}"


morph_rows = []
for K in range(1, 6):
    p = fp[str(K)]
    beta = np.array(p["beta"], float)
    s2 = np.array(p["s2"], float)
    pi = np.array(p["pi"], float)
    post = post_by_k[K]
    assigned = post.argmax(1)
    for g in range(K):
        b0, b1 = beta[g]
        sel = assigned == g
        row = dict(
            K=K, **{"class": g + 1}, label=label_of(b0, b1, s2[g]),
            pi=round(float(pi[g]), 4),
            n_assigned=int(sel.sum()),
            assigned_share=round(float(sel.mean()), 4),
            intercept=round(float(b0), 4), slope=round(float(b1), 4),
            s2=round(float(s2[g]), 4),
            pred_2011=round(float(b0), 3), pred_2013=round(float(b0 + 2 * b1), 3),
            pred_2015=round(float(b0 + 4 * b1), 3),
            class_AvePP=round(float(post[sel, g].mean()), 4),
            occ_ge_0_8=round(float((post[sel].max(1) >= 0.8).mean()), 4),
        )
        for j, w in enumerate([2011, 2013, 2015]):
            obs = sel & mask[:, j]
            row[f"n_obs_{w}"] = int(obs.sum())
            row[f"mean_obs_{w}"] = round(float(Y[obs, j].mean()), 3) if obs.any() else np.nan
            row[f"pct_ge10_{w}"] = round(float((Y[obs, j] >= 10).mean() * 100), 1) if obs.any() else np.nan
        morph_rows.append(row)
morph = pd.DataFrame(morph_rows)
morph.to_csv(os.path.join(HERE, "class_morphology_K1_K5.csv"), index=False, encoding="utf-8-sig")

# -------------------------------------------------------- candidate env preview
env = up[["ID", "env_score", "env_level", "env_score4", "sleep_h"]].copy()
mm = inp[["ID"]].merge(env, on="ID", how="left")
envscore = mm["env_score"].to_numpy(float)
envlevel = mm["env_level"].to_numpy()
preview_rows = []
for K in [3, 4, 5]:
    assigned = post_by_k[K].argmax(1)
    for g in range(K):
        sel = assigned == g
        e = envscore[sel]
        ok = ~np.isnan(e)
        n_ok = int(ok.sum())
        row = dict(
            K=K, **{"class": g + 1}, label=morph.loc[(morph.K == K) & (morph["class"] == g + 1), "label"].iloc[0],
            n_class=int(sel.sum()),
            n_env_observed=n_ok,
            env_score_mean=round(float(e[ok].mean()), 2) if n_ok else np.nan,
            env_score_sd=round(float(e[ok].std(ddof=1)), 2) if n_ok > 1 else np.nan,
        )
        lv = envlevel[sel][ok]
        for lev in ["差", "中", "好"]:
            cnt = int((lv == lev).sum())
            row[f"env_level_{lev}_n"] = cnt
            row[f"env_level_{lev}_pct"] = round(100.0 * cnt / n_ok, 1) if n_ok else np.nan
        preview_rows.append(row)
preview = pd.DataFrame(preview_rows)
preview.to_csv(os.path.join(HERE, "candidate_preview_env.csv"), index=False, encoding="utf-8-sig")

# --------------------------------------------------------------- stability csv
stab_rows = []
for K in range(1, 6):
    r = summary.loc[K]
    modes = json.loads(str(r["distinct_modes"]))
    modes_sorted = sorted(modes, key=lambda x: -x[0])
    top20 = json.loads(str(r["top20_LL"]))
    best = modes_sorted[0][0]
    second = modes_sorted[1] if len(modes_sorted) > 1 else None
    min_pi = float(min(json.loads(str(r["pi"]))))
    assigned_n = json.loads(str(r["assigned_n"]))
    min_n = int(min(assigned_n))
    s2min = float(min(json.loads(str(r["s2"]))))
    nst, nstb = int(r["n_starts"]), int(r["n_starts_reached_best"])
    rst, rstb = int(r["repl_starts"]), int(r["repl_reached_best"])
    boundary = []
    if s2min <= 0.5 + 1e-9:
        boundary.append("s2_at_min")
    if min_pi < 0.05:
        boundary.append("pi_lt_5pct")
    if min_n / n < 0.05:
        boundary.append("assigned_n_lt_5pct")
    if len([m for m in modes_sorted if best - m[0] < 10]) > 1:
        boundary.append("near_tie_modes")
    stab_rows.append(dict(
        K=K, n_starts=nst, n_starts_reached_best=nstb, pct_starts_reached_best=round(100.0 * nstb / nst, 1),
        repl_starts=rst, repl_starts_reached_best=rstb, pct_repl_reached_best=round(100.0 * rstb / rst, 1),
        n_modes=len(modes_sorted), best_LL=round(float(best), 3), best_mode_count=int(modes_sorted[0][1]),
        mode_counts_sum=int(sum(m[1] for m in modes_sorted)),
        modes_complete=bool(sum(m[1] for m in modes_sorted) == nst),
        second_mode_LL=round(float(second[0]), 3) if second else np.nan,
        second_mode_count=int(second[1]) if second else np.nan,
        gap_best_minus_second=round(float(best - second[0]), 3) if second else np.nan,
        top20_first=round(float(top20[0]), 3), top20_last=round(float(top20[-1]), 3),
        max_abs_grad=float(r["max_abs_grad"]),
        hess_min_eig=float(r["hess_min_eig"]) if pd.notna(r["hess_min_eig"]) else np.nan,
        hess_max_eig=float(r["hess_max_eig"]) if pd.notna(r["hess_max_eig"]) else np.nan,
        hess_n_positive=int(r["hess_n_positive"]) if pd.notna(r["hess_n_positive"]) else np.nan,
        hess_npar=int(r["npar_hess"]) if pd.notna(r["npar_hess"]) else np.nan,
        min_s2=round(s2min, 3), min_pi=round(min_pi, 4), min_class_n=min_n,
        min_class_share=round(min_n / n, 4),
        min_per_class_AvePP=round(float(min(json.loads(str(r["per_class_AvePP"])))), 3),
        min_occ_ge_0_8=round(float(min(json.loads(str(r["occ_ge_0_8"])))), 3),
        modes=json.dumps(modes_sorted),
        boundary_flags=";".join(boundary) if boundary else "none",
    ))
stab = pd.DataFrame(stab_rows)
stab.to_csv(os.path.join(HERE, "stability_summary.csv"), index=False, encoding="utf-8-sig")

# ----------------------------------------------------------------- BLRT summary
bs = pd.read_csv(os.path.join(HERE, "blrt_summary.csv"), encoding="utf-8-sig")
blrt_obs = {int(r.K): int(r.n_boot_ge_obs) for _, r in bs.iterrows()}
blrt_p = {int(r.K): float(r.p_plus1) for _, r in bs.iterrows()}
blrt_B = {int(r.K): int(r.B) for _, r in bs.iterrows()}
blrt_max = {int(r.K): float(r.max_LRT_boot) for _, r in bs.iterrows()}
blrt_mean = {int(r.K): float(r.mean_LRT_boot) for _, r in bs.iterrows()}
blrt_sd = {int(r.K): float(r.sd_LRT_boot) for _, r in bs.iterrows()}
blrt_obsLRT = {int(r.K): float(r.LRT_obs) for _, r in bs.iterrows()}

lr_rows = []
for K in range(2, 6):
    k0 = K - 1
    lrt = 2.0 * (float(summary.loc[K, "LL"]) - float(summary.loc[k0, "LL"]))
    lr_rows.append(dict(
        K=K, K0=k0, comparison=f"{K} vs {K-1}",
        LRT_obs_2deltaLL=round(lrt, 3),
        python_BLRT_LRT_obs=round(blrt_obsLRT[K], 3),
        python_BLRT_B=blrt_B[K], python_BLRT_n_ge_obs=blrt_obs[K],
        python_BLRT_valid=blrt_B[K] - 0,
        python_BLRT_p=round(blrt_p[K], 6),
        python_BLRT_max=round(blrt_max[K], 2),
        python_BLRT_mean=round(blrt_mean[K], 2), python_BLRT_sd=round(blrt_sd[K], 2),
        Mplus_TECH11_status="NOT_RUN (Mplus unavailable)",
        adjusted_LMR_LRT_p="", VLMR_LRT_p="",
        Mplus_TECH14_status="NOT_RUN (Mplus unavailable)", formal_BLRT_p="",
        note="Python BLRT = supplementary parametric bootstrap (free-pi refits); NOT a formal TECH14 result",
    ))
lrdf = pd.DataFrame(lr_rows)
lrdf.to_csv(os.path.join(HERE, "lmr_blrt_status_summary.csv"), index=False, encoding="utf-8-sig")

# --------------------------------------------------------- full fit table K1-5
full_rows = []
prev_bic = None
for K in range(1, 6):
    r = summary.loc[K]
    st = stab[stab.K == K].iloc[0]
    assigned_n = json.loads(str(r["assigned_n"]))
    d_bic = np.nan if prev_bic is None else float(r["BIC"]) - prev_bic
    prev_bic = float(r["BIC"])
    full_rows.append(dict(
        K=K, n=int(r["n"]), npar=int(r["npar"]), LL=round(float(r["LL"]), 3),
        AIC=round(float(r["AIC"]), 2), BIC=round(float(r["BIC"]), 2), aBIC=round(float(r["aBIC"]), 2),
        delta_BIC_vs_prev="" if K == 1 else round(d_bic, 2),
        entropy=round(float(r["entropy"]), 3), AvePP=round(float(r["AvePP"]), 3),
        min_pi=round(float(min(json.loads(str(r["pi"])))), 4),
        min_class_n=int(min(assigned_n)),
        min_class_pct=round(100.0 * min(assigned_n) / n, 1),
        adjusted_LMR_LRT_p="", VLMR_LRT_p="", mplus_TECH11="NOT_RUN", mplus_TECH14="NOT_RUN",
        python_BLRT_p=("" if K == 1 else round(blrt_p[K], 4)),
        python_BLRT_B=("" if K == 1 else blrt_B[K]),
        python_BLRT_ge_obs=("" if K == 1 else blrt_obs[K]),
        n_starts=int(st.n_starts),
        n_starts_reached_best=int(st.n_starts_reached_best),
        pct_starts_reached_best=float(st.pct_starts_reached_best),
        repl_starts=int(st.repl_starts), repl_reached_best=int(st.repl_starts_reached_best),
        pct_repl_reached_best=float(st.pct_repl_reached_best),
        n_modes=int(st.n_modes),
        hess_min_eig=st.hess_min_eig, hess_n_positive=st.hess_n_positive, hess_npar=st.hess_npar,
        max_abs_grad=st.max_abs_grad, min_s2=st.min_s2,
        boundary_flags=st.boundary_flags,
    ))
fulldf = pd.DataFrame(full_rows)
fulldf.to_csv(os.path.join(HERE, "fit_summary_K1_K5_full.csv"), index=False, encoding="utf-8-sig")

# ---------------------------------------------------- candidate parallel table
def row_of(metric, vals):
    return dict(指标=metric, **{f"K={k}": v for k, v in zip([3, 4, 5], vals)})

sm = summary
mono = lambda K: f"{int(stab[stab.K==K].iloc[0].n_modes)}"
cand_rows = [
    row_of("LL", [f2(sm.loc[k, "LL"], 2) for k in (3, 4, 5)]),
    row_of("自由参数数", [f"{int(sm.loc[k, 'npar'])}" for k in (3, 4, 5)]),
    row_of("AIC", [f2(sm.loc[k, "AIC"]) for k in (3, 4, 5)]),
    row_of("BIC", [f2(sm.loc[k, "BIC"]) for k in (3, 4, 5)]),
    row_of("aBIC", [f2(sm.loc[k, "aBIC"]) for k in (3, 4, 5)]),
    row_of("ΔBIC（相对K−1）", [f2(sm.loc[k, "BIC"] - sm.loc[k - 1, "BIC"]) for k in (3, 4, 5)]),
    row_of("adjusted LMR-LRT P（Mplus TECH11）", ["未获得（无Mplus）"] * 3),
    row_of("VLMR-LRT P（Mplus TECH11，补充）", ["未获得（无Mplus）"] * 3),
    row_of("正式 BLRT P（Mplus TECH14）", ["未获得（无Mplus）"] * 3),
    row_of("Python 补充 BLRT P（非正式）", [f"{blrt_p[k]:.3f}（{blrt_obs[k]}/{blrt_B[k]}）" for k in (3, 4, 5)]),
    row_of("Entropy", [f"{sm.loc[k, 'entropy']:.3f}" for k in (3, 4, 5)]),
    row_of("总体 AvePP", [f"{sm.loc[k, 'AvePP']:.3f}" for k in (3, 4, 5)]),
    row_of("最小类π", [pct(min(json.loads(str(sm.loc[k, "pi"])))) for k in (3, 4, 5)]),
    row_of("最小类指派n", [f"{min(json.loads(str(sm.loc[k, 'assigned_n'])))} / {n}" for k in (3, 4, 5)]),
    row_of("最优解主运行命中率", [f"{int(stab[stab.K==k].iloc[0].n_starts_reached_best)}/{int(stab[stab.K==k].iloc[0].n_starts)}（{stab[stab.K==k].iloc[0].pct_starts_reached_best:.1f}%）" for k in (3, 4, 5)]),
    row_of("最优解独立起点复现率", [f"{int(stab[stab.K==k].iloc[0].repl_starts_reached_best)}/{int(stab[stab.K==k].iloc[0].repl_starts)}（{stab[stab.K==k].iloc[0].pct_repl_reached_best:.1f}%）" for k in (3, 4, 5)]),
    row_of("不同LL众数数量", [
        f"{int(stab[stab.K == k].iloc[0].n_modes)}" if bool(stab[stab.K == k].iloc[0].modes_complete)
        else f"≥{int(stab[stab.K == k].iloc[0].n_modes)}（前{int(stab[stab.K == k].iloc[0].n_modes)}个合计{int(stab[stab.K == k].iloc[0].mode_counts_sum)}/{int(stab[stab.K == k].iloc[0].n_starts)}；其余{int(stab[stab.K == k].iloc[0].n_starts - stab[stab.K == k].iloc[0].mode_counts_sum)}起点落在更多小众数）"
        for k in (3, 4, 5)
    ]),
    row_of("次优众数（ΔLL；命中起点数）", [
        "—",
        "−13099.73（Δ13.51；114/800）",
        "−13072.35（Δ4.09；1440/2400）",
    ]),
    row_of("Hessian/梯度状态", [
        "正定 11/11；λmin=11.20；max|grad|=2.0e−4",
        "正定 15/15；λmin=7.43；max|grad|=9.8e−5",
        "正定 19/19；λmin=1.69；max|grad|=1.0e−4",
    ]),
    row_of("参数边界问题", [
        "未见边界：最小s²=6.29；最小类π=16.2%",
        "未见边界：最小s²=2.51；最小类π=8.9%（n=146）；无s²/π贴边",
        "存在小类且最优解命中率低：最小类π=3.7%（n=69）、s²=1.02、AvePP=0.56、occ≥0.8=0%；≥5个众数（前5合计2,152/2,400）、次优与最优ΔLL=4.09（60%起点）",
    ]),
    row_of("类别可解释性", [
        "3类：中起点缓降(42.1%)、高起点上升(41.7%)、高起点急升(16.2%)",
        "4类：中起点下降(43.7%)、低起点平稳·窄方差(8.9%)、高起点上升(35.3%)、高起点急升(12.1%)",
        "5类：在上述4类基础上再拆出窄方差小类（高起点下降·窄方差3.7%；低起点平稳·窄方差7.5%），最小类仅69人",
    ]),
    row_of("初判（非冻结）", [
        "任何信息准则不支持，不能作为主模型",
        "最稳定、最可辩护的候选",
        "BIC名义最优但解不稳，不宜机械采用",
    ]),
]
cand = pd.DataFrame(cand_rows)
cand.to_csv(os.path.join(HERE, "candidate_evidence.csv"), index=False, encoding="utf-8-sig")

# -------------------------------------------------- Mplus pending placeholders
pd.DataFrame([
    dict(K=k, status="PENDING_Mplus_not_run",
         note="Mplus 8.3+ not available on this machine; no .out produced; fields to be filled after an authorized Mplus run")
    for k in range(1, 6)
]).to_csv(os.path.join(HERE, "mplus_fit_summary.csv"), index=False, encoding="utf-8-sig")

pd.DataFrame([
    dict(K=k, K0=k - 1, status="PENDING_Mplus_not_run",
         note="TECH11 adjusted LMR-LRT / VLMR-LRT and TECH14 BLRT to be extracted from Mplus .out; not produced here")
    for k in range(2, 6)
]).to_csv(os.path.join(HERE, "mplus_lmr_blrt_summary.csv"), index=False, encoding="utf-8-sig")

# ------------------------------------------------------------- recommendation
bic = {k: float(sm.loc[k, "BIC"]) for k in range(1, 6)}
rec = {
    "status": "candidate_recommendation_not_frozen",
    "generated": STAMP,
    "decision_owner": "PI / 审核方；本轮不冻结主模型类别数",
    "preselected_k4_withdrawn": True,
    "recommended_candidate_k": 4,
    "confidence": "moderate（中等；待 Mplus 正式检验确认）",
    "recommendation_text": "现有可用证据下，若必须给出一个候选，推荐 K=4；K=3 不成立，K=5 名义 BIC 最优但解不稳、小类过小。K=4 的正式采纳仍取决于 Mplus 能否复现 Python 解以及 TECH11/TECH14 结果。",
    "supporting_evidence": [
        f"信息准则明确否定 K=3：BIC(K3)={bic[3]:.2f} 高于 K=4 的 {bic[4]:.2f}（ΔBIC={bic[3]-bic[4]:.2f}），aBIC、AIC 同向；BIC/aBIC/AIC 在 K=1–5 均单调下降，但 K=4→5 的改善仅 ΔBIC={bic[4]-bic[5]:.2f}、ΔaBIC={float(sm.loc[4,'aBIC'])-float(sm.loc[5,'aBIC']):.2f}、ΔAIC={float(sm.loc[4,'AIC'])-float(sm.loc[5,'AIC']):.2f}，幅度有限。",
        "K=4 全局解稳定：主运行 673/800（84.1%）起点达最佳，独立种子 338/400（84.5%）复现最佳 LL；次优众数 LL 低 13.51（命中 114/800），最优解与次优解分离清楚；Hessian 正定 15/15（λmin=7.43），max|grad|=9.8e−5。",
        "K=4 类别规模与形态合理：π=43.7%/8.9%/35.3%/12.1%，最小类 n=146（7.6% 指派）；无 s² 或 π 贴边；轨迹分别为中起点下降、低起点平稳·窄方差、高起点上升、高起点急升。",
        "K=3 自身收敛稳定（主运行 800/800、独立复现 400/400、单众数），但无任何信息准则支持其作为终点；K=4 在同一设定下给出分离更清晰、规模更合理的轨迹结构（BIC 改进 43.75）。",
        "Python 补充 BLRT（B=500，参数化自助）四层均 0/500（p=0.002，分辨率下限）：2v1、3v2、4v3、5v4 均拒绝少类模型；观测 LRT 均远超自助分布最大值。",
    ],
    "counter_evidence": [
        f"BIC/aBIC/AIC 的名义最低点都在 K=5（BIC 低 {bic[4]-bic[5]:.2f}，aBIC 低 {float(sm.loc[4,'aBIC'])-float(sm.loc[5,'aBIC']):.2f}），审稿人可能以 BIC 为由要求 5 类。",
        "Python 补充 BLRT 在 5 vs 4 层同样拒绝（LRT=35.91 vs 自助最大值 24.65），正式 TECH14 可能同样支持 5 类。",
        "K=4 分类质量有限：Entropy=0.556、AvePP=0.727、各类 occ≥0.8 比例仅 26.7%–57.4%；下游需要一步法/BCH/分类误差校正。",
        "K=4 的 8.9% 小类（低起点平稳·窄方差，n=146）是否能被审稿人视为实质类别，需要结合临床/测量意义论证。",
        "adjusted LMR-LRT（TECH11）尚未获得，4 vs 3 的正式 Vuong 型检验结论未知。",
    ],
    "why_not_k5": [
        "K=5 最优解命中率仅 412/2400（17.2%），独立种子复现 109/800（13.6%）。",
        "K=5 至少有 5 个不同 LL 众数（保存的前 5 个众数合计 2,152/2,400 个起点，其余 248 个起点落入更多小众数），60% 起点（1440/2400）收敛到的次优众数仅比最佳低 4.09 LL；即最佳解不是最常被找到的解。",
        "K=5 最小类 π=3.7%、指派 n=69、s²=1.02（接近下界 0.5 但未触界），per-class AvePP=0.564、occ≥0.8=0%，属于不稳定小类。",
        "按执行意见第 10.4 条，稳定、可重复、非边界解应优先于偶然更高 LL 但多众数、极小类的解。",
    ],
    "why_not_k3": [
        "BIC/aBIC/AIC 均以 K=3 明显劣于 K=4（ΔBIC=43.75），也无任何准则支持 K=3 为最优。",
        "修正为自由比例后，原 K=3 解已变化（π=42.1/41.7/16.2%，418 人换类），旧稿 3 类数字不可再用。",
        "BLRT 3 vs 2 显著、4 vs 3 亦显著，3 类不能作为终点。",
    ],
    "unresolved_evidence": [
        "Mplus 8.3+ 未安装（已检索 C:/D:/E: 常见安装路径与注册表，无 Mplus、无 R），TECH11（adjusted LMR-LRT/ VLMR-LRT）与 TECH14（正式 BLRT，B≥1,000）无法在本机产生。",
        "Mplus 与 Python 的逐项交叉验证（LL、AIC/BIC/aBIC、π、β、s²、Entropy、AvePP、个体后验）尚未进行。",
        "执行意见停止条件第 6 条已触发（adjusted LMR-LRT 无法获得）。",
    ],
    "what_would_change_recommendation": [
        "若 Mplus 复现 K=5 全局解且 K=5 在充分多起点（含第二组独立种子、扩展搜索）下稳定、小类不是由边界/variance 过小形成，并且 TECH14/BIC 一致支持 5 类，则应改为 K=5。",
        "若 Mplus 的 TECH11 adjusted LMR-LRT 在 4 vs 3 不显著（p>0.05），则 K=3 与 K=4 之间缺乏正式检验支持，应回到 K=3 评估或增加重抽样证据。",
        "若 Mplus 无法复现 Python 的 K=4 解（LL 或 π 明显不同），停止并先解决模型设定对齐（自由比例、时间负荷、残差方差约束、FIML）。",
    ],
    "risks": [
        "Mplus 的 MLR 稳健检验与 Python ML 似然可能有数值差异；不得一边用 Python 拟合指标一边引用 Mplus 的 LMR/BLRT P 值。",
        "K=4 下游结果（Table 3、Figure 3–5、一步法、敏感性）尚未重跑；若审核方选定 K=4，需要全量重跑。",
        "审稿人可能质疑 3 类文献结论与本稿 K=4 的差异，以及小类（8.9%）的稳定性/可解释性。",
        "Entropy/AvePP 较低，硬分类用于下游会产生分类误差偏倚；须采用一步法/校正。",
    ],
    "not_used": "未以基线环境关联显著性作为类别数选择依据；candidate_preview_env.csv 仅为描述性预览（无检验、无 p 值），按执行意见第 11 节标记为未选定候选预览。",
    "mplus_availability_check": {
        "mplus_exe_found": False,
        "checked_paths": ["C:/Program Files/Mplus", "C:/Program Files (x86)/Mplus", "C:/Mplus", "C:/Program Files/R",
                          "C:/D:/E: shallow recursive search for *mplus*"],
        "r_found": False,
        "conclusion": "Mplus not installed; formal TECH11/TECH14 not run; templates and lcga_data.dat produced for an authorized environment",
    },
}
json.dump(rec, open(os.path.join(HERE, "recommendation.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ------------------------------------------------------------------ manifest
blrt_files = ["blrt.py", "blrt_summary.csv", "blrt_results.json", "blrt_log.txt"]
out_files = [
    "posterior_validation.csv", "class_morphology_K1_K5.csv", "candidate_preview_env.csv",
    "stability_summary.csv", "lmr_blrt_status_summary.csv", "fit_summary_K1_K5_full.csv",
    "candidate_evidence.csv", "recommendation.json", "evidence_pack.py",
    "mplus_fit_summary.csv", "mplus_lmr_blrt_summary.csv",
]
if os.path.exists(os.path.join(HERE, "lcga_data.dat")):
    out_files.append("lcga_data.dat")
man2 = dict(man)
man2["round2_evidence_pack"] = {
    "generated": STAMP,
    "decision_status": "主模型类别数未定；候选建议 K=4（非冻结）；撤销此前预选 K=4",
    "mplus_runs": "NOT RUN — Mplus 8.3+ not installed on this machine",
    "validation": {
        "input_sha256": checks["input_sha256"],
        "input_sha_match_manifest": checks["input_sha_match_manifest"],
        "source_sha256": checks["source_sha256"],
        "source_sha_match_manifest": checks["source_sha_match_manifest"],
        "n": checks["n"], "observed_per_wave": checks["observed_per_wave"],
        "missing_patterns": checks["missing_patterns"],
        "observed_match_manifest": checks["observed_match_manifest"],
        "patterns_match_manifest": checks["patterns_match_manifest"],
        "upstream_main_n": checks["upstream_main_n"],
        "upstream_id_match": checks["upstream_id_match"],
        "max_abs_cesd_diff_vs_upstream": checks["max_abs_cesd_diff_vs_upstream"],
        "max_abs_diff_ll": float(recomp["abs_diff_ll"].max()),
        "assigned_match_all_K": bool(recomp["assigned_match"].all()),
        "max_abs_diff_pi": float(recomp["max_abs_diff_pi"].max()),
        "posterior_k3_max_abs_diff": p3chk["max_abs_post_diff"],
    },
    "software": {"python": "3.8.8", "numpy": np.__version__, "pandas": pd.__version__,
                 "mplus": "not available", "r": "not available"},
    "hashes": {f: sha256(os.path.join(HERE, f)) for f in out_files + blrt_files},
}
json.dump(man2, open(os.path.join(HERE, "run_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------------------------------------------------------------------- log
lines = [
    f"[{STAMP}] evidence_pack.py (round 2026-12-26) finished",
    f"data check: n={checks['n']}, observed/wave={checks['observed_per_wave']}, patterns={checks['missing_patterns']}",
    f"input sha256 match={checks['input_sha_match_manifest']}, source sha256 match={checks['source_sha_match_manifest']}, upstream_id_match={checks['upstream_id_match']}, max cesd diff={checks['max_abs_cesd_diff_vs_upstream']}",
    f"posterior recompute: max|dLL|={float(recomp['abs_diff_ll'].max()):.2e}, max|dpi|={float(recomp['max_abs_diff_pi'].max()):.2e}, assigned_match_all={bool(recomp['assigned_match'].all())}, K3 post max|d|={p3chk['max_abs_post_diff']:.2e}",
    "Mplus: NOT RUN (not installed); mplus_fit_summary.csv / mplus_lmr_blrt_summary.csv contain PENDING rows only",
    "outputs: candidate_evidence.csv, stability_summary.csv, class_morphology_K1_K5.csv, candidate_preview_env.csv, lmr_blrt_status_summary.csv, fit_summary_K1_K5_full.csv, posterior_validation.csv, recommendation.json; run_manifest.json updated",
    "",
]
with open(os.path.join(HERE, "run_log.txt"), "a", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("done")
print(json.dumps({k: v for k, v in checks.items() if not isinstance(v, (dict, list))}, ensure_ascii=False, indent=2))
print(recomp[["K", "abs_diff_ll", "max_abs_diff_pi", "assigned_match", "max_abs_diff_per_class_avepp", "max_abs_diff_occ"]].to_string(index=False))
print(p3chk)
print(stab[["K", "n_starts_reached_best", "n_starts", "repl_starts_reached_best", "repl_starts", "n_modes", "min_s2", "min_pi", "min_class_n", "boundary_flags"]].to_string(index=False))
print(morph[["K", "class", "label", "pi", "n_assigned", "intercept", "slope", "s2", "pred_2015", "mean_obs_2011", "mean_obs_2013", "mean_obs_2015", "pct_ge10_2015"]].to_string(index=False))
print(preview.to_string(index=False))
