# -*- coding: utf-8 -*-
"""Write lcga_data.dat for the Mplus templates (free format, missing = -999).
Individual-level CHARLS-derived data: keep local, do not commit to the public repository."""
import os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, "input_y1910.csv"), encoding="utf-8-sig")
X = d[["cesd11", "cesd13", "cesd15"]].to_numpy(float)
X = X.copy()
X[pd.isna(X)] = -999.0
with open(os.path.join(HERE, "lcga_data.dat"), "w", encoding="ascii") as f:
    for row in X:
        f.write("%.4f %.4f %.4f\n" % tuple(row))
print("wrote lcga_data.dat", X.shape)
