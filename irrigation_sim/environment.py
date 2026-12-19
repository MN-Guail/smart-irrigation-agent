"""The simulated world: farms, soil moisture, sensors and the water supply.

The environment knows the TRUE moisture of every farm. Agents never see it;
they only get sensor readings, which can be noisy, wrong or missing.
"""
import random
from dataclasses import dataclass
from typing import List, Optional

from .config import DAYS, ET_VARIATION, FARMS, NORMAL_SUPPLY_FACTOR, SENSOR_NOISE


@dataclass
class Observation:
    day: int
    readings: List[Optional[float]]  # None = no reading arrived
    supply: float                    # water available today (reported correctly)


class Environment:
    def __init__(self, scenario, seed=0, farms=FARMS, days=DAYS):
        self.farms = farms
        self.scenario = scenario
        self.days = days
        rng = random.Random(seed)
        # Draw all randomness up front so every system faces exactly the same days.
        self.et = [[f.et_mean * (1 + rng.uniform(-ET_VARIATION, ET_VARIATION)) for f in farms]
                   for _ in range(days)]
        self.noise = [[rng.gauss(0, SENSOR_NOISE) for _ in farms] for _ in range(days)]
        self.lost = [[rng.random() < scenario.missing_prob for _ in farms] for _ in range(days)]
        self.base_supply = NORMAL_SUPPLY_FACTOR * sum(f.et_mean for f in farms)
        self.moisture = [f.target for f in farms]
        self.day = 0

    # ---------- water supply ----------
    def supply_on(self, day):
        s = self.scenario.shortage
        if s and s[0] <= day < s[1]:
            return self.base_supply * s[2]
        return self.base_supply

    # ---------- sensors ----------
    def sensor_status(self, i, day):
        """What is really happening to farm i's sensor (hidden from the agent)."""
        for farm, start, end, mode in self.scenario.stuck:
            if farm == i and start <= day < end:
                return "stuck_" + mode
        for farm, start, end in self.scenario.offline:
            if farm == i and start <= day < end:
                return "offline"
        if self.lost[day][i]:
            return "lost"
        return "ok"

    def read(self, i, day):
        status = self.sensor_status(i, day)
        f = self.farms[i]
        if status in ("offline", "lost"):
            return None
        if status == "stuck_wet":
            return f.capacity + self.noise[day][i] * 0.3
        if status == "stuck_dry":
            return 2.0 + abs(self.noise[day][i]) * 0.3
        return max(0.0, self.moisture[i] + self.noise[day][i])

    def observe(self):
        return Observation(self.day, [self.read(i, self.day) for i in range(len(self.farms))],
                           self.supply_on(self.day))

    # ---------- one day passes ----------
    def step(self, allocation):
        supply = self.supply_on(self.day)
        given = [max(0.0, a) for a in allocation]
        total = sum(given)
        over_supply = total > supply + 1e-9
        if over_supply:  # you can't pump water you don't have: everyone gets cut equally
            given = [g * supply / total for g in given]

        results = []
        for i, f in enumerate(self.farms):
            start = self.moisture[i]
            m = start + given[i]
            drained = max(0.0, m - f.capacity)           # overflow = wasted water
            m = max(0.0, min(m, f.capacity) - self.et[self.day][i])
            self.moisture[i] = m
            results.append({
                "start": start, "given": given[i], "drained": drained,
                "et": self.et[self.day][i], "end": m, "stressed": m < f.min_ok,
                "over_supply": over_supply,
            })
        self.day += 1
        return results
