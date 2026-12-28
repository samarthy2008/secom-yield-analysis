from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# Load
X = pd.read_csv(RAW / "secom.data", sep=r"\s+", header=None)
X.columns = [f"sensor_{i:03d}" for i in range(1, X.shape[1] + 1)]
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None,
                names=["label", "timestamp"])
y["timestamp"] = pd.to_datetime(y["timestamp"], format="%d/%m/%Y %H:%M:%S")

# Join by row order and add a unit ID
df = pd.concat([y, X], axis=1)
df.insert(0, "unit_id", range(1, len(df) + 1))
df.to_csv(ROOT / "data" / "processed" / "secom_joined.csv", index=False)

# Profile the sensors
missing = X.isna().mean().sort_values(ascending=False)
constant = [c for c in X.columns if X[c].nunique() <= 1]
missing.rename("missing_share").to_csv(
    ROOT / "reports" / "missing_by_sensor.csv", index_label="sensor")

# Write the log
log = f"""# Data-quality log v1

- Units: {len(df)}
- Sensor columns: {X.shape[1]}
- Date range: {y['timestamp'].min()} to {y['timestamp'].max()}
- Passes: {(y['label'] == -1).sum()}
- Fails: {(y['label'] == 1).sum()}
- Repeated timestamps: {y['timestamp'].duplicated().sum()}
- Missing cells overall: {X.isna().mean().mean():.1%}
- Sensors with any missing values: {(missing > 0).sum()}
- Sensors more than 50% missing: {(missing > 0.5).sum()}
- Constant sensors: {len(constant)}

## Notes
"""
(ROOT / "reports" / "data_quality_log.md").write_text(log)
print(log)
print("Most missing:")
print(missing.head(10))