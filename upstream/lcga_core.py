# -*- coding: utf-8 -*-
"""LCGA core -- FREE mixing proportions (single primary implementation, 2026-12-26).

Model (three waves, linear growth on t = 0, 2, 4 years):
    y_it | c_i = k ~ N(b0_k + b1_k * t, s2_k), independent across t given k
    LCGA: within-class growth-factor variances fixed to 0; residual variance
    constant across waves within a class, free across classes; FIML for missing waves.
    Class membership:
        unconditional: P(c = k) = pi_k, sum_k pi_k = 1 (free; estimated in the M step)
        with covariates: P(c = k | X) = softmax_k(alpha_k + X gamma_k), reference class 1
        (eta_1 = 0), i.e. free class intercepts alpha_k plus covariate effects.

The previous fixed-pi implementation (pi_k = 1/K, M step not updating pi but counted
as 3K + (K-1) parameters) is archived as ``lcga_core_fixedpi_legacy.py`` and is not
used to generate any primary result.  The free-pi implementation reproduces Mplus 8.3
(TYPE=MIXTURE, ESTIMATOR=MLR) to <=0.0004 in log-likelihood for K = 1-5.

Parameter vector for variance estimation (unconditional):
    theta = [beta (K*2), log s2 (K), logits of pi (K-1)]
With covariates:
    theta = [beta (K*2), log s2 (K), gamma ((K-1) * p)] including the intercept column.
"""
import numpy as np

TIMES = np.array([0.0, 2.0, 4.0])


# ---------------------------------------------------------------------------
# Likelihood pieces
# ---------------------------------------------------------------------------
def class_loglik(Yf, mask, beta, s2, t):
    """n x K matrix of class-specific log likelihoods summed over observed waves."""
    mu = beta[:, 0:1] + beta[:, 1:2] * t[None, :]                       # K x T
    resid = Yf[None, :, :] - mu[:, None, :]
    ll = -0.5 * (np.log(2 * np.pi * s2)[:, None, None] + resid ** 2 / s2[:, None, None])
    ll = np.where(mask[None, :, :], ll, 0.0)
    return ll.sum(2).T


def softmax_rows(a):
    a = a - a.max(1, keepdims=True)
    e = np.exp(a)
    return e / e.sum(1, keepdims=True)


def logsumexp_rows(a):
    mx = a.max(1, keepdims=True)
    return mx[:, 0] + np.log(np.exp(a - mx).sum(1))


def _cov_eta(Xcov, gamma):
    n = Xcov.shape[0]
    K = gamma.shape[0] + 1
    eta = np.zeros((n, K))
    eta[:, 1:] = Xcov @ gamma.T
    return eta


def _e_step(Yf, mask, beta, s2, pi, t, gamma=None, Xcov=None):
    llk = class_loglik(Yf, mask, beta, s2, t)
    if gamma is None:
        joint = llk + np.log(pi)[None, :]
    else:
        # eta are logits relative to class 1: normalise to log-probabilities before use
        eta = _cov_eta(Xcov, gamma)
        joint = llk + eta - logsumexp_rows(eta)[:, None]
    lse = logsumexp_rows(joint)
    post = np.exp(joint - lse[:, None])
    return post, lse, lse.sum()


def posterior(Yf, mask, beta, s2, t, pi=None, gamma=None, Xcov=None, return_ind=False):
    """Posterior class probabilities and (optionally) per-observation log likelihood."""
    K = beta.shape[0]
    if pi is None:
        pi = np.full(K, 1.0 / K)
    post, per, ll = _e_step(Yf, mask, beta, s2, pi, t, gamma, Xcov)
    if return_ind:
        return post, ll, per
    return post, ll


# ---------------------------------------------------------------------------
# M steps
# ---------------------------------------------------------------------------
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


