from pathlib import Path
import json
import math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
params = json.loads((ROOT / "reports" / "model_params.json").read_text())
p, rho = params["p"], params["rho"]
n, target = params["batch_size"], params["target_yield"]
needed = math.ceil(target * n - 1e-9)
runs = 200_000
rng = np.random.default_rng(42)

rows = []
for name, cut in [("Baseline", 0.0), ("10% fewer failures", 0.10),
                  ("25% fewer failures", 0.25)]:
    new_p = 1 - (1 - p) * (1 - cut)
    probs = new_p
    if rho > 0:
        s = 1 / rho - 1
        probs = rng.beta(new_p * s, (1 - new_p) * s, runs)
    passes = rng.binomial(n, probs, runs)
    rows.append({"scenario": name, "unit_pass_rate": round(new_p, 4),
                 "chance_of_target": round((passes >= needed).mean(), 3)})

table = pd.DataFrame(rows)
table.to_csv(ROOT / "reports" / "scenarios.csv", index=False)
print(f"Target: at least {needed} of {n} units pass")
print(table.to_string(index=False))

