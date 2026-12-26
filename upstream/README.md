# `upstream/` — construction of the shared cohort and the exposure

These scripts rebuild the individual-level working files that the analysis scripts in the repository root read. They are adapted from the team's shared construction code: only the input/output directories have been parameterised (`CHARLS_RAW_DIR`, `NC_UPSTREAM_OUT`), the statistical logic is unchanged.

| Script | Reads | Writes (to `NC_UPSTREAM_OUT`, default `upstream/`) | Expected result |
|---|---|---|---|
| `00_build_sleep_cohort.py` | `$CHARLS_RAW_DIR/2011/health_status_and_functioning.dta`, `2013/`, `2015/` | `cohort_high_risk.csv` (17,596 rows), `flow.csv` | high-risk cohort (baseline <6 h and CES-D-10 <10): **1,910**; 2013 measured 1,460, 2015 measured 1,405, both waves 1,193 |
| `01_build_env_score.py` | `$CHARLS_RAW_DIR/2011/housing_characteristics.dta` (+ 2012/2013/2015 for audit), `cohort_high_risk.csv` | `env_score_2011_household.csv` (10,081 households; 9,835 scored), `cohort_with_env.csv`, audit workbook | cohort with score: **1,855**; poor 487 / middle 439 / good 929 |
| `03_build_cohort_cesd9.py` | `$CHARLS_RAW_DIR/2011–2015` health files | `cohort_cesd9.csv` | 9-item CES-D (sleep item `dc015` removed): ≥9 cohort **2,120**, ≥10 cohort **2,378** |
| `lcga_core.py` | imported by `03_lcga_fit.py`, `06_onestep.py`, `08_sens_cohorts.py` | — | free-proportion LCGA EM engine (three linear time points t = 0/2/4, within-class, time-invariant residual variances allowed to differ across classes, FIML, cluster-robust covariance) |
| `lcga_core_fixedpi_legacy.py` | archived only (not imported by any main script) | — | previous fixed-proportion EM engine kept for provenance |
| `build_env_excel.py` | helper for `01_build_env_score.py` | audit workbook `研究一_环境指标对照与综合评分.xlsx` | — |

## Key definitions implemented here

- **Sleep duration**: CHARLS `da049` (hours per night), cleaned to (0, 14] h. `sleep_short` = 1 if <6 h, 0 if 6–9 h, missing if >9 h (long sleepers are neither exposed nor reference; they do not enter the high-risk cohort).
- **Depressive symptoms**: CES-D-10 items `dc009–dc018`, original 1–4 coding summed and set on a 0–30 scale; `dc013` and `dc016` reverse-scored (`5 − x`). Cut-off ≥10. Cohort requirement: `cesd11 < 10`.
- **High-risk cohort** (`cohort_main`): baseline short sleep (<6 h) **and** CES-D-10 <10. n = 1,910.
- **Environmental quality score** (`env_score`, 0–100): 100 × mean of three equally weighted 0–1 components, all three required:
  - cooking fuel (`i022`): solid fuel (coal, crop residue) = 0; gas / electricity / biogas = 1; other = missing;
  - tap water (`i017`): yes = 1, no = 0;
  - building structure (`i004`): 1.00 (concrete/steel) > 0.75 (brick-wood) > 0.50 (mixed) > 0.25 (adobe) > 0 (wood/bamboo/grass, felt, iron sheet, cave, tent); other = missing.
  - Strata: ≤33.33 poor, 33.34–66.66 middle, ≥66.67 good (values are multiples of 1/12 on a 0–100 scale).
  - Indoor temperature perception (`i026`) is **not** in the score (cross-wave correlation 0.03); it is used only in sensitivity analysis S4.

## Notes

- The scripts write intermediate files with Chinese column labels and names in some audit exports; those are not needed for the statistical pipeline.
- `03_build_cohort_cesd9.py` reproduces the team's 9-item recount workbook. Its internal narrative refers to an earlier plan in which the 9-item score was the primary definition; in the present study the 10-item ≥10 definition is primary and the 9-item cohorts are used **only** for sensitivity analyses S2 (≥10) and S3 (≥9).
- All outputs written here are individual-level and are excluded from version control by `.gitignore`.
