# -*- coding: utf-8 -*-
"""Parametric-bootstrap likelihood ratio test (BLRT) for the corrected free-pi LCGA.

For each K = 2..5:  H0: K-1 classes  vs  H1: K classes.
  - data are generated from the fitted (K-1)-class model (free mixing proportions),
    each individual keeping his/her own missing-wave pattern (the refits use FIML);
  - each bootstrap sample is refitted for K-1 and K classes by multi-start EM:
      * K-1 refit: warm start at the generating parameters + 2 random starts;
      * K refit: starts obtained by splitting each of the K-1 classes into two
        (mean +- 0.6, half the class weight) + K_STARTS[K] random starts;
  - LRT_b = 2 (LL_K,b - LL_{K-1},b);  p = (#{LRT_b >= LRT_obs} + 1) / (B + 1).

Run:  python blrt.py
Reads fit_params.json (produced by run_fit.py); writes blrt_results.json / blrt_summary.csv / blrt_log.txt.
"""
import os, sys, json, time, platform
from multiprocessing import Pool
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lcga_free_core as F

DATA = os.path.join(ANALYSIS, "upstream", "cohort_with_env.csv")
START_SEED = 20261226
K_RANDOM = {2: 2, 3: 2, 4: 2, 5: 2}
K0_RANDOM = 2
B_SET = {2: 500, 3: 500, 4: 500, 5: 500}
BOOT_TOL = 1e-6
BOOT_MAXITER = 200

_d = pd.read_csv(DATA, encoding="utf-8-sig")
_d = _d[_d["cohort_main"] == 1].reset_index(drop=True)
Y = _d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
MASK = ~np.isnan(Y)
N = len(Y)
T = F.TIMES
PARAMS = json.load(open(os.path.join(HERE, "fit_params.json"), encoding="utf-8"))


def _rmax(lls):
    lls = np.asarray(lls, float)
    return float(lls.max()), int((lls >= lls.max() - 1e-4).sum())


def _split_starts(beta0, s20, pi0):
    """K starts by splitting each of the K-1 classes into two."""
    K0 = len(s20)
    out = []
    for g in range(K0):
        beta = np.vstack([beta0, beta0[g:g + 1]])
        s2 = np.concatenate([s20, s20[g:g + 1]])
        pi = np.concatenate([pi0, [pi0[g]]])
        for sgn in (+1.0, -1.0):
            b = beta.copy()
            b[K0, 0] += sgn * 0.6
            out.append((b, s2.copy(), pi.copy() / pi.sum()))
    return out


def _run_start(Yf, mask, K, beta, s2, pi):
    r = F.em_one(Yf, mask, T, beta, s2, pi, max_iter=BOOT_MAXITER, tol=BOOT_TOL)
    return float(r["ll"])


def _one_replicate(args):
    K, b = args
    p0 = PARAMS[str(K - 1)]
    beta0 = np.array(p0["beta"]); s20 = np.array(p0["s2"]); pi0 = np.array(p0["pi"])
    rng = np.random.default_rng([START_SEED, K, b])
    cls = rng.choice(K - 1, size=N, p=pi0)
    noise = rng.normal(size=(N, 3)) * np.sqrt(s20[cls])[:, None]
    Yg = beta0[cls, 0:1] + beta0[cls, 1:2] * T[None, :] + noise
    Yb = np.where(MASK, Yg, np.nan)
    mask = ~np.isnan(Yb)
    Yf = np.where(mask, Yb, 0.0)

    # K-1 refit: truth warm start + random starts
    lls0 = [_run_start(Yf, mask, K - 1, beta0, s20, pi0)]
    for _ in range(K0_RANDOM):
        b0 = np.column_stack([rng.uniform(2.0, 9.0, K - 1), rng.uniform(-1.5, 2.5, K - 1)])
        lls0.append(_run_start(Yf, mask, K - 1, b0, np.full(K - 1, 9.0), rng.dirichlet(np.ones(K - 1))))
    ll0, n0best = _rmax(lls0)

    # K refit: split starts + random starts
    llsk = []
    for (bb, ss, pp) in _split_starts(beta0, s20, pi0):
        llsk.append(_run_start(Yf, mask, K, bb, ss, pp))
    for _ in range(K_RANDOM[K]):
        b0 = np.column_stack([rng.uniform(2.0, 9.0, K), rng.uniform(-1.5, 2.5, K)])
        llsk.append(_run_start(Yf, mask, K, b0, np.full(K, 9.0), rng.dirichlet(np.ones(K))))
    llk, nkbest = _rmax(llsk)

    return dict(K=K, b=b, ll0=ll0, llk=llk, lrt=2.0 * (llk - ll0),
                n0_at_best=n0best, n0_fits=len(lls0), nk_at_best=nkbest, nk_fits=len(llsk))


