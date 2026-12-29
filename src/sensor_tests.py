from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "secom_clean.csv")
sensors = [c for c in df.columns if c.startswith("sensor_")]

rows = []
for s in sensors:
    passed = df.loc[df["label"] == -1, s].dropna()
    failed = df.loc[df["label"] == 1, s].dropna()
    if len(passed) < 2 or len(failed) < 2 or df[s].nunique() < 2:
        continue
    p = ttest_ind(failed, passed, equal_var=False).pvalue
    if np.isnan(p):
        continue
    pooled = np.sqrt(((len(failed) - 1) * failed.var() +
                      (len(passed) - 1) * passed.var()) /
                     (len(failed) + len(passed) - 2))
    rows.append({"sensor": s,
                 "n_pass": len(passed), "n_fail": len(failed),
                 "mean_pass": passed.mean(), "mean_fail": failed.mean(),
                 "cohens_d": (failed.mean() - passed.mean()) / pooled,
                 "p_value": p})

res = pd.DataFrame(rows)
res["p_adjusted"] = multipletests(res["p_value"], method="fdr_bh")[1]
res["significant"] = res["p_adjusted"] < 0.05
res = res.sort_values("p_adjusted")
res.to_csv(ROOT / "reports" / "sensor_tests.csv", index=False)

print("Sensors tested:", len(res))
print("Raw p < 0.05:", (res["p_value"] < 0.05).sum())
print("Significant after correction:", res["significant"].sum())
print(res[["sensor", "cohens_d", "p_value", "p_adjusted"]]
      .head(10).to_string(index=False))
