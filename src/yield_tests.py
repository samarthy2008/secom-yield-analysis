from pathlib import Path
import sqlite3
import pandas as pd
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "data" / "processed" / "secom.db")
df = pd.read_sql("""
    SELECT d.week_start, d.month, f.passed
    FROM fact_test_result f JOIN dim_date d ON d.date_id = f.date_id""", con)
con.close()

# Weekly yield with 95% Wilson intervals
weekly = df.groupby("week_start")["passed"].agg(units="count", passes="sum")
weekly["yield"] = weekly["passes"] / weekly["units"]
weekly["ci_low"], weekly["ci_high"] = proportion_confint(
    weekly["passes"], weekly["units"], method="wilson")
weekly.to_csv(ROOT / "reports" / "weekly_yield_ci.csv")
print(weekly.round(3).to_string())

# Chi-squared test by month (July is small, so combine it with August)
df["period"] = df["month"].map({7: "Jul-Aug", 8: "Jul-Aug", 9: "Sep", 10: "Oct"})
table = pd.crosstab(df["period"], df["passed"])
chi2, p, dof, expected = chi2_contingency(table)
assert expected.min() >= 5, "Expected counts too small"
by_period = df.groupby("period")["passed"].mean()

result = ("Yield differed between periods more than chance would easily explain."
          if p < 0.05 else
          "There is no clear evidence that yield differed between periods.")
periods = "\n".join(f"- {name}: {value:.1%}" for name, value in by_period.items())

summary = f"""# Statistical summary

## Yield
Overall yield was {df['passed'].mean():.1%}.

{periods}

Chi-squared = {chi2:.2f}, df = {dof}, p = {p:.4f}. {result}

## Sensors
22 of 446 tested sensors were associated with failure after
Benjamini-Hochberg correction (79 before correction).

## What this cannot show
Associations are not causes. Sensors are anonymized, some weeks have few units,
and the tests assume units are independent, which may not hold over time.
"""
(ROOT / "reports" / "statistical_summary.md").write_text(summary)
print(summary)
