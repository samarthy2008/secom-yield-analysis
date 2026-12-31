from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports"

def table(df):
    lines = ["| " + " | ".join(df.columns) + " |",
             "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |"
              for row in df.values.tolist()]
    return "\n".join(lines)

def image(title, name):
    return f"![{title}](reports/{name})\n" if (R / name).exists() else ""

weekly = pd.read_csv(R / "weekly_yield_ci.csv")
for c in ["yield", "ci_low", "ci_high"]:
    weekly[c] = weekly[c].map("{:.1%}".format)

sensors = pd.read_csv(R / "sensor_tests.csv").head(10)
sensors = sensors[["sensor", "cohens_d", "p_adjusted"]].copy()
sensors["cohens_d"] = sensors["cohens_d"].round(2)
sensors["p_adjusted"] = sensors["p_adjusted"].map("{:.2g}".format)

sim = pd.read_csv(R / "simulation_check.csv")
scen = pd.read_csv(R / "scenarios.csv")
for c in ["unit_pass_rate", "chance_of_target"]:
    scen[c] = scen[c].map("{:.1%}".format)

stats = (R / "statistical_summary.md").read_text()
stats = stats.split("## Yield")[1].split("## Sensors")[0].strip()

readme = f"""# Semiconductor Yield Monitoring: From Raw Sensor Data to a Process-Control Dashboard

[View the Tableau dashboard](https://public.tableau.com/app/profile/samarth.yadav7107/viz/SECOMYieldMonitoring/SECOMSemiconductorYieldMonitoring2008)

{image("Dashboard", "dashboard.png")}
## Questions
1. What is the overall yield, and how does it change week to week?
2. Which sensors differ between passing and failing units?
3. How likely is a batch to hit a target yield?

## Data
SECOM, McCann and Johnston (2008), UCI Machine Learning Repository,
https://doi.org/10.24432/C54305, CC BY 4.0.
1,567 units, 590 anonymized sensor columns, July to October 2008.

## Method
- Dropped 28 sensors over 50% missing and 116 constant sensors; flagged outliers.
- Loaded the data into a SQLite star schema with a Python ETL script.
- Welch t-tests with Benjamini-Hochberg correction, Wilson intervals, chi-squared test.
- Control charts and a Monte Carlo yield model.

## Data dictionary
| Table | Contents |
|---|---|
| dim_date | date_id, date, year, month, week_start |
| dim_sensor | sensor_id, sensor_name, missing_share |
| fact_test_result | one row per unit: date, time, label (-1 pass, 1 fail), passed, outlier_sensors |
| fact_measurement | one row per unit and sensor: date_id, value |

## Weekly yield
{stats}

{table(weekly)}

{image("p-chart", "p_chart.png")}
{image("Pivot table", "pivot_table.png")}
## Sensors
22 of 446 tested sensors were associated with failure (79 before correction). Top 10:

{table(sensors)}

{image("Sensor 130", "control_sensor_130.png")}
{image("Sensor 060", "control_sensor_060.png")}
{image("Sensor 104", "control_sensor_104.png")}
## Simulation
{int(sim["inside"].sum())} of {len(sim)} held-back weeks fell inside the simulated 95% range.
Target: at least 95 of 100 units pass (assumed). Improvements are hypothetical.

{image("Simulation check", "simulation_check.png")}
{table(scen)}

## How to run
Unzip the [SECOM data](https://archive.ics.uci.edu/static/public/179/secom.zip) into `data/raw`, then run
`pip install -r requirements.txt` and, from `src`: etl.py, yield_report.py,
sensor_tests.py, yield_tests.py, control_charts.py, estimate_model.py,
simulate.py, scenarios.py, export_tableau.py.

## Limitations
Old, anonymized data for single units, not wafer lots. Associations are not causes.
The model assumes a stable pass probability within its stated setup.
"""
(ROOT / "README.md").write_text(readme)
print("README built")
