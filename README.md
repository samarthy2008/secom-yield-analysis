# Semiconductor Yield Monitoring: From Raw Sensor Data to a Process-Control Dashboard

[View the Tableau dashboard](https://public.tableau.com/app/profile/samarth.yadav7107/viz/SECOMYieldMonitoring/SECOMSemiconductorYieldMonitoring2008)

![Dashboard](reports/dashboard.png)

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
Overall yield was 93.4%.

- Jul-Aug: 89.5%
- Oct: 93.9%
- Sep: 97.1%

Chi-squared = 28.60, df = 2, p = 0.0000. Yield differed between periods more than chance would easily explain.

| week_start | units | passes | yield | ci_low | ci_high |
|---|---|---|---|---|---|
| 2008-07-14 | 13 | 10 | 76.9% | 49.7% | 91.8% |
| 2008-07-21 | 21 | 19 | 90.5% | 71.1% | 97.3% |
| 2008-07-28 | 48 | 38 | 79.2% | 65.7% | 88.3% |
| 2008-08-04 | 108 | 94 | 87.0% | 79.4% | 92.1% |
| 2008-08-11 | 51 | 44 | 86.3% | 74.3% | 93.2% |
| 2008-08-18 | 208 | 186 | 89.4% | 84.5% | 92.9% |
| 2008-08-25 | 169 | 162 | 95.9% | 91.7% | 98.0% |
| 2008-09-01 | 133 | 131 | 98.5% | 94.7% | 99.6% |
| 2008-09-08 | 95 | 91 | 95.8% | 89.7% | 98.4% |
| 2008-09-15 | 154 | 149 | 96.8% | 92.6% | 98.6% |
| 2008-09-22 | 166 | 162 | 97.6% | 94.0% | 99.1% |
| 2008-09-29 | 169 | 154 | 91.1% | 85.9% | 94.5% |
| 2008-10-06 | 138 | 130 | 94.2% | 89.0% | 97.0% |
| 2008-10-13 | 94 | 93 | 98.9% | 94.2% | 99.8% |

![p-chart](reports/p_chart.png)

![Pivot table](reports/pivot_table.png)

## Sensors
22 of 446 tested sensors were associated with failure (79 before correction). Top 10:

| sensor | cohens_d | p_adjusted |
|---|---|---|
| sensor_130 | 0.42 | 3e-05 |
| sensor_060 | 0.63 | 5.9e-05 |
| sensor_104 | 0.61 | 9e-05 |
| sensor_029 | -0.43 | 0.0021 |
| sensor_317 | -0.36 | 0.0064 |
| sensor_126 | -0.34 | 0.0064 |
| sensor_131 | 0.31 | 0.0086 |
| sensor_113 | 0.15 | 0.011 |
| sensor_123 | -0.31 | 0.011 |
| sensor_574 | -0.21 | 0.011 |

![Sensor 130](reports/control_sensor_130.png)

![Sensor 060](reports/control_sensor_060.png)

![Sensor 104](reports/control_sensor_104.png)

## Simulation
5 of 5 held-back weeks fell inside the simulated 95% range.
Target: at least 95 of 100 units pass (assumed). Improvements are hypothetical.

![Simulation check](reports/simulation_check.png)

| scenario | unit_pass_rate | chance_of_target |
|---|---|---|
| Baseline | 91.6% | 36.7% |
| 10% fewer failures | 92.5% | 42.9% |
| 25% fewer failures | 93.7% | 53.2% |

## How to run
Unzip the [SECOM data](https://archive.ics.uci.edu/static/public/179/secom.zip) into `data/raw`, then run
`pip install -r requirements.txt` and, from `src`: etl.py, yield_report.py,
sensor_tests.py, yield_tests.py, control_charts.py, estimate_model.py,
simulate.py, scenarios.py, export_tableau.py.

## Limitations
Old, anonymized data for single units, not wafer lots. Associations are not causes.
The model assumes a stable pass probability within its stated setup.
