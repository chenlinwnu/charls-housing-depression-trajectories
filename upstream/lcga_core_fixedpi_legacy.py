# -*- coding: utf-8 -*-
"""
04_lcga_trajectory.py
研究一 · 失眠→抑郁转化轨迹（LCGA，三点线性，K=3 主模型）

口径（2026-10-29 定稿）
  · 时点：2011 / 2013 / 2015，t = 0 / 2 / 4（年）
  · 形状：线性（每类 beta0 + beta1·t）
  · 类数：固定 3 类为主模型；K=1..5 全部拟合，仅作定类依据说明
  · 估计：LCGA —— 类内增长因子方差固定为 0，保留类内残差方差 sigma2_g
  · 缺失：FIML，按个体实际观测时点计算似然（MAR），保留全部 1,910 人
  · 环境：env_level 三档（差/中/好），以「差」为参照，直接进入 EM 一步估计
          （Nagin 的 risk 选项），不做两步硬分类

输出
  traj_Kcompare.csv       1–5 类拟合指标
  traj_class_profile.csv  3 类轨迹参数（无条件模型）
  traj_feat.csv           3 类人群特征（含新发抑郁率、环境分布）
  traj_or.csv             环境三档 → 轨迹类别的 OR（聚类稳健 95%CI）
  traj_posterior.csv      个体后验概率与类别归属
  旧版_三类轨迹草图.png      三类轨迹图
"""

import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "cohort_with_env.csv")

TIMES = np.array([0.0, 2.0, 4.0])
YEARS = ["2011", "2013", "2015"]
CLASS_LABEL = {1: "类1 低位下降", 2: "类2 平稳维持", 3: "类3 快速上升"}


# ----------------------------------------------------------------------
# 基础工具
# ----------------------------------------------------------------------
def logsumexp(a, axis=1, keepdims=True):
    mx = np.max(a, axis=axis, keepdims=True)
    out = np.log(np.sum(np.exp(a - mx), axis=axis, keepdims=True)) + mx
    if not keepdims:
        out = np.squeeze(out, axis=axis)
    return out


def softmax_rows(a):
    a = a - a.max(1, keepdims=True)
    e = np.exp(a)
    return e / e.sum(1, keepdims=True)


def class_loglik(Yf, mask, beta, s2, t):
    n, T = Yf.shape
    K = beta.shape[0]
    mu = np.stack([beta[g, 0] + beta[g, 1] * t for g in range(K)])   # K x T
    resid = Yf[None, :, :] - mu[:, None, :]
    ll = -0.5 * (np.log(2 * np.pi * s2)[:, None, None] + resid ** 2 / s2[:, None, None])
    ll = np.where(mask[None, :, :], ll, 0.0)
    return ll.sum(2).T                                              # n x K


def posterior(Yf, mask, beta, s2, t, gamma=None, Xcov=None, return_ind=False):
    K = beta.shape[0]
    ll = class_loglik(Yf, mask, beta, s2, t)
    if gamma is None:
        joint = ll - np.log(K)                     # 均匀先验 1/K，保证与带协变量模型同一尺度
    else:
        eta = np.column_stack([np.zeros(ll.shape[0]), Xcov @ gamma.T])
        joint = eta - logsumexp(eta, axis=1, keepdims=True) + ll
    lse = logsumexp(joint, axis=1, keepdims=True)
    post = np.exp(joint - lse)
    if return_ind:
        return post, lse.ravel(), post
    return post, lse.sum()


def m_step_beta(Yf, mask, post, t, min_s2=0.5):
    K = post.shape[1]
    Tn = Yf.shape[1]
    beta = np.zeros((K, 2))
    s2 = np.zeros(K)
    X = np.column_stack([np.ones(Tn), t])
    for g in range(K):
        w = post[:, [g]] * mask
        sw = w.sum(0)
        A = X.T @ (X * sw[:, None])
        b = X.T @ (w * Yf).sum(0)
        beta[g] = np.linalg.solve(A, b)
        mu = beta[g, 0] + beta[g, 1] * t
        s2[g] = max((w * (Yf - mu) ** 2).sum() / w.sum(), min_s2)
    return beta, s2


