from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
params_file = ROOT / "reports" / "model_params.json"
params = json.loads(params_file.read_text())
weeks = pd.read_csv(ROOT / "reports" / "weekly_yield_ci.csv")
train = weeks[weeks["week_start"] < params["check_start"]]
check = weeks[weeks["week_start"] >= params["check_start"]].copy()

rng = np.random.default_rng(42)
p, runs = params["p"], 100_000

# Use beta-binomial only if weeks vary clearly more than binomial predicts
rho = 0.0
if params["dispersion"] > 1.5:
    rho = min((params["dispersion"] - 1) / (train["units"].mean() - 1), 0.5)

def simulate(units):
    probs = p
    if rho > 0:
        s = 1 / rho - 1
        probs = rng.beta(p * s, (1 - p) * s, runs)
    return rng.binomial(units, probs, runs) / units

ranges = [np.percentile(simulate(n), [2.5, 50, 97.5]) for n in check["units"]]
check[["sim_low", "sim_mid", "sim_high"]] = ranges
check["inside"] = check["yield"].between(check["sim_low"], check["sim_high"])
check.to_csv(ROOT / "reports" / "simulation_check.csv", index=False)

x = range(len(check))
plt.figure(figsize=(10, 4))
plt.fill_between(x, check["sim_low"], check["sim_high"], alpha=0.3,
                 label="Simulated 95% range")
plt.plot(x, check["sim_mid"], "--", label="Simulated median")
plt.plot(x, check["yield"], "ko-", label="Observed")
plt.xticks(x, check["week_start"], rotation=45)
plt.title("Simulated vs observed weekly yield")
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "reports" / "simulation_check.png", dpi=150)
plt.close()

params["rho"] = float(rho)
params_file.write_text(json.dumps(params, indent=2))

print("Model:", "beta-binomial" if rho > 0 else "binomial")
print(check[["week_start", "units", "yield", "sim_low", "sim_high", "inside"]]
      .round(3).to_string(index=False))
print(f"Weeks inside range: {check['inside'].sum()} of {len(check)}")
