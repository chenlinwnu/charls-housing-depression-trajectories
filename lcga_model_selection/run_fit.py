# -*- coding: utf-8 -*-
"""LCGA model selection, corrected free-mixing-proportion implementation.

Run:  python run_fit.py
Writes into this folder:
  input_y1910.csv          analysis input (ID + 3 waves), n=1,910
  fit_summary.csv          K=1..5 fit indices, class proportions, convergence diagnostics
  fit_params.json          best parameters per K, top-20 log-likelihoods per K, gradient checks
  posterior_k3.csv         individual posterior probabilities and modal class for K=3
  run_log.txt              human-readable log
  run_manifest.json        input SHA-256, settings, date, software versions, output SHA-256
"""
import os, sys, json, time, hashlib, platform
from multiprocessing import Pool
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lcga_free_core as F

DATA = os.path.join(ANALYSIS, "upstream", "cohort_with_env.csv")
OUT = HERE

_d = pd.read_csv(DATA, encoding="utf-8-sig")
_d = _d[_d["cohort_main"] == 1].reset_index(drop=True)
Y = _d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
MASK = ~np.isnan(Y)
ID = _d["ID"].astype(str).to_numpy()
N = len(Y)

# settings (fixed a priori; recorded in manifest)
STARTS = {1: 1, 2: 400, 3: 800, 4: 800, 5: 2400}
REPL_STARTS = {1: 1, 2: 200, 3: 400, 4: 400, 5: 800}
SEED = {1: 20261226, 2: 20261227, 3: 20261228, 4: 20261229, 5: 20261230}
REPL_SEED = {1: 20261326, 2: 20261327, 3: 20261328, 4: 20261329, 5: 20261330}
MAX_ITER = 2000
TOL = 1e-10
MIN_S2 = 0.5
NWORK = min(8, os.cpu_count() or 1)

log_lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log_lines.append(s)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _worker(args):
    K, seed, nstarts = args
    rng = np.random.default_rng(seed)
    sols = []
    for _ in range(nstarts):
        b0 = np.column_stack([rng.uniform(2.0, 9.0, K), rng.uniform(-1.5, 2.5, K)])
        s0 = np.full(K, 9.0)
        p0 = rng.dirichlet(np.ones(K)) if K > 1 else np.ones(1)
        r = F.em_one(np.where(MASK, Y, 0.0), MASK, F.TIMES, b0, s0, p0, max_iter=MAX_ITER, tol=TOL, min_s2=MIN_S2)
        order = np.argsort(r["beta"][:, 1])
        sols.append(dict(ll=float(r["ll"]), beta=r["beta"][order].tolist(), s2=r["s2"][order].tolist(),
                         pi=r["pi"][order].tolist(), n_iter=int(r["n_iter"])))
    return sols