def main():
    logf = open(os.path.join(HERE, "blrt_log.txt"), "w", encoding="utf-8")

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True); logf.write(s + "\n"); logf.flush()

    log("BLRT (parametric bootstrap) for the corrected free-pi LCGA")
    log("date", time.strftime("%Y-%m-%d %H:%M:%S"), "| python", platform.python_version(),
        "| numpy", np.__version__, "| cpus", os.cpu_count())
    log("data", DATA, "n =", N, "| master seed", START_SEED)
    log("K refit starts: 2 split starts per K-1 class + random %s; K-1 refit: truth + %d random" % (
        K_RANDOM, K0_RANDOM))
    log("EM settings for bootstrap refits: tol %g, max_iter %d" % (BOOT_TOL, BOOT_MAXITER))
    log("B per comparison:", B_SET)
    t_all = time.time()
    ks = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [2, 3, 4, 5]
    respath = os.path.join(HERE, "blrt_results.json")
    out = json.load(open(respath, encoding="utf-8")) if os.path.exists(respath) else {}
    for K in ks:
        t0 = time.time()
        B = B_SET[K]
        ll0_obs = PARAMS[str(K - 1)]["LL"]; llk_obs = PARAMS[str(K)]["LL"]
        lrt_obs = 2.0 * (llk_obs - ll0_obs)
        with Pool(os.cpu_count()) as pool:
            res = pool.map(_one_replicate, [(K, b) for b in range(B)], chunksize=4)
        lrts = np.array([r["lrt"] for r in res])
        cnt = int((lrts >= lrt_obs - 1e-8).sum())
        out[str(K)] = dict(K=K, K0=K - 1, B=B, LL_K_obs=llk_obs, LL_K0_obs=ll0_obs, LRT_obs=lrt_obs,
                           n_boot_ge_obs=cnt, p_plus1=(cnt + 1) / (B + 1), p_raw=cnt / B,
                           mean_LRT_boot=float(lrts.mean()), sd_LRT_boot=float(lrts.std(ddof=1)),
                           q50=float(np.median(lrts)), q95=float(np.percentile(lrts, 95)),
                           q99=float(np.percentile(lrts, 99)), max_LRT_boot=float(lrts.max()),
                           frac_lrt_le_1=float((lrts <= 1.0).mean()),
                           mean_n_best_K0=float(np.mean([r["n0_at_best"] for r in res])),
                           mean_n_best_K=float(np.mean([r["nk_at_best"] for r in res])),
                           frac_nk_best_gt1=float(np.mean([r["nk_at_best"] > 1 for r in res])),
                           seconds=round(time.time() - t0, 1), boot_lrt=[float(x) for x in lrts])
        log("K=%d vs %d: LRT_obs %.2f | boot mean %.2f sd %.2f median %.2f q95 %.2f q99 %.2f max %.2f | "
            "#>=obs %d/%d | p (cnt+1)/(B+1) = %.4f | time %.0fs" %
            (K, K - 1, lrt_obs, lrts.mean(), lrts.std(ddof=1), np.median(lrts),
             np.percentile(lrts, 95), np.percentile(lrts, 99), lrts.max(), cnt, B,
             (cnt + 1) / (B + 1), time.time() - t0))
    with open(respath, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    rows = [{k: v for k, v in out[o].items() if k != "boot_lrt"} for o in sorted(out, key=int)]
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "blrt_summary.csv"), index=False, encoding="utf-8-sig")
    log("total %.1f s" % (time.time() - t_all))
    logf.close()


if __name__ == "__main__":
    main()