def m_step_gamma(post, Xcov, ridge=1e-6, iters=10):
    n, K = post.shape
    p = Xcov.shape[1]
    G = np.zeros((K - 1, p))
    Yd = post[:, 1:]
    cur = -np.inf
    for _ in range(iters):
        eta = np.column_stack([np.zeros(n), Xcov @ G.T])
        P = softmax_rows(eta)
        cur = np.sum(post * np.log(P + 1e-300))      # Q 含参照类，否则线搜索判据失效
        grad = np.zeros_like(G)
        H = np.zeros((p * (K - 1), p * (K - 1)))
        for k in range(K - 1):
            grad[k] = Xcov.T @ (Yd[:, k] - P[:, k + 1])
            wk = P[:, k + 1] * (1 - P[:, k + 1])
            H[k * p:(k + 1) * p, k * p:(k + 1) * p] = Xcov.T @ (Xcov * wk[:, None])
        H += ridge * np.eye(p * (K - 1))
        try:
            step = np.linalg.solve(H, grad.ravel()).reshape(K - 1, p)
        except np.linalg.LinAlgError:
            break
        alpha = 1.0
        moved = False
        for _ in range(8):
            G2 = G + alpha * step
            P2 = softmax_rows(np.column_stack([np.zeros(n), Xcov @ G2.T]))
            new = np.sum(post * np.log(P2 + 1e-300))
            if new >= cur - 1e-9:
                G, moved = G2, True
                break
            alpha *= 0.5
        if not moved or np.max(np.abs(alpha * step)) < 1e-7:
            break
    return G


# ----------------------------------------------------------------------
# 拟合
# ----------------------------------------------------------------------
def fit(Y, K, cov=None, n_starts=40, max_iter=400, tol=1e-8, seed=20261029, init=None):
    n, Tn = Y.shape
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    t = TIMES[:Tn]
    rng = np.random.default_rng(seed)
    Xcov = np.column_stack([np.ones(n), cov]) if cov is not None else None

    starts = []
    if init is not None:
        starts.append(init)
    for _ in range(n_starts):
        b = np.column_stack([rng.uniform(2.0, 9.0, K), rng.uniform(-1.5, 2.5, K)])
        starts.append((b, np.full(K, 9.0)))

    best = None
    for (b0, s0) in starts:
        beta, s2 = b0.copy(), s0.copy()
        gamma = np.zeros((K - 1, Xcov.shape[1])) if Xcov is not None else None
        prev, ll, it = -np.inf, -np.inf, 0
        for it in range(max_iter):
            post, ll = posterior(Yf, mask, beta, s2, t, gamma, Xcov)
            if ll - prev < tol and it > 5:
                break
            prev = ll
            beta, s2 = m_step_beta(Yf, mask, post, t)
            if Xcov is not None:
                gamma = m_step_gamma(post, Xcov)
        post, ll = posterior(Yf, mask, beta, s2, t, gamma, Xcov)

        # 标签规范化：按斜率升序（类1 最平，类K 上升最快）
        order = np.argsort(beta[:, 1])
        beta, s2, post = beta[order], s2[order], post[:, order]
        if Xcov is not None and gamma is not None:
            gamma = m_step_gamma(post, Xcov)
            post, ll = posterior(Yf, mask, beta, s2, t, gamma, Xcov)

        if best is None or ll > best["ll"] + 1e-6:
            best = dict(ll=ll, beta=beta.copy(), s2=s2.copy(), post=post.copy(),
                        gamma=None if gamma is None else gamma.copy(), iter=it)
    return best


def metrics(res, n, K, pcov=0):
    ll = res["ll"]
    npar = K * 3 + (K - 1) + (0 if pcov == 0 else (K - 1) * pcov)
    p = np.clip(res["post"], 1e-12, 1)
    ent = 1 - (-(p * np.log(p)).sum(1)).sum() / (n * np.log(K)) if K > 1 else 1.0
    share = p.mean(0)
    return dict(类数=K, 对数似然=ll, 自由参数=npar,
                AIC=-2 * ll + 2 * npar,
                BIC=-2 * ll + npar * np.log(n),
                aBIC=-2 * ll + npar * np.log((n + 2) / 24.0),
                entropy=ent, 最小组占比=share.min(),
                各类占比=" / ".join("%.1f%%" % (100 * s) for s in share))


