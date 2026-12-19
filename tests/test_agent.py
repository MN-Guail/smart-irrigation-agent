"""Basic checks. Run with:  python -m pytest -q"""
import statistics

from irrigation_sim.config import FARMS
from irrigation_sim.scenarios import SCENARIOS
from irrigation_sim.simulation import run, summarize


def test_smart_agent_never_gives_more_than_available():
    for scenario in SCENARIOS.values():
        records, _ = run(scenario, "smart", seed=1)
        for day in range(1, 31):
            rows = [r for r in records if r["day"] == day]
            assert sum(r["given"] for r in rows) <= rows[0]["supply"] + 1e-6
            assert not rows[0]["over_supply"]


def test_smart_agent_wastes_no_water():
    for scenario in SCENARIOS.values():
        records, _ = run(scenario, "smart", seed=2)
        assert summarize(records, scenario)["water_wasted_mm"] == 0


def test_stuck_sensor_is_detected_quickly():
    _, alerts = run(SCENARIOS["faulty_sensor"], "smart", seed=0)
    farm_c = [a for a in alerts if "Farm C" in a and "faulty" in a]
    assert farm_c, "Farm C's stuck sensor was never flagged"
    day = int(farm_c[0].split(":")[0].replace("Day ", ""))
    assert day <= 9 + 3  # problem starts on day 9; flagged within 3 days


def test_smart_beats_fixed_in_a_shortage():
    sc = SCENARIOS["water_shortage"]
    smart = statistics.mean(summarize(run(sc, "smart", s)[0], sc)["needs_met_pct"] for s in range(10))
    fixed = statistics.mean(summarize(run(sc, "fixed", s)[0], sc)["needs_met_pct"] for s in range(10))
    assert smart > fixed


def test_checking_sensors_beats_trusting_them():
    sc = SCENARIOS["faulty_sensor"]
    smart = statistics.mean(summarize(run(sc, "smart", s)[0], sc)["needs_met_pct"] for s in range(10))
    trusting = statistics.mean(summarize(run(sc, "trusting", s)[0], sc)["needs_met_pct"] for s in range(10))
    assert smart > trusting


def test_every_farm_is_simulated_every_day():
    records, _ = run(SCENARIOS["normal"], "fixed", seed=0)
    assert len(records) == 30 * len(FARMS)
