# Data dictionary

Individual-level files are **not** included in this repository. This document defines every variable in:

| File | Level | Rows | Produced by |
|---|---|---|---|
| `master2011.csv` | respondent (baseline 2011) | 17,596 | `01_build_master.py` |
| `upstream/cohort_with_env.csv` | respondent | 17,596 | `upstream/01_build_env_score.py` |
| `upstream/cohort_cesd9.csv` | respondent | 17,596 | `upstream/03_build_cohort_cesd9.py` |
| `traj_main_posterior.csv` | high-risk cohort member | 1,910 | `03_lcga_fit.py` |
| `sens_S1_cut12_posterior.csv`, `sens_S2_c9_10_posterior.csv`, `sens_S3_c9_9_posterior.csv` | re-screened cohort members | 2,379 / 2,378 / 2,120 | `08_sens_cohorts.py` |

Read identifier columns explicitly as strings, e.g.
`pd.read_csv("master2011.csv", dtype={"ID": str, "householdID": str, "communityID": str})`.
The key `k = ID[0:9] + ID[-2:]` harmonises the 11-digit 2011 identifier with the 12-digit identifiers used in 2013/2015 (the extra digit position is a check digit and cannot be inferred by zero-padding).

## `master2011.csv` (55 columns)

### Identifiers

| Column | Definition |
|---|---|
| `ID` | CHARLS respondent identifier (2011 wave; 11 digits) |
| `k` | Unified person key across waves (`ID[0:9] + ID[-2:]`) |
| `householdID` | Household identifier (2011; first 9 characters of the 2013+ household key) |
| `communityID` | PSU / community identifier (7 digits: 6-digit county code + 1-digit community sequence) |

### Sleep (2011)

| Column | Definition |
|---|---|
| `sleep_raw` | `da049`, self-reported hours of sleep per night, as recorded |
| `sleep_h` | `sleep_raw` set to missing if outside (0, 14] h |
| `da050` | Nap duration (min); not analysed (unit inconsistency) |
| `sleep_cat` | `短睡(<6h)` / `参照(6-9h)` / `长睡(>9h)` |
| `sleep_short` | **Primary exposure for cohort definition**: 1 if <6 h, 0 if 6–9 h, missing if >9 h |
| `sleep_ushape` | Sensitivity: 1 if <6 h or >9 h |
| `sleep_short_le6` | Sensitivity: 1 if ≤6 h |

### Depressive symptoms (CES-D-10)

| Column | Definition |
|---|---|
| `cesd11`, `cesd13`, `cesd15` | CES-D-10 score (0–30) at 2011, 2013, 2015; all 10 items required; `dc013` and `dc016` reverse-scored (5 − x); raw 1–4 sum minus 10 |
| `dep11`, `dep13`, `dep15` | `cesd?? >= 10` (1 = above screening threshold, 0 = below, missing if score missing) |

### Cohort flags

| Column | Definition |
|---|---|
| `cohort_main` | **1** if `sleep_short == 1` and `cesd11 < 10` (n = 1,910) |
| `cohort_le6` | 1 if `sleep_short_le6 == 1` and `cesd11 < 10` (sensitivity only) |
| `cohort_ushape` | 1 if `sleep_ushape == 1` and `cesd11 < 10` (sensitivity only) |

### Interview metadata

| Column | Definition |
|---|---|
| `da001`, `da002`, `da003` | Interview timing item set from the 2011 health module (not used in models) |
| `proxy` | Proxy-interview indicator (not used in models) |

### Household residential environment (2011)

| Column | Definition |
|---|---|
| `fuel`, `water`, `struct` | 0–1 component scores: clean cooking fuel; tap water on premises; building structural soundness |
| `therm` | 0–1 indoor temperature perception score; **not** used in the main score |
| `n_comp` | Number of available components among fuel/water/struct/therm |
| `env_score` | **Main exposure**: `100 × mean(fuel, water, struct)`; missing unless all three available; range 0–100 |
| `env_score4` | Sensitivity score including `therm` (requires ≥3 of 4 components); not used in the manuscript |
| `env_level` | `差` (≤33.33), `中` (33.34–66.66), `好` (≥66.67) |
| `therm_i026` | Raw indoor temperature perception item (`i026`); used only in sensitivity analysis S4b |

### Demographics (2011)

