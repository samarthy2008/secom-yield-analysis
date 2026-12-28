from pathlib import Path
import runpy
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

# Extract and join
X = pd.read_csv(RAW / "secom.data", sep=r"\s+", header=None)
X.columns = [f"sensor_{i:03d}" for i in range(1, X.shape[1] + 1)]
y = pd.read_csv(RAW / "secom_labels.data", sep=r"\s+", header=None,
                names=["label", "timestamp"])
y["timestamp"] = pd.to_datetime(y["timestamp"], format="%d/%m/%Y %H:%M:%S")
joined = pd.concat([y, X], axis=1)
joined.insert(0, "unit_id", range(1, len(joined) + 1))
joined.to_csv(OUT / "secom_joined.csv", index=False)

# Clean and validate (reuses your day 3 script)
runpy.run_path(str(ROOT / "src" / "clean_data.py"))
df = pd.read_csv(OUT / "secom_clean.csv", parse_dates=["timestamp"])
sensors = [c for c in df.columns if c.startswith("sensor_")]

# Transform
day = df["timestamp"].dt.normalize()
df["date_id"] = day.dt.strftime("%Y%m%d").astype(int)

dim_date = pd.DataFrame({
    "date_id": df["date_id"],
    "date": day.dt.strftime("%Y-%m-%d"),
    "year": day.dt.year,
    "month": day.dt.month,
    "week_start": (day - pd.to_timedelta(day.dt.dayofweek, unit="D"))
                  .dt.strftime("%Y-%m-%d"),
}).drop_duplicates()

dim_sensor = pd.DataFrame({
    "sensor_id": [int(s.split("_")[1]) for s in sensors],
    "sensor_name": sensors,
    "missing_share": df[sensors].isna().mean().values,
})

results = df[["unit_id", "date_id", "label", "outlier_sensors"]].copy()
results["test_time"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
results["passed"] = (df["label"] == -1).astype(int)

long = df.melt(id_vars=["unit_id", "date_id"], value_vars=sensors,
               var_name="sensor_name", value_name="value")
long["sensor_id"] = long["sensor_name"].str.split("_").str[1].astype(int)
long = long.drop(columns="sensor_name")

# Load: rebuild from scratch so reruns never duplicate rows
db = OUT / "secom.db"
db.unlink(missing_ok=True)
con = sqlite3.connect(db)
con.execute("PRAGMA foreign_keys = ON")
con.executescript((ROOT / "sql" / "schema.sql").read_text())
tables = {"dim_date": dim_date, "dim_sensor": dim_sensor,
          "fact_test_result": results, "fact_measurement": long}
for name, table in tables.items():
    table.to_sql(name, con, if_exists="append", index=False)
con.commit()

for name, table in tables.items():
    count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    assert count == len(table), f"Row count mismatch in {name}"
    print(name, count)
con.close()
print("Database loaded")