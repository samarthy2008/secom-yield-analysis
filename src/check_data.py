from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

X = pd.read_csv(RAW / "secom.data", sep=r"\s+", header=None)
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None,
                names=["label", "timestamp"])
y["timestamp"] = pd.to_datetime(y["timestamp"], format="%d/%m/%Y %H:%M:%S")

print("Features:", X.shape)
print("Labels:", y.shape)
print(y["label"].value_counts())
print("Dates:", y["timestamp"].min(), "to", y["timestamp"].max())

assert len(X) == len(y) == 1567, "Unexpected row count"
print("All checks passed")