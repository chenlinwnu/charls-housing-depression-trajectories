# Residential environmental quality and depressive symptom trajectories among short-sleeping middle-aged and older adults

**Analysis code and aggregate results for a CHARLS 2011–2015 prospective cohort study** (manuscript in preparation for *Nature Communications*)

---

## 1. What this repository is

This repository contains the complete analysis pipeline, aggregate results, figures, tables and source data for a study that:

1. builds a household **residential environmental quality score** from three equally weighted 2011 CHARLS indicators (cooking fuel, tap water, building structure);
2. identifies **heterogeneous depressive-symptom trajectories** across 2011, 2013 and 2015 with latent class growth analysis (LCGA) among middle-aged and older adults who were **short sleepers (<6 h/night) without baseline depressive symptoms**;
3. estimates the association between baseline environmental quality and **trajectory-class membership** with multinomial logistic regression (Models 1–3), plus exploratory interactions and nine pre-specified sensitivity analyses.

**Individual-level data are not redistributed.** CHARLS is a publicly accessible survey; its data use agreement does not allow redistribution of participant-level files. The repository therefore tracks code, documentation, aggregate `.json` results, figures, three-line tables and aggregate Source Data workbooks only. See §4 for how to obtain CHARLS data and rebuild the individual-level working files.

## 2. Study at a glance

| Item | Value |
|---|---|
| Data source | China Health and Retirement Longitudinal Study (CHARLS), waves 2011, 2013, 2015 |
| Baseline respondents | 17,596 |
| High-risk cohort (baseline <6 h sleep and CES-D-10 <10) | **1,910** |
| With both follow-ups (2013 and 2015) | **1,193** (62.5%) |
| With a residential environmental quality score | **1,855** (poor 487 / middle 439 / good 929) |
| Trajectory model | 3-class linear LCGA over t = 0/2/4 years, FIML, class-invariant residual variance; custom EM (`upstream/lcga_core.py`) |
| Classes (posterior-probability shares) | low-decreasing 34.4%, stable-moderate 34.9%, rising-high 30.6% |
| Exposure–class model | Multinomial logistic regression, poor stratum as reference, cluster-robust SE by household; n = 1,855 (Model 1), 1,853 (Model 2), 1,852 (Model 3) |

**Key estimates (rising-high vs low-decreasing; good vs poor stratum):** unadjusted OR 0.589 (95% CI 0.443–0.783, *P* < 0.001); adjusted for demographics and health behaviours (Model 3) OR 0.803 (0.581–1.111, *P* = 0.185); continuous score per 10 points, Model 3 OR 0.943 (0.898–0.990, *P* = 0.019); trend per grade OR 0.899 (0.765–1.057, *P* = 0.199). Exploratory product terms were not significant (environment × sex *P* = 0.851; environment × sleep hours *P* = 0.079). Across the nine pre-specified sensitivity analyses the adjusted odds ratios ranged from 0.53 to 0.90, with *P* values between 0.016 and 0.586; the manuscript therefore describes the association as **weak, directionally consistent but not robust enough for confirmatory or policy use**.

## 3. Repository layout

```
.
├── README.md                     this file
├── LICENSE                       MIT (code only; data remain under the CHARLS agreement)
├── CITATION.cff                  citation metadata
├── requirements.txt              Python 3.8 environment
│
├── upstream/                     construction of the shared cohort and exposure (from raw CHARLS Stata files)
│   ├── 00_build_sleep_cohort.py  sleep duration, CES-D-10, cohort flags, follow-up outcomes
│   ├── 01_build_env_score.py     household environmental quality score and merged cohort file
│   ├── 03_build_cohort_cesd9.py  9-item CES-D cohorts used by sensitivity analyses S2/S3
│   ├── lcga_core.py              LCGA EM engine (imported by the analysis scripts)
│   ├── build_env_excel.py        audit workbook helper for 01_build_env_score.py
│   └── README.md
│
├── 01_build_master.py            merges cohort with demographics, behaviours, geography, PM2.5  -> master2011.csv
├── 02_cross_sectional.py         cross-sectional logistic models (Fig. 2; n ~ 14,800)              -> results_cross.json
├── 03_lcga_fit.py                K = 1–5 LCGA fit statistics, class parameters, posterior draws     -> results_lcga.json, traj_main_posterior.csv
├── 05_mnlogit.py                 two-step multinomial models incl. anxiety-proxy specification     -> results_mnlogit.json
├── 06_onestep.py                 one-step joint LCGA + covariate models (Nagin risk)               -> results_onestep.json
├── 07_sensitivity.py             main ladder (no anxiety), S4–S8, posterior-draw MI, PCA, CES-D-15 -> results_main2.json
├── 08_sens_cohorts.py            re-screened sensitivity cohorts S1–S3                             -> results_sens_cohorts.json
├── 09_numbers.py                 single source of truth for every number in text/tables/figures    -> numbers.json
├── 13_desc_env.py                descriptive CES-D-10 means by environmental stratum               -> augmented numbers.json
├── 14_interactions.py            exploratory sex and sleep-duration interactions (n = 1,852)       -> results_inter.json
├── 10_figures.py                 Figures 1–5 (180 mm, Arial 5–7 pt, colour-blind safe)            -> figures/
├── 11_tables.py                  Tables 1–3 (three-line) + Source Data workbooks                   -> tables/, source_data/
├── 12_fill_draft.py              internal: assembles the Chinese working manuscript (template not included)
│
├── style.py  wmnlogit.py  docxkit.py    shared plotting style, weighted MNLogit helper, table helpers
│
├── figures/                      Figure1–5.pdf / .png
├── tables/                       Tables_1-3.docx
├── source_data/                  Table1–3_source_data.xlsx
│
├── results_*.json  numbers.json  aggregate model results (no individual-level records)
└── docs/
    ├── DATA_DICTIONARY.md        variables in master2011.csv and coding rules
    ├── PIPELINE.md               script → output → manuscript artefact map, reproduction order
    └── DATA_AND_CODE_AVAILABILITY.md   draft availability statements for the manuscript
```

