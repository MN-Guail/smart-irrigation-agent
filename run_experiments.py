"""Runs every system on every scenario over many random seeds and saves the results.

Usage:
    python run_experiments.py              # 20 seeds (default)
    python run_experiments.py --seeds 50

Creates:
    results/all_runs.csv      one row per run
    results/summary.csv       averages per scenario and system
    results/*.png             charts for the report and poster
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from irrigation_sim.scenarios import SCENARIOS
from irrigation_sim.simulation import run, summarize

SYSTEMS = ["fixed", "trusting", "smart"]
COLORS = {"Fixed schedule": "#8A9BA1", "Sensor-trusting agent": "#E0892B", "Smart agent": "#1B8FBF"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--out", default="results")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rows = []
    for scenario in SCENARIOS.values():
        for system in SYSTEMS:
            for seed in range(args.seeds):
                records, alerts = run(scenario, system, seed)
                rows.append({"scenario": scenario.name, "system": records[0]["system"], "seed": seed,
                             "sensor_alerts": len(alerts), **summarize(records, scenario)})
    runs = pd.DataFrame(rows)
    runs.to_csv(os.path.join(args.out, "all_runs.csv"), index=False)

    metrics = ["water_used_mm", "needs_met_pct", "water_wasted_mm",
               "stressed_farm_days", "needs_met_during_problem_pct"]
    summary = runs.groupby(["scenario", "system"], sort=False)[metrics].mean().round(1).reset_index()
    summary.to_csv(os.path.join(args.out, "summary.csv"), index=False)

    pd.set_option("display.width", 160)
    print(f"\nAverages over {args.seeds} seeds:\n")
    print(summary.to_string(index=False))

    charts = [("needs_met_pct", "Farm needs met (%)", "needs_met.png"),
              ("water_used_mm", "Total water used (mm)", "water_used.png"),
              ("water_wasted_mm", "Water wasted (mm)", "water_wasted.png"),
              ("needs_met_during_problem_pct", "Needs met during the problem (%)", "response_to_change.png")]
    for col, label, fname in charts:
        table = summary.pivot(index="scenario", columns="system", values=col)
        table = table.reindex([s.name for s in SCENARIOS.values()]).dropna(how="all")
        table = table[[c for c in COLORS if c in table.columns]]
        ax = table.plot(kind="bar", figsize=(9, 5), color=[COLORS[c] for c in table.columns], width=0.75)
        ax.set_ylabel(label)
        ax.set_xlabel("")
        ax.set_title(label + f" - average of {args.seeds} runs")
        ax.spines[["top", "right"]].set_visible(False)
        plt.xticks(rotation=0)
        plt.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
        plt.tight_layout()
        plt.savefig(os.path.join(args.out, fname), dpi=150)
        plt.close()
    print(f"\nSaved CSV files and charts to '{args.out}/'")


if __name__ == "__main__":
    main()
