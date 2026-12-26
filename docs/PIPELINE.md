# Analysis pipeline

Run all commands from the repository root with the environment in `requirements.txt` (Python 3.8.8; NumPy 1.24.4, pandas 2.0.3, SciPy 1.10.1, statsmodels 0.14.1, matplotlib 3.7.5). Runtime on a standard laptop: the upstream and main-data steps take seconds; `03_lcga_fit.py` (reads the Mplus 8.3 evidence pack and verifies K = 4) and `08_sens_cohorts.py` (three K = 4 refits with 30 starts each) take a few minutes; the remaining steps are fast.

## 1. Stage map

| Step | Script | Inputs | Outputs | Manuscript artefact |
|---|---|---|---|---|
| 0a | `upstream/00_build_sleep_cohort.py` | raw CHARLS 2011–2015 health files | `cohort_high_risk.csv`, `flow.csv` | cohort definition (n = 1,910; 1,193 with both follow-ups) |
| 0b | `upstream/01_build_env_score.py` | raw housing files, `cohort_high_risk.csv` | `env_score_2011_household.csv`, `cohort_with_env.csv` | environmental score; n = 1,855 (487/439/929) |
| 0c | `upstream/03_build_cohort_cesd9.py` | raw CES-D items | `cohort_cesd9.csv` | 9-item cohorts for S2/S3 (2,378 / 2,120) |
| 1 | `01_build_master.py` | `cohort_with_env.csv`, demographics, health behaviours, PSU, PM2.5 | `master2011.csv` | analysis file (17,596 rows) |
| 2 | `02_cross_sectional.py` | `master2011.csv` | `results_cross.json` | **Fig. 2** (cross-sectional models, n ≈ 14,800) |
| 3 | `03_lcga_fit.py` | `cohort_with_env.csv`, `upstream/lcga_core.py`, `lcga_model_selection/` (Mplus 8.3 evidence pack) | `results_lcga.json`, `traj_main_posterior.csv` | **Fig. 3**, **Table 2** |
| 4 | `05_mnlogit.py` | `master2011.csv`, `traj_main_posterior.csv` | `results_mnlogit.json` | anxiety-proxy specification; earlier interaction estimates (kept for provenance) |
| 5 | `06_onestep.py` | `master2011.csv`, `traj_main_posterior.csv`, `lcga_core.py` | `results_onestep.json` | alternative estimator in **Table 3** / **Fig. 4b** |
| 6 | `07_sensitivity.py` | `master2011.csv`, `traj_main_posterior.csv` | `results_main2.json` | **Table 3**, **Fig. 4b**, **Fig. 5b**, S4–S8, posterior-draw MI, S3 continuous endpoint, PCA score |
| 7 | `08_sens_cohorts.py` | `master2011.csv`, `cohort_cesd9.csv`, `lcga_core.py` | `results_sens_cohorts.json`, `sens_S*_posterior.csv` | re-screened cohorts S1–S3 refitted with the K = 4 free-proportion model (Fig. 5b) |
| 8 | `14_interactions.py` | `master2011.csv`, `traj_main_posterior.csv` | `results_inter.json` | **Fig. 5a**, interaction estimates in Results/Discussion |
| 9 | `09_numbers.py` | `master2011.csv`, all `results_*.json` | `numbers.json` | Table 1 cells + consolidated results |
| 10 | `13_desc_env.py` | `master2011.csv`, `numbers.json` | updated `numbers.json` (`desc_env_1855`) | descriptive CES-D-10 means by stratum (R12) |
| 11 | `10_figures.py [1..5\|all]` | `numbers.json`, `results_*.json`, `traj_main_posterior.csv` | `figures/Figure1–5.pdf/.png` | **Figs. 1–5** |
| 12 | `11_tables.py` | `results_*.json`, `numbers.json` | `tables/Tables_1-3.docx`, `source_data/Table1–3_source_data.xlsx` | **Tables 1–3**, Source Data |
| 13 | `12_fill_draft.py` | `numbers.json`, `figures/`, `results_*.json` | Chinese working manuscript (internal) | not needed for results |

