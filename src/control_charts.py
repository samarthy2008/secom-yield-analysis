from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "secom_clean.csv",
                 parse_dates=["timestamp"]).sort_values("timestamp")

# p-chart: weekly yield with limits that depend on unit count
day = df["timestamp"].dt.normalize()
df["week"] = day - pd.to_timedelta(day.dt.dayofweek, unit="D")
df["passed"] = (df["label"] == -1).astype(int)
w = df.groupby("week")["passed"].agg(units="count", yld="mean")
center = df["passed"].mean()
sigma = np.sqrt(center * (1 - center) / w["units"])
w["lcl"] = (center - 3 * sigma).clip(lower=0)
w["ucl"] = (center + 3 * sigma).clip(upper=1)
w["out"] = (w["yld"] < w["lcl"]) | (w["yld"] > w["ucl"])

plt.figure(figsize=(10, 4))
plt.plot(w.index, w["yld"], marker="o", label="Weekly yield")
plt.plot(w.index, w["ucl"], "r--", label="3-sigma limits")
plt.plot(w.index, w["lcl"], "r--")
plt.axhline(center, color="gray", label="Average")
plt.scatter(w.index[w["out"]], w.loc[w["out"], "yld"], color="red", zorder=3)
plt.title("Weekly yield p-chart")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(ROOT / "reports" / "p_chart.png", dpi=150)
plt.close()
w.to_csv(ROOT / "reports" / "p_chart_data.csv")
print("Weeks outside limits:", w.index[w["out"]].strftime("%Y-%m-%d").tolist())

# Individuals charts for three sensors
for s in ["sensor_130", "sensor_060", "sensor_104"]:
    d = df[["timestamp", s]].dropna()
    mean = d[s].mean()
    spread = 2.66 * d[s].diff().abs().mean()
    lcl, ucl = mean - spread, mean + spread
    out = (d[s] < lcl) | (d[s] > ucl)

    plt.figure(figsize=(10, 4))
    plt.plot(d["timestamp"], d[s], linewidth=0.6)
    plt.scatter(d.loc[out, "timestamp"], d.loc[out, s], color="red", s=10)
    for level, style in [(mean, "k-"), (ucl, "r--"), (lcl, "r--")]:
        plt.plot(d["timestamp"], [level] * len(d), style, linewidth=1)
    plt.title(f"{s} individuals chart")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(ROOT / "reports" / f"control_{s}.png", dpi=150)
    plt.close()
    print(s, "points outside limits:", int(out.sum()), "of", len(d))
    