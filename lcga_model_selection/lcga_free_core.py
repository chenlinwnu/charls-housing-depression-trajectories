# -*- coding: utf-8 -*-
"""LCGA core with FREE mixing proportions (corrected 2026-12-26).

Model (3 waves, linear growth, t = 0, 2, 4 years):
    y_it | c_i = k  ~ N(b0_k + b1_k * t, s2_k),  independent across t given k
    P(c_i = k) = pi_k,  sum_k pi_k = 1 (free)
    within-class growth-factor variances fixed to 0 (LCGA), residual variances
    constant across t within a class but allowed to differ across classes,
    FIML for missing waves (observed-data likelihood).

The previous implementation (lcga_core.py, kept for the record) fixed pi_k = 1/K
but counted K-1 free proportion parameters in the parameter count.  This module
estimates pi_k in the M step (pi_k = mean_i posterior_ik).

Parameterisation: theta = [beta (K*2), log s2 (K), logits of pi (K-1, reference = class 1)].
"""
import numpy as np

TIMES = np.array([0.0, 2.0, 4.0])


def class_loglik(Yf, mask, beta, s2, t):
    """n x K matrix of class-specific log likelihoods (sum over observed waves)."""
    mu = beta[:, 0:1] + beta[:, 1:2] * t[None, :]              # K x T
    resid = Yf[None, :, :] - mu[:, None, :]
    ll = -0.5 * (np.log(2 * np.pi * s2)[:, None, None] + resid ** 2 / s2[:, None, None])
    ll = np.where(mask[None, :, :], ll, 0.0)
    return ll.sum(2).T


def logsumexp_rows(a):
    mx = a.max(1, keepdims=True)
    return (mx[:, 0] + np.log(np.exp(a - mx).sum(1)))


def e_step(ll, pi):
    joint = ll + np.log(pi)[None, :]
    lse = logsumexp_rows(joint)
    post = np.exp(joint - lse[:, None])
    return post, float(lse.sum())


def m_step(Yf, mask, post, t, min_s2=0.5):
    K = post.shape[1]
    pi = post.mean(0)
    pi = np.clip(pi, 1e-10, None)
    pi = pi / pi.sum()
    beta = np.zeros((K, 2))
    s2 = np.zeros(K)
    X = np.column_stack([np.ones(Yf.shape[1]), t])
    for g in range(K):
        w = post[:, [g]] * mask
        sw = w.sum(0)
        A = X.T @ (X * sw[:, None])
        b = X.T @ (w * Yf).sum(0)
        beta[g] = np.linalg.solve(A, b)
        mu = beta[g, 0] + beta[g, 1] * t
        s2[g] = max((w * (Yf - mu) ** 2).sum() / w.sum(), min_s2)
    return beta, s2, pi


def em_one(Yf, mask, t, beta0, s20, pi0, max_iter=2000, tol=1e-10, min_s2=0.5):
    beta, s2, pi = beta0.copy(), s20.copy(), pi0.copy()
    prev = -np.inf
    ll = -np.inf
    it = 0
    for it in range(max_iter):
        llk = class_loglik(Yf, mask, beta, s2, t)
        post, ll = e_step(llk, pi)
        if ll - prev < tol and it > 5:
            break
        prev = ll
        beta, s2, pi = m_step(Yf, mask, post, t, min_s2=min_s2)
    llk = class_loglik(Yf, mask, beta, s2, t)
    post, ll = e_step(llk, pi)
    return dict(ll=ll, beta=beta, s2=s2, pi=pi, post=post, n_iter=it + 1)


def fit(Y, K, n_starts=200, seed=1, max_iter=2000, tol=1e-10, min_s2=0.5):
    """Multi-start EM with free mixing proportions.  Returns (best, all_ll, n_conv_best)."""
    n, Tn = Y.shape
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    t = TIMES[:Tn]
    rng = np.random.default_rng(seed)
    sols = []
    for _ in range(n_starts if K > 1 else 1):
        b0 = np.column_stack([rng.uniform(2.0, 9.0, K), rng.uniform(-1.5, 2.5, K)])
        s0 = np.full(K, 9.0)
        p0 = rng.dirichlet(np.ones(K)) if K > 1 else np.ones(1)
        r = em_one(Yf, mask, t, b0, s0, p0, max_iter=max_iter, tol=tol, min_s2=min_s2)
        # canonical label order: increasing slope
        order = np.argsort(r["beta"][:, 1])
        r["beta"], r["s2"], r["pi"], r["post"] = (r["beta"][order], r["s2"][order],
                                                  r["pi"][order], r["post"][:, order])
        sols.append(r)
    sols.sort(key=lambda r: -r["ll"])
    return sols[0], np.array([r["ll"] for r in sols]), sols


def metrics(ll, post, K, n=None):
    n = len(post) if n is None else n
    npar = 3 * K + (K - 1)
    p = np.clip(post, 1e-12, 1.0)
    ent = 1 - (-(p * np.log(p)).sum(1)).sum() / (n * np.log(K)) if K > 1 else 1.0
    return dict(npar=int(npar), AIC=float(-2 * ll + 2 * npar),
                BIC=float(-2 * ll + npar * np.log(n)),
                aBIC=float(-2 * ll + npar * np.log((n + 2) / 24.0)),
                entropy=float(ent), avepp=float(post.max(1).mean()),
                min_share=float(post.mean(0).min()))