## 2. Model specification summary

### Cross-sectional models (`02_cross_sectional.py`)

- Outcomes: short sleep (`sleep_short`, n ≈ 14,900) and depressive symptoms (`dep11`, n ≈ 14,800), each regressed on the environmental score.
- Model 1: exposure only. Model 2: + age, sex, education, marital status, urban/rural. Model 3: + current smoking, alcohol use, number of chronic diseases. For the depression outcome an additional Model 3b adds short sleep.
- Exposure parameterisations: continuous (`env10`, per 10 points), stratum indicators (middle, good vs poor), ordinal trend (0/1/2). ORs with 95% CIs; standard errors cluster-robust by community/PSU (`communityID`).

### Trajectory model (`03_lcga_fit.py`)

- Three time points t = 0, 2, 4 years; linear growth within class; latent class growth analysis with class-specific intercepts and slopes (within-class variances fixed to 0), within-class, time-invariant residual variances that were allowed to differ across classes, residual covariances fixed to 0, free mixing proportions, FIML for missing waves (all 1,910 retained).
- K = 1–5 fitted in Mplus 8.3 (TYPE = MIXTURE, ESTIMATOR = MLR; STARTS = 1,000 200, K = 1: 500 100; TECH11/TECH14; LRTSTARTS = 0 0 100 20, K = 2: 0 0 40 8; BLRT bootstrap draws 1,000 for K = 2–4 and 2,000 for K = 5), with an independent Python free-proportion EM implementation used for verification and downstream posteriors (all |ΔLL| ≤ 0.0004; modal assignments identical).
- Model selection: **K = 4** is the frozen main model. K = 3 was rejected by information criteria and by the K = 4 vs K = 3 VLMR/adjusted LMR/BLRT tests (P = 0.007 / 0.008 / <0.001). K = 5 had a nominally lower BIC (by 5.7) and a significant BLRT (P = 0.008), but its VLMR and adjusted LMR were not significant (P = 0.723 and 0.726), local maxima occurred in 1,113 of 1,973 valid bootstrap draws, and its smallest class was 3.7% (n = 69); K = 5 was therefore judged unstable. Not all indices favour K = 4 (entropy was highest at K = 5 and K = 2), so the choice rests on a joint judgement of information criteria, formal K = 4 vs K = 3 tests, class size and stability.
- K = 4 solution: LL −13,086.22; AIC 26,202.44; BIC 26,285.76; aBIC 26,238.11; entropy 0.556; AvePP 0.727; shares 43.7% / 8.9% / 35.3% / 12.1%; modal counts 999 / 146 / 596 / 169. Primary contrast: class 4 (high-steep rising) vs class 1 (moderate-decreasing, reference).
- Standard errors cluster-robust by household (`householdID`). Posterior probabilities saved per participant.

### Trajectory-class regressions (Tables 3, S1–S8)

| Model | Covariates | n |
|---|---|---|
| Model 1 | none | 1,855 |
| Model 2 | age, sex, education (2 indicators), marital status, urban/rural | 1,853 |
| Model 3 | Model 2 + smoking, alcohol, chronic disease count | 1,852 |
| Model 3 + anxiety proxy | Model 3 + CES-D item 6 (`dc014`) | 1,841 |

- Outcome: K = 4 trajectory-class membership (moderate-decreasing class 1 = reference; primary contrast high-steep rising class 4 vs class 1; all other class contrasts also saved in Source Data); exposure: environmental stratum (poor = reference) or continuous score.
- Estimation: multinomial logistic regression with cluster-robust SE by `householdID`; Wald tests; exact P values (P < 0.001 shown as such).
- **Classification error.** Two estimators are reported alongside modal-class models: (i) one-step joint LCGA with covariates and a free class intercept in the class-probability model (`06_onestep.py`; exploratory numerical estimate only—near-singular covariance in the anxiety-proxy specification, smallest Hessian eigenvalue ≈2.3×10⁻⁸, and Mplus 8.3 one-step fits did not converge to a stable non-degenerate solution; interval diagnostic only); (ii) posterior-probability multiple imputation, 100 random draws (seed 20261223) from each participant's posterior distribution, models refitted and pooled with Rubin's rules (`07_sensitivity.py`), approximating the BCH/ML3 correction.
- `wmnlogit.py` implements weighted multinomial logistic regression with numerical Hessian and cluster-robust sandwich covariance, because statsmodels' `freq_weights` is ignored by the Newton optimizer.

