# -*- coding: utf-8 -*-
"""Build the 2011 cross-sectional master dataset (all respondents) for the NC draft."""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
# CHARLS raw Stata files (2011/, 2013/, 2015/); override with CHARLS_RAW_DIR
RAW = os.environ.get("CHARLS_RAW_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "数据")))
# Team-shared data folder holding demographic_background.dta, PSU.dta and city_pm25_panel.csv
LQ = os.environ.get("LIAOQI_DATA_DIR", os.path.normpath(os.path.join(HERE, "..", "..", "..", "2-廖琪", "数据")))
# Intermediate cohort / environmental-score files produced by upstream/
UPSTREAM = os.environ.get("NC_UPSTREAM_OUT", os.path.join(HERE, "upstream"))
OUT = HERE


def unify_key(s):
    s = s.astype("string")
    return s.str.slice(0, 9) + s.str.slice(-2)


def read_dta(path, cols=None):
    return pd.read_stata(path, convert_categoricals=False, columns=cols)


def main():
    # 1) exposure / sleep / CES-D from existing cohort_with_env (all 17,596)
    c = pd.read_csv(os.path.join(UPSTREAM, "cohort_with_env.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    c["k"] = unify_key(c["ID"])
    c["communityID"] = c["communityID"].astype(str).str.zfill(7)
    c["householdID"] = c["householdID"].astype(str).str.zfill(9)

    # 2) demographics 2011
    dm = read_dta(os.path.join(LQ, "2011", "demographic_background.dta"))
    dm["k"] = unify_key(dm["ID"])
    dm["age2011"] = 2011 - dm["ba002_1"]
    dm["female"] = np.where(dm["rgender"].eq(2), 1.0,
                            np.where(dm["rgender"].eq(1), 0.0, np.nan))
    dm["edu_cat"] = np.select(
        [dm["bd001"].isin([1, 2, 3, 4]), dm["bd001"].eq(5),
         dm["bd001"].isin([6, 7, 8, 9, 10])],
        ["primary", "junior", "highplus"], default=None)
    dm["married"] = np.where(dm["be001"].isin([1, 2]), 1.0,
                             np.where(dm["be001"].notna(), 0.0, np.nan))
    dm = dm[["k", "age2011", "female", "edu_cat", "married"]].drop_duplicates("k")

    # 3) health variables 2011 (smoke, drink, chronic, anxiety proxy, sleep pills)
    hs = read_dta(os.path.join(RAW, "2011", "health_status_and_functioning.dta"))
    hs["k"] = unify_key(hs["ID"])
    ch = ["da007_%d_" % i for i in range(1, 15) if ("da007_%d_" % i) in hs.columns]
    hs["n_chronic"] = (hs[ch] == 1).sum(axis=1, min_count=1).astype(float)
    hs.loc[hs[ch].isna().all(axis=1), "n_chronic"] = np.nan
    hs["smoke"] = np.where(hs["da059"].eq(1), 1.0, np.where(hs["da059"].eq(2), 0.0, np.nan))
    hs["drink"] = np.where(hs["da067"].eq(1), 1.0,
                           np.where(hs["da067"].isin([2, 3]), 0.0, np.nan))
    hs["anx_dc014"] = pd.to_numeric(hs["dc014"], errors="coerce").where(lambda x: x.between(0, 3))
    # sleeping pills for emotional/psychiatric problems (da020s3); few respondents were asked
    if "da020s3" in hs.columns:
        hs["sleep_pill"] = np.where(hs["da020s3"].eq(1), 1.0, 0.0)
    else:
        hs["sleep_pill"] = np.nan
    hs = hs[["k", "smoke", "drink", "n_chronic", "anx_dc014", "sleep_pill"]].drop_duplicates("k")

    # 4) PSU geography / urban / city, plus PM2.5
    psu = read_dta(os.path.join(LQ, "2011", "PSU.dta"))
    psu["communityID"] = psu["communityID"].astype(str).str.zfill(7)

    def fix_gbk(s):
        return s.astype(str).map(lambda v: v.encode("latin1", "ignore").decode("gb18030", "ignore"))

    psu["city"] = fix_gbk(psu["city"]).str.strip()
    psu["province"] = fix_gbk(psu["province"]).str.strip()
    psu["urban"] = pd.to_numeric(psu["urban_nbs"], errors="coerce")
    psu = psu[["communityID", "city", "province", "urban", "areatype"]].drop_duplicates("communityID")

    pm = pd.read_csv(os.path.join(LQ, "派生", "city_pm25_panel.csv"))
    pm = pm[["city", "pm2011", "pm2013", "pm2015"]]

    # 5) indoor temperature (i026) from household env file
    env = pd.read_csv(os.path.join(UPSTREAM, "env_score_2011_household.csv"),
                      encoding="utf-8-sig", dtype={"householdID": str})
    env["householdID"] = env["householdID"].astype(str).str.zfill(9)
    env["therm_i026"] = pd.to_numeric(env.get("i026"), errors="coerce")
    env = env[["householdID", "therm_i026"]].drop_duplicates("householdID")

    d = (c.merge(dm, on="k", how="left")
           .merge(hs, on="k", how="left")
           .merge(psu, on="communityID", how="left")
           .merge(pm, on="city", how="left")
           .merge(env, on="householdID", how="left"))

    d["env10"] = d["env_score"] / 10.0
    d["env_mid"] = np.where(d["env_level"] == "中", 1.0, 0.0)
    d["env_good"] = np.where(d["env_level"] == "好", 1.0, 0.0)
    d.loc[d["env_level"].isna(), ["env_mid", "env_good"]] = np.nan
    d["env_trend"] = np.where(d["env_level"] == "中", 1.0,
                              np.where(d["env_level"] == "好", 2.0, 0.0))
    d.loc[d["env_level"].isna(), "env_trend"] = np.nan
    d["edu_jun"] = np.where(d["edu_cat"] == "junior", 1.0, 0.0)
    d["edu_high"] = np.where(d["edu_cat"] == "highplus", 1.0, 0.0)
    d.loc[d["edu_cat"].isna(), ["edu_jun", "edu_high"]] = np.nan
    d["dep11"] = np.where(d["cesd11"].notna(), (d["cesd11"] >= 10).astype(float), np.nan)

    d.to_csv(os.path.join(OUT, "master2011.csv"), index=False, encoding="utf-8-sig")
    print("rows", len(d), "unique k", d.k.nunique())
    print("env non-missing", int(d.env_score.notna().sum()), "env_level:", d.env_level.value_counts(dropna=False).to_dict())
    print("sleep_h valid", int(d.sleep_h.notna().sum()), "short", int(d.sleep_short.sum()))
    print("cesd11", int(d.cesd11.notna().sum()))
    print("age missing", int(d.age2011.isna().sum()), "female", int(d.female.isna().sum()),
          "edu", int(d.edu_cat.isna().sum()), "married", int(d.married.isna().sum()),
          "urban", int(d.urban.isna().sum()), "smoke", int(d.smoke.isna().sum()),
          "drink", int(d.drink.isna().sum()), "chronic", int(d.n_chronic.isna().sum()))
    print("city matched", int(d.city.notna().sum()), "pm2011", int(d.pm2011.notna().sum()),
          "therm", int(d.therm_i026.notna().sum()))
    print("cohort_main", int(d.cohort_main.sum()), "cohort env", int(d.loc[d.cohort_main == 1, "env_score"].notna().sum()))
    # sample counts for cross-sectional models
    cov = ["age2011", "female", "edu_jun", "edu_high", "married", "urban"]
    s1 = d[d.sleep_h.notna() & d.env_score.notna()].dropna(subset=cov + ["smoke", "drink", "n_chronic"])
    s2 = d[d.cesd11.notna() & d.env_score.notna()].dropna(subset=cov + ["smoke", "drink", "n_chronic", "sleep_short"])
    print("cross-sec short-sleep N (env+cov):", len(s1), " depression N:", len(s2))
    print("sleep pill counts (all):", d.sleep_pill.value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    main()