| Column | Definition |
|---|---|
| `age2011` | `2011 − ba002_1` (birth year), years |
| `female` | 1 = female, 0 = male (`rgender == 2`) |
| `edu_cat` | `primary` (primary school or below), `junior` (junior high), `highplus` (high school or above) |
| `edu_jun`, `edu_high` | Indicators for junior high / high school or above, reference = primary or below |
| `married` | 1 = married or partnered (`be001` in 1, 2) |

### Health behaviours and comorbidity (2011)

| Column | Definition |
|---|---|
| `smoke` | 1 = current smoker (`da059 == 1`) |
| `drink` | 1 = drank alcohol in the past year (`da067 == 1`) |
| `n_chronic` | Count of 14 self-reported chronic conditions (`da007_*`), missing only if all 14 missing |
| `anx_dc014` | CES-D item `dc014` ("I felt fearful") coded 0–3, used as an anxiety proxy in the anxiety-adjusted specification only |
| `sleep_pill` | Sleep-aid use item `da020s3` (0 for all 17,596 respondents in 2011 because the item was asked of only 87 people; sensitivity S9 not estimable) |

### Geography, urbanicity and air pollution

| Column | Definition |
|---|---|
| `city`, `province` | Prefecture-level city / province of the PSU (GB18030-decoded) |
| `urban` | 1 = urban community (`urban_nbs` from the PSU file) |
| `areatype` | PSU area type code |
| `pm2011`, `pm2013`, `pm2015` | City-level PM2.5 concentration matched by city; 2011 value used in sensitivity S4a only (external gridded data) |

### Derived analysis variables

| Column | Definition |
|---|---|
| `env10` | `env_score / 10` (OR reported per 10 points) |
| `env_mid`, `env_good` | Indicators for middle / good stratum; reference = poor |
| `env_trend` | Ordinal stratum code: poor 0, middle 1, good 2 (missing if score missing) |

## `traj_main_posterior.csv` (1,910 rows)

| Column | Definition |
|---|---|
| `ID`, `householdID` | Identifiers |
| `cesd11`, `cesd13`, `cesd15` | Observed CES-D-10 scores |
| `env_level`, `env_score` | Baseline exposure |
| `traj_class` | Modal class assignment (K = 4 free-proportion model: 1 = moderate-decreasing [reference], 2 = very-low slowly decreasing, 3 = high-rising, 4 = high-steep rising [primary contrast]) |
| `traj_prob` | Maximum posterior probability |
| `p1`, `p2`, `p3`, `p4` | Posterior class probabilities (sum to 1; used for posterior-draw imputation and entropy/AvePP calculations) |

## `sens_S*_posterior.csv`

Same structure as `traj_main_posterior.csv` for the three re-screened cohorts (S1: 10-item ≥12; S2: 9-item ≥10; S3: 9-item ≥9), each with its own refitted K = 4 free-proportion LCGA.

## Aggregate outputs

| File | Content |
|---|---|
| `results_cross.json` | Cross-sectional logistic models (sleep and depression outcomes, Models 1–3, stratum dummies, trend, continuous, interaction) |
| `results_lcga.json` | Fit statistics K = 1–5 (VLMR/adjusted LMR/BLRT from Mplus 8.3, Python cross-check), K = 4 parameters with cluster-robust SEs, observed means, threshold crossing, cross-tabulation of class by environmental stratum |
| `results_mnlogit.json` | Two-step multinomial models including the anxiety-proxy specification and earlier interaction estimates (superseded by `results_inter.json`) |
| `results_onestep.json` | One-step joint K = 4 LCGA + covariate models with free class intercepts (categorical, trend, continuous) |
| `results_main2.json` | Main multinomial ladder (no anxiety proxy), sensitivity analyses S4–S8, posterior-draw imputation, continuous CES-D-15 endpoint, PCA-reweighted score, S9 feasibility |
| `results_sens_cohorts.json` | Re-screened cohorts S1–S3: refitted K = 4 free-proportion LCGA (convergence, hits, min share) and adjusted multinomial models for all class contrasts |
| `results_inter.json` | Exploratory interactions and sex-stratified continuous models under the main covariate set (n = 1,852) |
| `numbers.json` | Assembled numbers used in the manuscript: Table 1 cells, results objects, descriptive CES-D-10 means by stratum (`desc_env_1855`) |