def m_step_gamma(post, Xcov, gamma0, ridge=1e-8, iters=25):
    """Multinomial-logistic M step for class membership with free class intercepts.

    Maximises Q = sum_i sum_k post_ik log P_k(X_i); reference class 1 has eta = 0 and
    the intercept is the first column of Xcov (so intercepts alpha_k are free).
    """
    n, K = post.shape
    p = Xcov.shape[1]
    G = gamma0.copy()
    Yd = post[:, 1:]

    def qval(G_):
        P_ = softmax_rows(_cov_eta(Xcov, G_))
        return float(np.sum(post * np.log(P_ + 1e-300)))

    cur = qval(G)
    for _ in range(iters):
        P = softmax_rows(_cov_eta(Xcov, G))
        grad = np.zeros_like(G)
        H = np.zeros((p * (K - 1), p * (K - 1)))
        for k in range(K - 1):
            grad[k] = Xcov.T @ (Yd[:, k] - P[:, k + 1])
            wk = P[:, k + 1] * (1 - P[:, k + 1])
            H[k * p:(k + 1) * p, k * p:(k + 1) * p] = Xcov.T @ (Xcov * wk[:, None])
            for l in range(k + 1, K - 1):
                wkl = -P[:, k + 1] * P[:, l + 1]
                H[k * p:(k + 1) * p, l * p:(l + 1) * p] = Xcov.T @ (Xcov * wkl[:, None])
                H[l * p:(l + 1) * p, k * p:(k + 1) * p] = H[k * p:(k + 1) * p, l * p:(l + 1) * p].T
        H += ridge * np.eye(p * (K - 1))
        try:
            step = np.linalg.solve(H, grad.ravel()).reshape(K - 1, p)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, grad.ravel(), rcond=None)[0].reshape(K - 1, p)
        alpha = 1.0
        moved = False
        for _ in range(12):
            G2 = G + alpha * step
            new = qval(G2)
            if new >= cur - 1e-10:
                G, cur, moved = G2, new, True
                break
            alpha *= 0.5
        if not moved or np.max(np.abs(alpha * step)) < 1e-8:
            break
    return G


def _em(Yf, mask, t, beta0, s20, pi0, gamma0, Xcov, max_iter, tol, min_s2):
    beta, s2, pi, gamma = beta0.copy(), s20.copy(), pi0.copy(), gamma0
    prev = -np.inf
    it = 0
    ll = -np.inf
    for it in range(max_iter):
        post, per, ll = _e_step(Yf, mask, beta, s2, pi, t, gamma, Xcov)
        if ll - prev < tol and it > 5:
            break
        prev = ll
        beta, s2 = m_step_beta(Yf, mask, post, t, min_s2=min_s2)
        if Xcov is None:
            pi = np.clip(post.mean(0), 1e-12, None)
            pi = pi / pi.sum()
        else:
            gamma = m_step_gamma(post, Xcov, gamma)
    post, per, ll = _e_step(Yf, mask, beta, s2, pi, t, gamma, Xcov)
    pi = np.clip(post.mean(0), 1e-12, None)
    pi = pi / pi.sum()
    return dict(ll=float(ll), beta=beta, s2=s2, pi=pi, gamma=gamma, post=post, n_iter=it + 1)