## 4. Data access and requirements

**CHARLS raw data.** Requests are handled by the National School of Development, Peking University (https://charls.pku.edu.cn). The pipeline expects the Stata files of the 2011, 2013 and 2015 waves (`health_status_and_functioning.dta`, `housing_characteristics.dta`) under a raw-data directory (`2011/`, `2013/`, `2015/`), plus the 2011 `demographic_background.dta` and `PSU.dta` files and a city-level PM2.5 panel (`city_pm25_panel.csv`, matched by city; used only in sensitivity analysis S4). Paths are configurable through environment variables:

| Variable | Default (relative to the repository root) | Used by |
|---|---|---|
| `CHARLS_RAW_DIR` | `../../../数据` | `upstream/*.py`, `01_build_master.py` |
| `LIAOQI_DATA_DIR` | `../../../2-廖琪/数据` | `01_build_master.py` (demographics, PSU, PM2.5) |
| `NC_UPSTREAM_OUT` | `upstream/` | all scripts that read the cohort files |

Only the first two need to be set when reproducing elsewhere.

## 5. Reproducing the analysis

```bash
python -m venv .venv && source .venv/bin/activate   # Python 3.8.8
pip install -r requirements.txt

# 0. cohort and exposure construction from raw CHARLS files (writes to upstream/)
python upstream/00_build_sleep_cohort.py     # cohort_high_risk.csv (1,910 in cohort)
python upstream/01_build_env_score.py        # env_score_2011_household.csv, cohort_with_env.csv (1,855 scored)
python upstream/03_build_cohort_cesd9.py     # cohort_cesd9.csv (9-item cohorts: 2,120 / 2,378)

# 1. analysis-ready master file and models
python 01_build_master.py                    # master2011.csv (17,596 rows)
python 02_cross_sectional.py                 # -> results_cross.json
python 03_lcga_fit.py                        # -> results_lcga.json, traj_main_posterior.csv
python 05_mnlogit.py                         # -> results_mnlogit.json
python 06_onestep.py                         # -> results_onestep.json
python 07_sensitivity.py                     # -> results_main2.json
python 08_sens_cohorts.py                    # -> results_sens_cohorts.json
python 09_numbers.py
python 13_desc_env.py                        # both write / update numbers.json
python 14_interactions.py                    # -> results_inter.json

# 2. figures, tables and source data
python 10_figures.py all                     # -> figures/Figure1–5.pdf/.png
python 11_tables.py                          # -> tables/Tables_1-3.docx, source_data/*.xlsx
```

`12_fill_draft.py` is an internal helper that merges the numbers, figures and tables into the Chinese working manuscript; the manuscript template is not part of this repository and is not required to reproduce any result, table or figure.

**Verification performed.** Re-running `upstream/00–03` and `01_build_master.py` in this repository reproduces the analysed cohort exactly (1,910; 1,855 with scores; 487/439/929) and regenerates `master2011.csv` byte-for-byte (MD5 `76af2cbf00641d3aaf1cef31f9511d5f`). Figure 5 and all downstream statistics draw on `results_inter.json`, `results_main2.json` and `results_sens_cohorts.json` so that the interaction and main models use the same covariate set (no anxiety proxy) and analytic sample (n = 1,852).

## 6. Methods notes and known limitations

- **Trajectory model.** Three-class linear LCGA with class-invariant residual variance, FIML for item non-response (all 1,910 retained), 80 random starts for K = 1–5. The EM algorithm and cluster-robust covariance are implemented in `upstream/lcga_core.py` (no Mplus licence available).
- **LMR-LRT and BLRT were not computed** and are reported as NA in Table 2. Both require Mplus re-estimation before submission; a bootstrap implementation was attempted and discarded as unreliable.
- **Classification error.** The primary multinomial models use modal class assignment. Two alternative estimators are reported: a one-step joint model with covariates in the class-probability model, and a posterior-probability multiple-imputation estimator (30 random draws, Rubin's rules) that approximates BCH/three-step correction.
- **Sleep-aid sensitivity (S9)** could not be estimated because the 2011 questionnaire did not ask about sleep-aid use for the full cohort (only 87 respondents were asked and none reported use).
- **Expression of the exposure.** The environmental score was measured at baseline only; it is a proxy for long-term cumulative household conditions and cannot capture moves or renovations. The continuous-score association reaches significance while the categorical contrast does not; this is interpreted as a power/functional-form issue, not as evidence of a protective effect.
- **Upstream scripts** in `upstream/` are the team's shared cohort/environment construction code (lightly path-parameterised for this repository); the variable-specific construction of the diagnostic cut-offs is documented in the manuscript Methods.

## 7. Licence and contact

Code and aggregate outputs in this repository are released under the MIT Licence (see `LICENSE`). CHARLS data remain subject to the CHARLS data use agreement and are not covered by this licence.

Correspondence: Li Chen, School of Psychology, Northwest Normal University; Gansu Key Laboratory of Behavioural and Mental Health; Mental Health Education and Service Center, Lanzhou, China.
