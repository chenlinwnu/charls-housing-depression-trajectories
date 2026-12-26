# Mplus 8.3 one-step joint-model diagnostics (2026-12-26)

These runs were attempted after the 1226 full-draft review to check whether the one-step
joint LCGA + class-probability model could be refitted in Mplus with formal cluster-robust
standard errors.

Inputs (`*.dat`) are individual-level and are excluded from version control; outputs
(`*.out`, `*.log`) are verbose and are also excluded. The input templates are tracked here
for reproducibility.

## Runs

| File | Specification | STARTS | Result |
|---|---|---|---|
| `onestep_m3.inp` | K = 4 LCGA + Model 3 covariates **with anxiety proxy** (n = 1,841); `c#1`–`c#3 ON` covariates, `CLUSTER = household` | 40 10 | Class 1 had 0 participants; multinomial logit parameters fixed to avoid a singular information matrix (quasi-complete separation on the anxiety item). |
| `onestep_m3noanx.inp` | K = 4 LCGA + Model 3 covariates **without anxiety proxy** (n = 1,852) | 500 100 | Best LL −12,689.33 with a 3-person boundary class (class 3, 0.16%); best LL not replicated; parameters fixed to avoid singularity. |

Neither run produced a stable non-degenerate joint solution comparable to the main
K = 4 LCGA solution (LL −13,086.22; shares 43.7/8.9/35.3/12.1%). The Python EM one-step
estimator is therefore reported in the manuscript as an **exploratory numerical estimate**
with the near-singular Hessian disclosed (Model 3 + anxiety proxy: 51/51 Hessian
eigenvalues positive but smallest eigenvalue 2.3×10⁻⁸; trend and continuous specifications
each had one non-positive eigenvalue). Its interval is diagnostic only.