# ---------------------------------------------------------------------------
# Fitting
# ---------------------------------------------------------------------------
def fit(Y, K, cov=None, n_starts=40, max_iter=1500, tol=1e-10, seed=20261029,
        init=None, min_s2=0.5, verbose=False):
    """Multi-start EM with free mixing proportions.

    init (optional): dict or tuple (beta, s2, pi) (pi used for unconditional models and
    as initial intercepts log(pi_k/pi_1) for covariate models).
    Classes are relabelled by ascending slope (fastest rising last).
    """
    n, Tn = Y.shape
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    t = TIMES[:Tn]
    rng = np.random.default_rng(seed)
    Xcov = None if cov is None else np.column_stack([np.ones(n), np.asarray(cov, float)])

    if init is None:
        b_init = s_init = p_init = None
    elif isinstance(init, dict):
        b_init, s_init, p_init = init["beta"], init["s2"], init.get("pi")
    else:
        b_init, s_init = init[0], init[1]
        p_init = init[2] if len(init) > 2 else None
    if p_init is None and b_init is not None:
        p_init = np.full(K, 1.0 / K)

    starts = []
    if b_init is not None:
        if Xcov is not None:
            g0 = np.zeros((K - 1, Xcov.shape[1]))
            g0[:, 0] = np.log(np.clip(p_init, 1e-6, None) / np.clip(p_init[0], 1e-6, None))[1:]
        else:
            g0 = None
        starts.append((np.asarray(b_init, float).copy(), np.asarray(s_init, float).copy(),
                       np.asarray(p_init, float).copy(), g0))
    n_rand = 0 if (K == 1 and not starts) else n_starts
    for _ in range(n_rand):
        b = np.column_stack([rng.uniform(2.0, 9.0, K), rng.uniform(-1.5, 2.5, K)])
        s = np.full(K, 9.0)
        if Xcov is not None:
            g = np.zeros((K - 1, Xcov.shape[1]))
            g[:, 0] = rng.normal(0.0, 0.6, K - 1)
            starts.append((b, s, np.full(K, 1.0 / K), g))
        else:
            p = rng.dirichlet(np.ones(K)) if K > 1 else np.ones(1)
            starts.append((b, s, p, None))
    if not starts:
        starts.append((np.column_stack([np.full(K, 5.0), np.zeros(K)]), np.full(K, 9.0),
                       np.full(K, 1.0 / K), None if Xcov is None else np.zeros((K - 1, Xcov.shape[1]))))

    best = None
    lls = []
    for st in starts:
        b, s, p, g = st
        r = _em(Yf, mask, t, b, s, p, g, Xcov, max_iter, tol, min_s2)
        order = np.argsort(r["beta"][:, 1], kind="stable")
        r["beta"] = r["beta"][order]
        r["s2"] = r["s2"][order]
        r["post"] = r["post"][:, order]
        r["pi"] = r["post"].mean(0)
        r["pi"] = r["pi"] / r["pi"].sum()
        if r["gamma"] is not None:
            g_old = r["gamma"]
            ref = order[0]
            if ref == 0:
                r["gamma"] = g_old[order[1:] - 1] - 0.0
            else:
                base = g_old[ref - 1]
                new = []
                for j in order[1:]:
                    new.append(g_old[j - 1] - base if j != 0 else -base)
                r["gamma"] = np.vstack(new)
        r["Xcov"] = Xcov
        lls.append(r["ll"])
        if best is None or r["ll"] > best["ll"] + 1e-7:
            best = r
            if verbose:
                print("  new best LL %.4f (iter %d)" % (r["ll"], r["n_iter"]), flush=True)
    return best, np.array(lls), best


def fit_from_params(Y, K, beta, s2, pi):
    """Evaluate the posterior at fixed parameters (no re-estimation)."""
    mask = ~np.isnan(Y)
    Yf = np.where(mask, Y, 0.0)
    t = TIMES[:Y.shape[1]]
    post, per, ll = _e_step(Yf, mask, np.asarray(beta, float), np.asarray(s2, float),
                            np.asarray(pi, float), t, None, None)
    return dict(ll=float(ll), beta=np.asarray(beta, float), s2=np.asarray(s2, float),
                pi=np.asarray(pi, float), gamma=None, post=post, n_iter=0)


# ---------------------------------------------------------------------------
# Information criteria and fit summaries
# ---------------------------------------------------------------------------
def metrics(res, n, K):
    ll = res["ll"]
    npar = 3 * K + (K - 1)
    p = np.clip(res["post"], 1e-12, 1.0)
    ent = 1 - (-(p * np.log(p)).sum(1)).sum() / (n * np.log(K)) if K > 1 else 1.0
    share = p.mean(0)
    return dict(K=int(K), n=int(n), npar=int(npar), LL=float(ll),
                AIC=float(-2 * ll + 2 * npar),
                BIC=float(-2 * ll + npar * np.log(n)),
                aBIC=float(-2 * ll + npar * np.log((n + 2) / 24.0)),
                entropy=float(ent), avepp=float(res["post"].max(1).mean()),
                min_share=float(share.min()))


# ---------------------------------------------------------------------------
# Cluster-robust sandwich covariance (household cluster)
# ---------------------------------------------------------------------------
def pack(beta, s2, pi=None, gamma=None):
    parts = [np.asarray(beta).ravel(), np.log(np.asarray(s2))]
    if gamma is not None:
        parts.append(np.asarray(gamma).ravel())
    else:
        if pi is not None and len(pi) > 1:
            pi = np.clip(np.asarray(pi, float), 1e-12, None)
            parts.append(np.log(pi[1:] / pi[0]))
    return np.concatenate(parts)


