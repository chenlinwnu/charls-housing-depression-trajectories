# -*- coding: utf-8 -*-
"""Single source of truth: assemble every number used in the text, tables and figures."""
import os
import json
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))


def fmt_p(p):
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "—"
    if p < 0.001:
        return "<0.001"
    return ("%.3f" % p)


def table1():
    d = pd.read_csv(os.path.join(HERE, "master2011.csv"),
                    dtype={"ID": str, "householdID": str, "communityID": str})
    d = d[(d.cohort_main == 1) & d.env_level.notna()].copy()
    g = ["差", "中", "好"]
    out = {"n": {k: int((d.env_level == k).sum()) for k in g}, "rows": []}

    def cat_row(label, mask, name=None):
        row = {"label": label, "type": "cat", "cells": {}, "p": None}
        tab = []
        for k in g:
            s = d[d.env_level == k]
            m = mask(s)
            nn = int(m.notna().sum())
            ev = int((m == 1).sum())
            row["cells"][k] = "%d (%.1f)" % (ev, 100.0 * ev / nn) if name is None else name
            tab.append((ev, nn - ev))
        chi2, p, _, _ = stats.chi2_contingency(np.array(tab))
        row["p"] = float(p)
        return row

    def cont_row(label, var):
        row = {"label": label, "type": "cont", "cells": {}, "p": None, "p_kw": None}
        vals = []
        for k in g:
            s = d.loc[d.env_level == k, var].dropna().astype(float)
            row["cells"][k] = "%.1f ± %.1f" % (s.mean(), s.std(ddof=1))
            vals.append(s.to_numpy())
        f, p = stats.f_oneway(*vals)
        h, pk = stats.kruskal(*vals)
        row["p"] = float(p)
        row["p_kw"] = float(pk)
        return row

    out["rows"].append(cont_row("Age, years", "age2011"))
    out["rows"].append(cat_row("Female sex", lambda s: s["female"]))
    edu = lambda s: np.where(s["edu_high"] == 1, 2, np.where(s["edu_jun"] == 1, 1, 0))
    # education: three levels with one chi-square
    row = {"label": "Education", "type": "cat3", "cells": {}, "p": None}
    tab = []
    for k in g:
        s = d[d.env_level == k]
        e = edu(s)
        tab.append([int((e == 0).sum()), int((e == 1).sum()), int((e == 2).sum())])
        row["cells"][k] = ["%d (%.1f)" % (int((e == 0).sum()), 100 * (e == 0).mean()),
                           "%d (%.1f)" % (int((e == 1).sum()), 100 * (e == 1).mean()),
                           "%d (%.1f)" % (int((e == 2).sum()), 100 * (e == 2).mean())]
    chi2, p, _, _ = stats.chi2_contingency(np.array(tab))
    row["p"] = float(p)
    out["rows"].append(row)
    out["rows"].append(cat_row("Married/partnered", lambda s: s["married"]))
    out["rows"].append(cont_row("Chronic diseases, n", "n_chronic"))
    out["rows"].append(cat_row("Current smoking", lambda s: s["smoke"]))
    out["rows"].append(cat_row("Alcohol use, past year", lambda s: s["drink"]))
    out["rows"].append(cat_row("Urban community", lambda s: s["urban"]))
    out["rows"].append(cont_row("Baseline CES-D-10 score", "cesd11"))
    out["rows"].append(cont_row("Sleep duration, h", "sleep_h"))
    return out


def main():
    nums = {"table1": table1()}
    t1 = nums["table1"]
    print("Table 1 n:", t1["n"])
    for r in t1["rows"]:
        if r["type"] == "cat3":
            print("%-26s %s p=%s" % (r["label"], {k: v for k, v in r["cells"].items()}, fmt_p(r["p"])))
        else:
            print("%-26s %s p=%s" % (r["label"], r["cells"], fmt_p(r["p"])))

    for f in ["results_cross.json", "results_lcga.json", "results_mnlogit.json",
              "results_main2.json", "results_onestep.json", "results_sens_cohorts.json"]:
        p = os.path.join(HERE, f)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                nums[f.replace(".json", "")] = json.load(fh)
            print("loaded", f)
    with open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8") as f:
        json.dump(nums, f, ensure_ascii=False, indent=2)
    print("saved numbers.json")


if __name__ == "__main__":
    main()
