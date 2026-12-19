"""The decision makers.

FixedScheduleAgent  - the baseline: same amount every day, never looks at sensors.
SmartAgent          - our agent: checks readings, estimates, re-plans under shortage.
SmartAgent(validate=False) - an extra comparison: reacts to sensors but trusts them blindly.
"""
from typing import List


def split_water(farms, est, et, need, supply):
    """Divide the water when there isn't enough for everyone.

    If the supply covers every farm's need, each farm simply gets its need.
    Otherwise we look for one 'safety level' L, measured in days of water left
    above the stress line, and raise every farm towards it. Farms that are
    closest to stress get water first; farms with a big buffer wait.
    This keeps as many farms as possible out of stress for as long as possible.
    """
    if sum(need) <= supply:
        return list(need)

    def plan(level):
        return [min(need[i], max(0.0, farms[i].min_ok + et[i] * (1 + level) - est[i]))
                for i in range(len(farms))]

    lo, hi = -50.0, 50.0
    for _ in range(60):  # binary search for the highest level we can afford
        mid = (lo + hi) / 2
        if sum(plan(mid)) > supply:
            hi = mid
        else:
            lo = mid
    return plan(lo)


class FixedScheduleAgent:
    name = "Fixed schedule"

    def __init__(self, farms):
        self.farms = farms
        self.estimates = [None] * len(farms)
        self.flags = ["-"] * len(farms)
        self.alerts: List[str] = []

    def decide(self, obs):
        return [f.et_mean for f in self.farms]


class SmartAgent:
    TOLERANCE = 10.0      # mm: a reading further than this from our prediction is suspect
    FAULTY_AFTER = 3      # suspect this many days in a row -> raise a "sensor faulty" alert
    MAX_UNCERTAINTY = 5.0

    def __init__(self, farms, validate=True):
        self.farms = farms
        self.validate = validate
        self.name = "Smart agent" if validate else "Sensor-trusting agent"
        n = len(farms)
        self.est = [f.target for f in farms]   # belief about moisture at the start of today
        self.uncertainty = [0.0] * n           # grows while we fly blind
        self.streak = [0] * n                  # days in a row a sensor looked wrong
        self.faulty = [False] * n
        self.last_given = None
        self.estimates = list(self.est)
        self.flags = ["ok"] * n
        self.alerts: List[str] = []

    def _predict(self, i):
        """Where moisture should be today, given what we did yesterday."""
        if self.last_given is None:
            return self.est[i]
        f = self.farms[i]
        return max(0.0, min(self.est[i] + self.last_given[i], f.capacity) - f.et_mean)

    def _check_reading(self, i, reading, predicted, day):
        f = self.farms[i]
        if not self.validate:  # trust whatever arrives; keep the old value if nothing arrives
            if reading is None:
                return self.est[i], "missing"
            return reading, "ok"

        if reading is None:
            self.uncertainty[i] = min(self.uncertainty[i] + 1.5, self.MAX_UNCERTAINTY)
            return predicted, "missing"

        impossible = reading < 0 or reading > f.capacity * 1.02
        # While flying blind we allow a slightly bigger gap, but a sensor we already
        # think is faulty must come back close to our prediction before we trust it.
        allowed = self.TOLERANCE if self.faulty[i] else self.TOLERANCE + 0.5 * self.uncertainty[i]
        too_far = abs(reading - predicted) > allowed
        if impossible or too_far:
            self.streak[i] += 1
            self.uncertainty[i] = min(self.uncertainty[i] + 1.5, self.MAX_UNCERTAINTY)
            if self.streak[i] == self.FAULTY_AFTER and not self.faulty[i]:
                self.faulty[i] = True
                self.alerts.append(f"Day {day + 1}: {f.name} sensor looks faulty "
                                   f"(reads {reading:.0f} mm, expected about {predicted:.0f} mm)")
            return predicted, "suspect"

        # Reading looks believable: blend it with our prediction to smooth out noise.
        if self.faulty[i]:
            self.alerts.append(f"Day {day + 1}: {f.name} sensor is back to normal")
        self.faulty[i] = False
        self.streak[i] = 0
        self.uncertainty[i] *= 0.3
        return 0.6 * reading + 0.4 * predicted, "ok"

    def decide(self, obs):
        flags, need = [], []
        for i, f in enumerate(self.farms):
            predicted = self._predict(i)
            self.est[i], flag = self._check_reading(i, obs.readings[i], predicted, obs.day)
            flags.append(flag)
            # When unsure, aim slightly higher so an estimation error doesn't cause stress.
            margin = self.uncertainty[i] if self.validate else 0.0
            want = f.target + margin + f.et_mean - self.est[i]
            room = f.capacity - self.est[i]     # never give more than the soil can hold
            need.append(min(max(0.0, want), max(0.0, room)))

        allocation = split_water(self.farms, self.est, [f.et_mean for f in self.farms],
                                 need, obs.supply)
        self.last_given = allocation
        self.estimates = list(self.est)
        self.flags = flags
        return allocation