# ----------------------------------------------------------------------
# 稳健标准误（聚类 sandwich）
# ----------------------------------------------------------------------
def pack(beta, s2, gamma):
    parts = [beta.ravel(), np.log(s2)]
    if gamma is not None:
        parts.append(gamma.ravel())
    return np.concatenate(parts)


def unpack(theta, K, pcov):
    beta = theta[:2 * K].reshape(K, 2)
    s2 = np.exp(theta[2 * K:3 * K])
    gamma = None
    if pcov > 0:
        gamma = theta[3 * K:].reshape(K - 1, pcov)
    return beta, s2, gamma


def vcov_cluster(theta, Yf, mask, t, K, Xcov, clu):
    """按户聚合的 sandwich 协方差：A = Hessian(-LL)，meat = Σ_c s_c s_c'"""
    n, Tn = Yf.shape
    pcov = Xcov.shape[1]
    p = len(theta)

    def ind_loglik(th):
        beta, s2, gamma = unpack(th, K, pcov)
        _, lse, _ = posterior(Yf, mask, beta, s2, t, gamma, Xcov, return_ind=True)
        return lse, beta, s2, gamma

    # 个体得分矩阵（数值差分）
    G = np.zeros((n, p))
    for j in range(p):
        h = 1e-5 * max(1.0, abs(theta[j]))
        tp, tm = theta.copy(), theta.copy()
        tp[j] += h
        tm[j] -= h
        lp, _, _, _ = ind_loglik(tp)
        lm, _, _, _ = ind_loglik(tm)
        G[:, j] = (lp - lm) / (2 * h)

    # Hessian(-LL)
    A = np.zeros((p, p))
    for i in range(p):
        hi = 1e-4 * max(1.0, abs(theta[i]))
        for j in range(i, p):
            hj = 1e-4 * max(1.0, abs(theta[j]))
            tpp, tpm, tmp, tmm = theta.copy(), theta.copy(), theta.copy(), theta.copy()
            tpp[i] += hi; tpp[j] += hj
            tpm[i] += hi; tpm[j] -= hj
            tmp[i] -= hi; tmp[j] += hj
            tmm[i] -= hi; tmm[j] -= hj
            fpp = -ind_loglik(tpp)[0].sum()
            fpm = -ind_loglik(tpm)[0].sum()
            fmp = -ind_loglik(tmp)[0].sum()
            fmm = -ind_loglik(tmm)[0].sum()
            A[i, j] = A[j, i] = (fpp - fpm - fmp + fmm) / (4 * hi * hj)

    # meat：按户求和
    df = pd.DataFrame(G)
    df["c"] = clu
    Gc = df.groupby("c").sum().to_numpy()
    meat = Gc.T @ Gc

    Ainv = np.linalg.pinv(A)
    V = Ainv @ meat @ Ainv
    return V, A, meat


