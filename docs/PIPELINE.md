# Analysis pipeline

Run all commands from the repository root with the environment in `requirements.txt` (Python 3.8.8; NumPy 1.24.4, pandas 2.0.3, SciPy 1.10.1, statsmodels 0.14.1, matplotlib 3.7.5). Runtime on a standard laptop: the upstream and main-data steps take seconds; `03_lcga_fit.py` (80 random starts × 5 class solutions) and `08_sens_cohorts.py` (three refits) take several minutes; the remaining steps are fast.

## 1. Stage map

| Step | Script | Inputs | Outputs | Manuscript artefact |
|---|---|---|---|---|
| 0a | `upstream/00_build_sleep_cohort.py` | raw CHARLS 2011–2015 health files | `cohort_high_risk.csv`, `flow.csv` | cohort definition (n = 1,910; 1,193 with both follow-ups) |
| 0b | `upstream/01_build_env_score.py` | raw housing files, `cohort_high_risk.csv` | `env_score_2011_household.csv`, `cohort_with_env.csv` | environmental score; n = 1,855 (487/439/929) |
| 0c | `upstream/03_build_cohort_cesd9.py` | raw CES-D items | `cohort_cesd9.csv` | 9-item cohorts for S2/S3 (2,378 / 2,120) |
| 1 | `01_build_master.py` | `cohort_with_env.csv`, demographics, health behaviours, PSU, PM2.5 | `master2011.csv` | analysis file (17,596 rows) |
| 2 | `02_cross_sectional.py` | `master2011.csv` | `results_cross.json` | **Fig. 2** (cross-sectional models, n ≈ 14,800) |
| 3 | `03_lcga_fit.py` | `cohort_with_env.csv`, `upstream/lcga_core.py` | `results_lcga.json`, `traj_main_posterior.csv` | **Fig. 3**, **Table 2** |
| 4 | `05_mnlogit.py` | `master2011.csv`, `traj_main_posterior.csv` | `results_mnlogit.json` | anxiety-proxy specification; earlier interaction estimates (kept for provenance) |
| 5 | `06_onestep.py` | `master2011.csv`, `traj_main_posterior.csv`, `lcga_core.py` | `results_onestep.json` | alternative estimator in **Table 3** / **Fig. 4b** |
| 6 | `07_sensitivity.py` | `master2011.csv`, `traj_main_posterior.csv` | `results_main2.json` | **Table 3**, **Fig. 4b**, **Fig. 5b**, S4–S8, posterior-draw MI, S3 continuous endpoint, PCA score |
| 7 | `08_sens_cohorts.py` | `master2011.csv`, `cohort_cesd9.csv`, `lcga_core.py` | `results_sens_cohorts.json`, `sens_S*_posterior.csv` | re-screened cohorts S1–S3 (Fig. 5b) |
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

- Three time points t = 0, 2, 4 years; linear growth within class; latent class growth analysis with class-specific intercepts and slopes, class-invariant residual variance, FIML for missing waves (all 1,910 retained).
- K = 1–5 fitted with 80 random starts (seed 20261029 + K). Selection reported via AIC, BIC, aBIC, entropy, AvePP, smallest-class share and interpretability; 3-class solution selected (BIC 26,375.4; entropy 0.458; AvePP 0.727; smallest class 30.6%).
- Standard errors cluster-robust by household (`householdID`). Posterior probabilities saved per participant.
- **Not computed:** LMR-LRT and BLRT (need Mplus; reported as NA in Table 2). `04_bootstrap_blrt.py` is not included because the bootstrap LRT attempt was unreliable.

### Trajectory-class regressions (Tables 3, S1–S8)

| Model | Covariates | n |
|---|---|---|
| Model 1 | none | 1,855 |
| Model 2 | age, sex, education (2 indicators), marital status, urban/rural | 1,853 |
| Model 3 | Model 2 + smoking, alcohol, chronic disease count | 1,852 |
| Model 3 + anxiety proxy | Model 3 + CES-D item 6 (`dc014`) | 1,841 |

- Outcome: 3-class trajectory membership (low-decreasing = reference); exposure: environmental stratum (poor = reference) or continuous score.
- Estimation: multinomial logistic regression with cluster-robust SE by `householdID`; Wald tests; exact P values (P < 0.001 shown as such).
- **Classification error.** Two estimators are reported alongside modal-class models: (i) one-step joint LCGA with covariates in the class-probability model (`06_onestep.py`, Nagin risk formulation); (ii) posterior-probability multiple imputation, 30 random draws from each participant's posterior distribution, models refitted and pooled with Rubin's rules (`07_sensitivity.py`), approximating the BCH/three-step correction.
- `wmnlogit.py` implements weighted multinomial logistic regression with numerical Hessian and cluster-robust sandwich covariance, because statsmodels' `freq_weights` is ignored by the Newton optimizer.

### Sensitivity analyses

| Label | Specification | Script |
|---|---|---|
| S1 | CES-D-10 ≥12 cut-off, cohort re-screened (n = 2,379) and LCGA refitted | `08_sens_cohorts.py` |
| S2 | 9-item CES-D ≥10 (n = 2,378), LCGA refitted | `08_sens_cohorts.py` |
| S3 | 9-item CES-D ≥9 (n = 2,120), LCGA refitted | `08_sens_cohorts.py` |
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
- Likelihood-ratio tests compare models with and without the product term (df = 2 because the term affects both non-reference contrasts).

## 3. Output conventions

- **Figures:** 180 mm double-column width, Arial 5–7 pt, Okabe–Ito colour-blind safe palette, editable text (TrueType 42), 400 dpi PDF + 600 dpi PNG. Panel letters lower-case bold. Class colours are fixed across figures (`style.py`).
- **Tables:** three-line format, 9–10 pt, one Word file `tables/Tables_1-3.docx`; matching Excel workbooks in `source_data/` hold exactly the values plotted/reported.
- **Number provenance:** all values shown in figures/tables are generated from JSON result files produced by the scripts above; `numbers.json` is the single consolidated object used by the plotting/table code. No numbers are typed by hand into figure code.

## 4. Reproducibility checks performed

1. Rebuilding the upstream cohort and exposure reproduced the cohort counts exactly (1,910; 1,855; 487/439/929; 1,193 with both waves).
2. `01_build_master.py` regenerated `master2011.csv` byte-identically (MD5 `76af2cbf00641d3aaf1cef31f9511d5f`).
3. Every sample size in the manuscript text, figures, captions and tables was checked against the JSON results (1,910 / 1,193 / 1,855 / 1,853 / 1,852 / 1,841; strata 487/439/929; class counts 701/736/473 in the full cohort and 681/710/461 in the n = 1,852 sample).
4. The interaction analysis (`14_interactions.py`) was aligned with the main covariate set, so Fig. 5a, Results and Discussion all use n = 1,852 (931 men / 921 women).
