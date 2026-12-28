from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MAX_MISSING = 0.5

df = pd.read_csv(ROOT / "data" / "processed" / "secom_joined.csv",
                 parse_dates=["timestamp"])
info = df[["unit_id", "label", "timestamp"]]
X = df.drop(columns=info.columns)

# Rules 1 and 2: drop mostly-missing and constant sensors
too_missing = X.columns[X.isna().mean() > MAX_MISSING]
constant = X.columns[X.nunique() <= 1]
clean = X.drop(columns=too_missing.union(constant))

# Rule 3: flag outliers (beyond 3 x IQR), but keep them
q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
iqr = q3 - q1
cols = iqr[iqr > 0].index
flags = (clean[cols].lt(q1[cols] - 3 * iqr[cols]) |
         clean[cols].gt(q3[cols] + 3 * iqr[cols]))
info = info.assign(outlier_sensors=flags.sum(axis=1))
result = pd.concat([info, clean], axis=1)

# Validation checks
assert len(result) == 1567, "Row count changed"
assert result["unit_id"].is_unique, "Duplicate unit IDs"
assert result["label"].isin([-1, 1]).all(), "Invalid label"
assert result["timestamp"].notna().all(), "Missing date"
assert clean.isna().mean().max() <= MAX_MISSING, "Null rate too high"

result.to_csv(ROOT / "data" / "processed" / "secom_clean.csv", index=False)

rules = f"""# Cleaning rules

1. Drop sensors more than {MAX_MISSING:.0%} missing: {len(too_missing)}
2. Drop constant sensors: {len(constant)}
3. Flag values beyond 3 x IQR as outliers; keep them.
4. Leave remaining missing values blank (no imputation).

- Sensors dropped in total: {X.shape[1] - clean.shape[1]}
- Sensors kept: {clean.shape[1]}
- Units with at least one outlier: {(info['outlier_sensors'] > 0).sum()}
- Sensors skipped by outlier rule (IQR = 0): {clean.shape[1] - len(cols)}

All validation checks passed.
"""
(ROOT / "reports" / "cleaning_rules.md").write_text(rules)
print(rules)
