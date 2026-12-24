# -*- coding: utf-8 -*-
"""Weighted multinomial logistic regression (3 classes) with cluster-robust sandwich SE.

statsmodels' MNLogit ignores fit(freq_weights=...) in 0.14.1, so weighted fits (IPW,
BCH-style posterior weights) need an explicit implementation.
"""
import numpy as np
from scipy.optimize import minimize
from scipy import stats


def _probs(theta, X, J):
    p = X.shape[1]
    B = theta.reshape(J - 1, p)
    eta = X @ B.T
    eta = np.column_stack([np.zeros(len(X)), eta])
    m = eta.max(axis=1, keepdims=True)
    e = np.exp(eta - m)
    s = e.sum(axis=1, keepdims=True)
    return e / s


def fit(y, X, w=None, cluster=None, maxiter=2000):
    y = np.asarray(y).astype(int)
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    J = int(np.max(y)) + 1
    if w is None:
        w = np.ones(n)
    w = np.asarray(w, dtype=float)

    def nll(theta):
        P = _probs(theta, X, J)
        yl = np.log(np.clip(P[np.arange(n), y], 1e-300, None))
        return -float(np.sum(w * yl))

    def grad(theta):
        P = _probs(theta, X, J)
        g = np.zeros((J - 1, p))
        for j in range(1, J):
            g[j - 1] = X.T @ (w * (P[:, j] - (y == j).astype(float)))
        return g.ravel()

    theta0 = np.zeros((J - 1) * p)
    res = minimize(nll, theta0, jac=grad, method="BFGS",
                   options=dict(maxiter=maxiter, gtol=1e-7))
    th = res.x

    # numerical Hessian of the analytic gradient
    k = len(th)
    H = np.zeros((k, k))
    h = 1e-5
    for i in range(k):
        d = np.zeros(k)
        d[i] = h
        H[:, i] = (grad(th + d) - grad(th - d)) / (2 * h)
    H = (H + H.T) / 2.0
    Hinv = np.linalg.pinv(H)

    P = _probs(th, X, J)
    S = np.zeros((n, k))
    for j in range(1, J):
        S[:, (j - 1) * p:j * p] = (w * (P[:, j] - (y == j).astype(float)))[:, None] * X
    if cluster is None:
        groups = np.arange(n)
    else:
        _, groups = np.unique(np.asarray(cluster), return_inverse=True)
    G = np.zeros((groups.max() + 1, k))
    np.add.at(G, groups, S)
    meat = G.T @ G
    V = Hinv @ meat @ Hinv

    B = th.reshape(J - 1, p)
    se = np.sqrt(np.clip(np.diag(V), 0, None)).reshape(J - 1, p)
    z = B / se
    pv = 2 * (1 - stats.norm.cdf(np.abs(z)))
    return dict(params=B, se=se, z=z, p=pv, ll=res.fun, n=n, converged=bool(res.success),
                V=V, Xcols=X.shape[1])
