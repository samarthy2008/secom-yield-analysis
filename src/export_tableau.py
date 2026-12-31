from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUT = REPORTS / "tableau"
OUT.mkdir(exist_ok=True)

p = pd.read_csv(REPORTS / "p_chart_data.csv")
p = p.rename(columns={"yld": "yield", "lcl": "lower_limit",
                      "ucl": "upper_limit"})
p["average"] = (p["yield"] * p["units"]).sum() / p["units"].sum()
p.to_csv(OUT / "weekly.csv", index=False)

s = pd.read_csv(REPORTS / "sensor_tests.csv")
s[s["significant"]].to_csv(OUT / "sensors.csv", index=False)

m = pd.read_csv(REPORTS / "missing_by_sensor.csv")
m.nlargest(20, "missing_share").to_csv(OUT / "missing.csv", index=False)
print("Exported 3 files to reports/tableau")