def fit_parallel(K, total_starts, base_seed):
    if K == 1 or total_starts <= 1:
        best, lls, _ = F.fit(Y, K, n_starts=1, seed=base_seed)
        best = dict(best)
        return best, np.array([best["ll"]])
    nw = min(NWORK, max(1, total_starts // 25))
    per = total_starts // nw
    tasks = [(K, base_seed * 100 + w, per) for w in range(nw)]
    with Pool(nw) as pool:
        chunks = pool.map(_worker, tasks)
    sols = [s for ch in chunks for s in ch]
    sols.sort(key=lambda s: -s["ll"])
    best = dict(sols[0])
    beta = np.array(best["beta"]); s2 = np.array(best["s2"]); pi = np.array(best["pi"])
    llk = F.class_loglik(np.where(MASK, Y, 0.0), MASK, beta, s2, F.TIMES)
    post, _ = F.e_step(llk, pi)
    best["post"] = post
    return best, np.array([s["ll"] for s in sols])


def hessian_check(beta, s2, pi):
    Yf = np.where(MASK, Y, 0.0)
    K = len(s2)
    th = F.theta_of(beta, s2, pi)
    p = len(th)
    H = np.zeros((p, p))
    eps = 1e-4
    for i in range(p):
        for j in range(i, p):
            hi = eps * max(1.0, abs(th[i])); hj = eps * max(1.0, abs(th[j]))
            tpp = th.copy(); tpp[i] += hi; tpp[j] += hj
            tpm = th.copy(); tpm[i] += hi; tpm[j] -= hj
            tmp = th.copy(); tmp[i] -= hi; tmp[j] += hj
            tmm = th.copy(); tmm[i] -= hi; tmm[j] -= hj
            H[i, j] = H[j, i] = (F.neg_loglik(tpp, Yf, MASK, F.TIMES, K)[0]
                                 - F.neg_loglik(tpm, Yf, MASK, F.TIMES, K)[0]
                                 - F.neg_loglik(tmp, Yf, MASK, F.TIMES, K)[0]
                                 + F.neg_loglik(tmm, Yf, MASK, F.TIMES, K)[0]) / (4 * hi * hj)
    ev = np.linalg.eigvalsh(H)
    return float(ev.min()), float(ev.max()), int((ev > 0).sum()), p


def grad_at(beta, s2, pi):
    Yf = np.where(MASK, Y, 0.0)
    K = len(s2)
    th = F.theta_of(beta, s2, pi)
    g = np.zeros(len(th))
    for j in range(len(th)):
        h = 1e-5 * max(1.0, abs(th[j]))
        tp = th.copy(); tm = th.copy(); tp[j] += h; tm[j] -= h
        g[j] = (F.neg_loglik(tp, Yf, MASK, F.TIMES, K)[0]
                - F.neg_loglik(tm, Yf, MASK, F.TIMES, K)[0]) / (2 * h)
    return float(np.abs(g).max())


def modes_of(lls, tol=0.1):
    """Distinct log-likelihood modes among multi-start solutions."""
    s = np.sort(lls)[::-1]
    modes = []
    for x in s:
        if not modes or abs(x - modes[-1][0]) > tol:
            modes.append([float(x), 0])
        modes[-1][1] += 1
    return modes


def main():
    t_start = time.time()
    miss = np.isnan(Y)
    pat = {}
    for row in miss:
        key = "".join("1" if x else "0" for x in row)
        pat[key] = pat.get(key, 0) + 1

    inp = _d[["ID", "cesd11", "cesd13", "cesd15"]].copy()
    inp_path = os.path.join(OUT, "input_y1910.csv")
    inp.to_csv(inp_path, index=False, encoding="utf-8-sig")

    log("== INPUT ==")
    log("source file:", DATA)
    log("source SHA-256:", sha256(DATA))
    log("input file:", inp_path, "SHA-256:", sha256(inp_path))
    log("n =", N)
    log("observed per wave (2011/2013/2015):", (~miss).sum(0).tolist())
    log("missing pattern frequencies (1=missing, order 2011/2013/2015):", dict(sorted(pat.items())))
    log("value range: min %.2f max %.2f; 2011 mean %.2f; 2013 mean %.2f; 2015 mean %.2f" % (
        np.nanmin(Y), np.nanmax(Y), np.nanmean(Y[:, 0]), np.nanmean(Y[:, 1]), np.nanmean(Y[:, 2])))
    log("software: python %s numpy %s pandas %s; %d workers; Mplus not available" % (
        platform.python_version(), np.__version__, pd.__version__, NWORK))
    log("settings: starts=%s repl_starts=%s seed=%s repl_seed=%s max_iter=%d tol=%g min_s2=%.1f" % (
        STARTS, REPL_STARTS, SEED, REPL_SEED, MAX_ITER, TOL, MIN_S2))

    rows, params = [], {}
    best_post = None
    for K in range(1, 6):
        t0 = time.time()
        best, lls = fit_parallel(K, STARTS[K], SEED[K])
        best_r, lls_r = fit_parallel(K, REPL_STARTS[K], REPL_SEED[K])
        ll = best["ll"]
        post = best["post"]
        met = F.metrics(ll, post, K)
        beta, s2, pi = np.array(best["beta"]), np.array(best["s2"]), np.array(best["pi"])
        assigned = post.argmax(1)
        n_ass = np.bincount(assigned, minlength=K)
        per_avepp = [float(post[assigned == g, g].mean()) for g in range(K)]
        occ08 = [float((post[assigned == g, g] >= 0.8).mean()) for g in range(K)]
        gmax = grad_at(beta, s2, pi)
        if K > 1:
            hmin, hmax, npos, p = hessian_check(beta, s2, pi)
        else:
            hmin = hmax = np.nan; npos = np.nan; p = 3
        row = dict(K=K, n=N, npar=met["npar"], LL=ll, AIC=met["AIC"], BIC=met["BIC"], aBIC=met["aBIC"],
                   entropy=met["entropy"], AvePP=met["avepp"],
                   min_class_share=float(pi.min()),
                   pi=[float(x) for x in pi],
                   s2=[float(x) for x in s2],
                   beta=[float(x) for x in beta.ravel()],
                   assigned_n=[int(x) for x in n_ass],
                   assigned_share=[float(x) for x in n_ass / N],
                   per_class_AvePP=per_avepp, occ_ge_0_8=occ08,
                   n_starts=STARTS[K], n_starts_reached_best=int((np.abs(lls - ll) < 1e-4).sum()),
                   repl_starts=REPL_STARTS[K], repl_LL=float(best_r["ll"]),
                   repl_reached_best=int((np.abs(lls_r - ll) < 1e-4).sum()),
                   top20_LL=[float(x) for x in np.sort(lls)[::-1][:20]],
                   distinct_modes=modes_of(lls)[:5],
                   max_abs_grad=gmax, hess_min_eig=hmin, hess_max_eig=hmax, hess_n_positive=npos,
                   npar_hess=p, seconds=round(time.time() - t0, 1))
        rows.append(row)
        params[K] = dict(beta=beta.tolist(), s2=s2.tolist(), pi=pi.tolist(), LL=ll, n_iter=int(best["n_iter"]))
        if K == 3:
            best_post = post.copy()
        log("\n== K=%d ==" % K)
        log("LL %.4f  AIC %.2f  BIC %.2f  aBIC %.2f  entropy %.4f  AvePP %.4f" %
            (ll, met["AIC"], met["BIC"], met["aBIC"], met["entropy"], met["avepp"]))
        log("pi %s  assigned n %s  per-class AvePP %s  occ>=0.8 %s" %
            (np.round(pi, 4).tolist(), n_ass.tolist(), np.round(per_avepp, 3).tolist(), np.round(occ08, 3).tolist()))
        log("beta %s  s2 %s" % (np.round(beta, 3).tolist(), np.round(s2, 3).tolist()))
        log("starts reaching best: %d/%d ; replication %d/%d (repl LL %.4f); max|grad| %.2e" %
            (row["n_starts_reached_best"], STARTS[K], row["repl_reached_best"], REPL_STARTS[K],
             row["repl_LL"], gmax))
        if K > 1:
            log("Hessian of -logL at solution: min eig %.4g, max eig %.4g, positive %d/%d" %
                (hmin, hmax, npos, p))
        log("distinct LL modes (LL, count):", [[round(m[0], 3), m[1]] for m in row["distinct_modes"]])
        log("elapsed %.1fs" % row["seconds"])

    flat = []
    for r in rows:
        flat.append({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    pd.DataFrame(flat).to_csv(os.path.join(OUT, "fit_summary.csv"), index=False, encoding="utf-8-sig")
    with open(os.path.join(OUT, "fit_params.json"), "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in params.items()}, f, ensure_ascii=False, indent=2)

    p3 = pd.DataFrame({
        "ID": ID, "cesd11": Y[:, 0], "cesd13": Y[:, 1], "cesd15": Y[:, 2],
        "class_modal": best_post.argmax(1) + 1, "max_posterior": best_post.max(1),
        "post_class1": best_post[:, 0], "post_class2": best_post[:, 1], "post_class3": best_post[:, 2],
    })
    p3.to_csv(os.path.join(OUT, "posterior_k3.csv"), index=False, encoding="utf-8-sig")

    open(os.path.join(OUT, "run_log.txt"), "w", encoding="utf-8").write("\n".join(log_lines) + "\n")
    outs = ["input_y1910.csv", "fit_summary.csv", "fit_params.json", "posterior_k3.csv", "run_log.txt"]
    manifest = dict(date=time.strftime("%Y-%m-%d %H:%M:%S"),
                    source_file=DATA, source_sha256=sha256(DATA),
                    input_file=inp_path, input_sha256=sha256(inp_path),
                    n=N, observed_per_wave=(~miss).sum(0).tolist(),
                    missing_patterns=dict(sorted(pat.items())),
                    model=dict(waves=["2011", "2013", "2015"], times=[0, 2, 4], growth="linear",
                               class_specific_intercept_slope=True,
                               growth_factor_variances="fixed to 0 within class (LCGA)",
                               residual_variances="constant across time within class, free across classes, covariance 0",
                               mixing_proportions="free (estimated in M step)",
                               missing="FIML / MAR", estimator="ML via EM"),
                    settings=dict(starts=STARTS, repl_starts=REPL_STARTS, seed=SEED, repl_seed=REPL_SEED,
                                  max_iter=MAX_ITER, tol=TOL, min_s2=MIN_S2, workers=NWORK),
                    software=dict(python=platform.python_version(), numpy=np.__version__,
                                  pandas=pd.__version__, mplus="not available"),
                    script=os.path.abspath(__file__), script_sha256=sha256(os.path.abspath(__file__)),
                    core_sha256=sha256(os.path.join(HERE, "lcga_free_core.py")),
                    outputs={o: sha256(os.path.join(OUT, o)) for o in outs},
                    total_seconds=round(time.time() - t_start, 1))
    with open(os.path.join(OUT, "run_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    log("\nDONE. total %.1fs" % (time.time() - t_start))


if __name__ == "__main__":
    main()