# ----------------------------------------------------------------------
def main():
    d = pd.read_csv(DATA, encoding="utf-8-sig")
    d = d[d["cohort_main"] == 1].reset_index(drop=True)
    Y = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
    n = len(d)
    miss = np.isnan(Y)
    print("队列 n = %d" % n)
    print("各时点缺失：%s" % dict(zip(YEARS, miss.sum(0).tolist())))
    both = ((miss[:, 1]) & (miss[:, 2])).sum()
    print("仅基线一个时点：%d（%.1f%%）  三点齐备：%d（%.1f%%）"
          % (both, 100 * both / n, n - miss.any(1).sum(), 100 * (n - miss.any(1).sum()) / n))

    # ---------- 1..5 类 ----------
    print("\n[1] 拟合 K=1..5（无条件模型）")
    rows, fits = [], {}
    for K in range(1, 6):
        r = fit(Y, K, n_starts=40)
        fits[K] = r
        rows.append(metrics(r, n, K))
        print("   K=%d  LL=%.1f  最小组=%.1f%%" % (K, r["ll"], 100 * r["post"].mean(0).min()))
    cmp_df = pd.DataFrame(rows)
    cmp_df.to_csv(os.path.join(BASE, "traj_Kcompare.csv"), index=False, encoding="utf-8-sig")
    print(cmp_df.to_string(index=False))

    # ---------- 主模型 3 类 ----------
    r3 = fits[3]
    print("\n[2] 主模型（3 类，线性）轨迹参数")
    prof = []
    for g in range(3):
        b0, b1 = r3["beta"][g]
        prof.append(dict(类别=CLASS_LABEL[g + 1], 占比=float(r3["post"][:, g].mean()),
                         截距=float(b0), 斜率=float(b1),
                         y2011=float(b0), y2013=float(b0 + 2 * b1), y2015=float(b0 + 4 * b1),
                         残差方差=float(r3["s2"][g])))
    prof_df = pd.DataFrame(prof)
    print(prof_df.round(3).to_string(index=False))

    d["traj_class"] = r3["post"].argmax(1) + 1
    d["traj_prob"] = r3["post"].max(1)
    for g in range(3):
        d["traj_p%d" % (g + 1)] = r3["post"][:, g]

    print("\n[3] 三类人群特征")
    feat = []
    for g in [1, 2, 3]:
        s = d[d["traj_class"] == g]
        feat.append(dict(
            类别=CLASS_LABEL[g], n=len(s), 占比=len(s) / n,
            基线CESD=s["cesd11"].mean(),
            实测2013=s["cesd13"].mean(), 实测2015=s["cesd15"].mean(),
            新发抑郁2013=s["dep13"].mean(), 新发抑郁2015=s["dep15"].mean(),
            环境评分=s["env_score"].mean(),
            环境差=float((s["env_level"] == "差").mean()),
            环境中=float((s["env_level"] == "中").mean()),
            环境好=float((s["env_level"] == "好").mean()),
            平均后验概率=s["traj_prob"].mean()))
    feat_df = pd.DataFrame(feat)
    print(feat_df.round(3).to_string(index=False))

    # ---------- 3 类 + 环境三档（一步法） ----------
    print("\n[4] 3 类 + 环境三档（参照：环境差；聚类稳健 SE）")
    sub = d["env_level"].isin(["差", "中", "好"]).to_numpy()
    Yc = Y[sub]
    mid = (d.loc[sub, "env_level"] == "中").to_numpy(float)
    good = (d.loc[sub, "env_level"] == "好").to_numpy(float)
    cov = np.column_stack([mid, good])
    Xcov = np.column_stack([np.ones(sub.sum()), cov])
    rc = fit(Yc, 3, cov=cov, n_starts=12, seed=7, init=(r3["beta"], r3["s2"]))
    nc = int(sub.sum())
    print("   n = %d   LL = %.1f" % (nc, rc["ll"]))
    print("   gamma:\n%s" % np.round(rc["gamma"], 4))
    print("   带协变量模型的轨迹参数：\n%s" % np.round(rc["beta"], 3))

    theta = pack(rc["beta"], rc["s2"], rc["gamma"])
    clu = d.loc[sub, "householdID"].to_numpy()
    mask_c = ~np.isnan(Yc)
    V, A, meat = vcov_cluster(theta, np.where(mask_c, Yc, 0), mask_c, TIMES, 3, Xcov, clu)
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    K = 3
    se_g = se[3 * K:].reshape(K - 1, 3)

    or_rows = []
    for k in range(K - 1):
        for j, nm in [(1, "环境中 vs 差"), (2, "环境好 vs 差")]:
            b = rc["gamma"][k, j]
            s = se_g[k, j]
            or_rows.append(dict(
                对比="%s vs 差" % ("环境中" if j == 1 else "环境好"),
                结局="%s vs 类1" % CLASS_LABEL[k + 2],
                beta=b, SE=s, OR=np.exp(b),
                CI下限=np.exp(b - 1.96 * s), CI上限=np.exp(b + 1.96 * s),
                z=b / s if s > 0 else np.nan,
                p=2 * (1 - 0.5 * (1 + np.math.erf(abs(b / s) / np.sqrt(2)))) if s > 0 else np.nan))
    or_df = pd.DataFrame(or_rows)
    print(or_df.round(3).to_string(index=False))

    # 趋势检验：把三档当连续（0/1/2）
    trend = np.where(mid == 1, 1.0, np.where(good == 1, 2.0, 0.0))
    rt = fit(Yc, 3, cov=trend[:, None], n_starts=12, seed=9, init=(r3["beta"], r3["s2"]))
    Xt = np.column_stack([np.ones(nc), trend])
    Vt, _, _ = vcov_cluster(pack(rt["beta"], rt["s2"], rt["gamma"]),
                            np.where(mask_c, Yc, 0), mask_c, TIMES, 3, Xt, clu)
    se_t = np.sqrt(np.clip(np.diag(Vt), 0, None))[9:].reshape(2, 2)
    for k in range(2):
        b = rt["gamma"][k, 1]
        s = se_t[k, 1]
        or_rows.append(dict(对比="每升高一档（趋势）", 结局="%s vs 类1" % CLASS_LABEL[k + 2],
                            beta=b, SE=s, OR=np.exp(b),
                            CI下限=np.exp(b - 1.96 * s), CI上限=np.exp(b + 1.96 * s),
                            z=b / s,
                            p=2 * (1 - 0.5 * (1 + np.math.erf(abs(b / s) / np.sqrt(2))))))
    or_df = pd.DataFrame(or_rows)
    or_df.to_csv(os.path.join(BASE, "traj_or.csv"), index=False, encoding="utf-8-sig")

    prof_df.to_csv(os.path.join(BASE, "traj_class_profile.csv"), index=False, encoding="utf-8-sig")
    feat_df.to_csv(os.path.join(BASE, "traj_feat.csv"), index=False, encoding="utf-8-sig")
    d[["ID", "householdID", "cesd11", "cesd13", "cesd15", "env_level", "env_score",
       "traj_class", "traj_prob", "traj_p1", "traj_p2", "traj_p3"]].to_csv(
        os.path.join(BASE, "traj_posterior.csv"), index=False, encoding="utf-8-sig")

    # ---------- 图 ----------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
        plt.rcParams["axes.unicode_minus"] = False
        colors = ["#2E6E9E", "#8C8C8C", "#C0392B"]
        fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
        xs = TIMES
        for g in range(3):
            b0, b1 = r3["beta"][g]
            ax.plot(xs, [b0, b0 + 2 * b1, b0 + 4 * b1], "-o", color=colors[g], lw=2,
                    ms=5, label="%s（%.1f%%）" % (CLASS_LABEL[g + 1], 100 * r3["post"][:, g].mean()))
            sub_m = d[d["traj_class"] == g + 1]
            for yi, col in [(1, "cesd13"), (2, "cesd15")]:
                v = sub_m[col].mean()
                se_ = sub_m[col].std() / np.sqrt(sub_m[col].notna().sum())
                ax.errorbar(TIMES[yi], v, yerr=1.96 * se_, fmt="s", color=colors[g],
                            ms=3.5, alpha=.35, capsize=2)
        ax.set_xticks(TIMES)
        ax.set_xticklabels(YEARS)
        ax.set_xlabel("调查年份")
        ax.set_ylabel("CES-D 得分（0–30）")
        ax.set_title("图 2  基线短睡人群的抑郁症状转化轨迹（LCGA，3 类，线性）", fontsize=11)
        ax.axhline(10, ls="--", lw=1, color="#B03A2E", alpha=.7)
        ax.text(0.02, 10.4, "抑郁阈值 CES-D=10", fontsize=8, color="#B03A2E")
        ax.legend(frameon=False, fontsize=9, loc="upper left")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim(0, 18)
        fig.tight_layout()
        fig.savefig(os.path.join(BASE, "旧版_三类轨迹草图.png"))
        print("\n图已保存 旧版_三类轨迹草图.png")
    except Exception as e:
        print("绘图失败：", e)

    print("\n全部输出写入", BASE)


if __name__ == "__main__":
    main()