### Sensitivity analyses

| Label | Specification | Script |
|---|---|---|
| S1 | CES-D-10 ≥12 cut-off, cohort re-screened (n = 2,379) and K = 4 free-proportion LCGA refitted | `08_sens_cohorts.py` |
| S2 | 9-item CES-D ≥10 (n = 2,378), K = 4 LCGA refitted | `08_sens_cohorts.py` |
| S3 | 9-item CES-D ≥9 (n = 2,120), K = 4 LCGA refitted | `08_sens_cohorts.py` |
| S3-cont | Continuous CES-D-10 at 2015, linear model per 10 points | `07_sensitivity.py` |
| S4 | Additional adjustment for city PM2.5 (2011) or indoor temperature (`i026`) | `07_sensitivity.py` |
| S5 | Additional adjustment for baseline CES-D-10 score | `07_sensitivity.py` |
| S6 | Stratification by urban/rural residence and by sex (covariate dropped within stratum) | `07_sensitivity.py` |
| S7 | Multiple imputation of covariates (20 imputations, chained equations, Rubin's rules; n = 1,855) | `07_sensitivity.py` |
| S8 | Inverse-probability weighting for completing both follow-ups (response model, weights truncated at 99th percentile) | `07_sensitivity.py` |
| S9 | Exclusion of baseline sleep-aid users — **not estimable** (item asked of 87 respondents only) | `07_sensitivity.py` (feasibility record) |
| PCA | Score weights re-estimated by first principal component (loadings 0.62/0.56/0.55, 49.4% variance) | `07_sensitivity.py` |

### Exploratory interactions (`14_interactions.py`)

- Model 3 covariate set (no anxiety proxy): `env10`, sex or centred sleep hours, the product term, age, education, marital status, urban/rural, smoking, alcohol, chronic diseases. n = 1,852; 931 men, 921 women.
- Likelihood-ratio tests compare models with and without the product term (df = 3 because the term affects all three non-reference class contrasts).

## 3. Output conventions

- **Figures:** 180 mm double-column width, Arial 5–7 pt, Okabe–Ito colour-blind safe palette, editable text (TrueType 42), 400 dpi PDF + 600 dpi PNG. Panel letters lower-case bold. Class colours are fixed across figures (`style.py`).
- **Tables:** three-line format, 9–10 pt, one Word file `tables/Tables_1-3.docx`; matching Excel workbooks in `source_data/` hold exactly the values plotted/reported.
- **Number provenance:** all values shown in figures/tables are generated from JSON result files produced by the scripts above; `numbers.json` is the single consolidated object used by the plotting/table code. No numbers are typed by hand into figure code.

## 4. Reproducibility checks performed

1. Rebuilding the upstream cohort and exposure reproduced the cohort counts exactly (1,910; 1,855; 487/439/929; 1,193 with both waves).
2. `01_build_master.py` regenerated `master2011.csv` byte-identically (MD5 `76af2cbf00641d3aaf1cef31f9511d5f`).
3. Every sample size in the manuscript text, figures, captions and tables was checked against the JSON results (1,910 / 1,193 / 1,855 / 1,853 / 1,852 / 1,841; strata 487/439/929; class counts 701/736/473 in the full cohort and 681/710/461 in the n = 1,852 sample).
4. The interaction analysis (`14_interactions.py`) was aligned with the main covariate set, so Fig. 5a, Results and Discussion all use n = 1,852 (931 men / 921 women).
