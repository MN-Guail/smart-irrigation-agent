"""Runs one system through one scenario and measures the results."""
from .config import FARMS
from .environment import Environment


def make_agent(system, farms=FARMS):
    from .agents import FixedScheduleAgent, SmartAgent
    if system == "fixed":
        return FixedScheduleAgent(farms)
    if system == "smart":
        return SmartAgent(farms, validate=True)
    if system == "trusting":
        return SmartAgent(farms, validate=False)
    raise ValueError(f"Unknown system: {system}")


def run(scenario, system, seed=0, farms=FARMS):
    """Returns (records, alerts). records has one row per farm per day."""
    env = Environment(scenario, seed=seed, farms=farms)
    agent = make_agent(system, farms)
    records = []
    for day in range(env.days):
        obs = env.observe()
        allocation = agent.decide(obs)
        results = env.step(allocation)
        for i, (f, r) in enumerate(zip(farms, results)):
            records.append({
                "system": agent.name, "scenario": scenario.name, "seed": seed,
                "day": day + 1, "farm": f.name, "crop": f.crop,
                "supply": obs.supply, "reading": obs.readings[i],
                "sensor_truth": env.sensor_status(i, day),
                "estimate": agent.estimates[i], "flag": agent.flags[i],
                "min_ok": f.min_ok, "target": f.target, **r,
            })
    return records, agent.alerts


def summarize(records, scenario):
    """The four measures from our slides (plus a couple of helpful extras)."""
    total = len(records)
    used = sum(r["given"] for r in records)
    wasted = sum(r["drained"] for r in records)
    met = sum(not r["stressed"] for r in records)
    out = {
        "water_used_mm": round(used, 1),
        "needs_met_pct": round(100 * met / total, 1),
        "water_wasted_mm": round(wasted, 1),
        "stressed_farm_days": total - met,
    }
    if scenario.event_window:
        start, end = scenario.event_window
        window = [r for r in records if start < r["day"] <= end + 3]  # problem days + 3 days after
        ok = sum(not r["stressed"] for r in window)
        out["needs_met_during_problem_pct"] = round(100 * ok / len(window), 1)
    else:
        out["needs_met_during_problem_pct"] = None
    return out