def theta_of(beta, s2, pi):
    K = len(s2)
    logits = np.log(pi[1:] / pi[0]) if K > 1 else np.zeros(0)
    return np.concatenate([beta.ravel(), np.log(s2), logits])


def neg_loglik(theta, Yf, mask, t, K):
    beta = theta[:2 * K].reshape(K, 2)
    s2 = np.exp(theta[2 * K:3 * K])
    logits = np.concatenate([[0.0], theta[3 * K:]])
    logits = logits - logits.max()
    pi = np.exp(logits); pi /= pi.sum()
    llk = class_loglik(Yf, mask, beta, s2, t)
    joint = llk + np.log(pi)[None, :]
    mx = joint.max(1)
    per = mx + np.log(np.exp(joint - mx[:, None]).sum(1))
    return -float(per.sum()), per


def obs_ll_and_scores(beta, s2, pi, Y, mask, t, eps=1e-5):
    """Per-observation log likelihood and numerical score matrix (n x p) for the free-pi model."""
    Yf = np.where(mask, Y, 0.0)
    K = len(s2)
    th = theta_of(beta, s2, pi)
    p = len(th)
    f0, per = neg_loglik(th, Yf, mask, t, K)
    G = np.zeros((len(Y), p))
    for j in range(p):
        h = eps * max(1.0, abs(th[j]))
        tp, tm = th.copy(), th.copy(); tp[j] += h; tm[j] -= h
        _, lp = neg_loglik(tp, Yf, mask, t, K)
        _, lm = neg_loglik(tm, Yf, mask, t, K)
        G[:, j] = (-lp + lm) / (2 * h)
    return per, G


# ---------------------------------------------------------------------------
# Fast EM using per-individual sufficient statistics (same model, same likelihood)
# ---------------------------------------------------------------------------
def suff_stats(Y, mask, t):
    m = mask.astype(float)
    n_i = m.sum(1)
    T2 = t[None, :] ** 2
    Sy = (m * Y).sum(1)
    Sty = (m * Y * t[None, :]).sum(1)
    St = (m * t[None, :]).sum(1)
    Stt = (m * T2).sum(1)
    Syy = (m * Y ** 2).sum(1)
    return n_i, Sy, Sty, St, Stt, Syy


def class_loglik_fast(S, beta, s2):
    n_i, Sy, Sty, St, Stt, Syy = S
    b0 = beta[:, 0][None, :]
    b1 = beta[:, 1][None, :]
    SSE = (Syy[:, None] - 2 * b0 * Sy[:, None] - 2 * b1 * Sty[:, None]
           + (b0 ** 2) * n_i[:, None] + 2 * b0 * b1 * St[:, None] + (b1 ** 2) * Stt[:, None])
    ll = -0.5 * (n_i[:, None] * np.log(2 * np.pi * s2)[None, :] + SSE / s2[None, :])
    return ll, SSE


def em_one_fast(S, beta0, s20, pi0, max_iter=2000, tol=1e-10, min_s2=0.5):
    beta, s2, pi = beta0.copy(), s20.copy(), pi0.copy()
    K = len(s2)
    n_i, Sy, Sty, St, Stt, Syy = S
    prev, ll = -np.inf, -np.inf
    it = 0
    for it in range(max_iter):
        llk, SSE = class_loglik_fast(S, beta, s2)
        joint = llk + np.log(pi)[None, :]
        mx = joint.max(1)
        e = np.exp(joint - mx[:, None])
        ssum = e.sum(1)
        ll = float((mx + np.log(ssum)).sum())
        post = e / ssum[:, None]
        if ll - prev < tol and it > 5:
            break
        prev = ll
        # M step
        pi = post.mean(0); pi = np.clip(pi, 1e-10, None); pi = pi / pi.sum()
        for g in range(K):
            w = post[:, g]
            wn = (w * n_i).sum()
            A00 = wn
            A01 = (w * St).sum()
            A11 = (w * Stt).sum()
            b0v = (w * Sy).sum()
            b1v = (w * Sty).sum()
            det = A00 * A11 - A01 * A01
            beta[g, 0] = (A11 * b0v - A01 * b1v) / det
            beta[g, 1] = (A00 * b1v - A01 * b0v) / det
            sse = (w * SSE[:, g]).sum()  # SSE from params at start of iteration
            # recompute SSE with updated beta for this class
            bb0, bb1 = beta[g]
            sse = (w * (Syy - 2 * bb0 * Sy - 2 * bb1 * Sty + bb0 ** 2 * n_i
                        + 2 * bb0 * bb1 * St + bb1 ** 2 * Stt)).sum()
            s2[g] = max(sse / wn, min_s2)
    # final E step at returned parameters
    llk, _ = class_loglik_fast(S, beta, s2)
    joint = llk + np.log(pi)[None, :]
    mx = joint.max(1)
    e = np.exp(joint - mx[:, None]); ssum = e.sum(1)
    ll = float((mx + np.log(ssum)).sum())
    post = e / ssum[:, None]
    return dict(ll=ll, beta=beta, s2=s2, pi=pi, post=post, n_iter=it + 1)
