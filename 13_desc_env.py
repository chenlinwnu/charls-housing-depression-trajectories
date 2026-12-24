# -*- coding: utf-8 -*-
"""Descriptive three-wave CES-D-10 means and screen-positive proportions by baseline
environmental-quality stratum (n = 1,855 with score available)."""
import os
import json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, "master2011.csv"), dtype={"ID": str})
d = d[(d.cohort_main == 1) & d.env_level.notna()].copy()
out = {}
for g in ["差", "中", "好"]:
    s = d[d.env_level == g]
    out[g] = dict(
        n=int(len(s)),
        n13=int(s.cesd13.notna().sum()), n15=int(s.cesd15.notna().sum()),
        y11=float(s.cesd11.mean()),
        y13=float(s.cesd13.mean()), y15=float(s.cesd15.mean()),
        sd11=float(s.cesd11.std()), sd13=float(s.cesd13.std()), sd15=float(s.cesd15.std()),
        dep13=float((s.cesd13 >= 10).sum() / s.cesd13.notna().sum() * 100),
        dep15=float((s.cesd15 >= 10).sum() / s.cesd15.notna().sum() * 100),
    )
    print(g, out[g])

with open(os.path.join(HERE, "numbers.json"), encoding="utf-8") as f:
    nums = json.load(f)
nums["desc_env_1855"] = out
with open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8") as f:
    json.dump(nums, f, ensure_ascii=False, indent=2)
print("updated numbers.json")