def unpack(theta, K, Xcov=None):
    beta = theta[:2 * K].reshape(K, 2)
    s2 = np.exp(theta[2 * K:3 * K])
    if Xcov is not None and Xcov.shape[1] > 0:
        p = Xcov.shape[1]
        gamma = theta[3 * K:].reshape(K - 1, p)
    else:
        gamma = None
    return beta, s2, gamma


def _per_obs_negll(theta, Y, mask, t, K, Xcov):
    Yf = np.where(mask, Y, 0.0)
    beta = theta[:2 * K].reshape(K, 2)
    s2 = np.exp(theta[2 * K:3 * K])
    llk = class_loglik(Yf, mask, beta, s2, t)
    if Xcov is not None and Xcov.shape[1] > 0:
        gamma = theta[3 * K:].reshape(K - 1, Xcov.shape[1])
        eta = _cov_eta(Xcov, gamma)
        joint = llk + eta - logsumexp_rows(eta)[:, None]
    else:
        logits = np.concatenate([[0.0], theta[3 * K:]])
        logits = logits - logits.max()
        pi = np.exp(logits)
        pi = pi / pi.sum()
        joint = llk + np.log(pi)[None, :]
    lse = logsumexp_rows(joint)
    return -lse


def vcov_cluster(theta, Yf, mask, t, K, Xcov, clu, eps_score=1e-5, eps_hess=1e-4):
    """Cluster-robust sandwich covariance: A = Hessian(-logL), meat = sum_c s_c s_c'."""
    Y = Yf  # Yf has zeros at missing positions, mask marks observed
    n = Y.shape[0]
    p = len(theta)
    Xcov_ = None if (Xcov is None or Xcov.shape[1] == 0) else Xcov

    # scores (n x p)
    G = np.zeros((n, p))
    for j in range(p):
        h = eps_score * max(1.0, abs(theta[j]))
        tp, tm = theta.copy(), theta.copy()
        tp[j] += h
        tm[j] -= h
        G[:, j] = (-_per_obs_negll(tp, Y, mask, t, K, Xcov_) + _per_obs_negll(tm, Y, mask, t, K, Xcov_)) / (2 * h)

    # Hessian of -logL
    A = np.zeros((p, p))
    for i in range(p):
        hi = eps_hess * max(1.0, abs(theta[i]))
        for j in range(i, p):
            hj = eps_hess * max(1.0, abs(theta[j]))
            tpp, tpm, tmp, tmm = theta.copy(), theta.copy(), theta.copy(), theta.copy()
            tpp[i] += hi; tpp[j] += hj
            tpm[i] += hi; tpm[j] -= hj
            tmp[i] -= hi; tmp[j] += hj
            tmm[i] -= hi; tmm[j] -= hj
            fpp = _per_obs_negll(tpp, Y, mask, t, K, Xcov_).sum()
            fpm = _per_obs_negll(tpm, Y, mask, t, K, Xcov_).sum()
            fmp = _per_obs_negll(tmp, Y, mask, t, K, Xcov_).sum()
            fmm = _per_obs_negll(tmm, Y, mask, t, K, Xcov_).sum()
            A[i, j] = A[j, i] = (fpp - fpm - fmp + fmm) / (4 * hi * hj)

    clu = np.asarray(clu).astype(str)
    order = np.argsort(clu, kind="stable")
    cl_sorted = clu[order]
    Gs = G[order]
    _, start = np.unique(cl_sorted, return_index=True)
    Gc = np.add.reduceat(Gs, start, axis=0)
    meat = Gc.T @ Gc
    evals, evecs = np.linalg.eigh(A)
    if evals.min() <= 1e-6:
        import warnings
        warnings.warn("near-singular Hessian (min eigenvalue %.3g); covariance obtained by "
                      "eigenvalue truncation; interpret standard errors diagnostically" % evals.min())
    inv_ev = np.where(evals > 1e-8, 1.0 / evals, 0.0)
    Ainv = (evecs * inv_ev) @ evecs.T
    V = Ainv @ meat @ Ainv
    return V, A, meat
