from pathlib import Path
import json
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]
CHECK_START = "2008-09-15"   # this week onward is held back
BATCH_SIZE = 100             # units per batch (assumed)
TARGET_YIELD = 0.95          # batch target (assumed)

weeks = pd.read_csv(ROOT / "reports" / "weekly_yield_ci.csv")
train = weeks[weeks["week_start"] < CHECK_START]
check = weeks[weeks["week_start"] >= CHECK_START]

passes, units = int(train["passes"].sum()), int(train["units"].sum())
p = passes / units
low, high = proportion_confint(passes, units, method="wilson")

# Do weeks vary more than a single pass probability predicts? (about 1 = no)
expected = train["units"] * p
dispersion = (((train["passes"] - expected) ** 2 /
               (expected * (1 - p))).sum() / (len(train) - 1))

params = {"check_start": CHECK_START, "p": p, "p_low": float(low),
          "p_high": float(high), "batch_size": BATCH_SIZE,
          "target_yield": TARGET_YIELD, "dispersion": float(dispersion)}
(ROOT / "reports" / "model_params.json").write_text(json.dumps(params, indent=2))

notes = f"""# Yield model assumptions

- Estimation weeks: {len(train)} ({units} units). Check weeks: {len(check)} ({check['units'].sum()} units).
- Pass probability: {p:.3f} (95% interval {low:.3f} to {high:.3f}).
- Weekly dispersion: {dispersion:.2f} (about 1 matches a binomial model).
- Batch size: {BATCH_SIZE} units. Target: at least {TARGET_YIELD:.0%} yield.
- Each unit passes independently with the same probability.
- Batch size and target are hypothetical, not from the manufacturer.
"""
(ROOT / "reports" / "model_assumptions.md").write_text(notes)
print(notes)
