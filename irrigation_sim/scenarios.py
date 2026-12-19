"""Test scenarios. Each one describes what goes wrong and when.

Days are numbered from 0 inside the code (day 0 = "Day 1" on screen).
Ranges are (start, end) with the end day not included.
Farm indexes: 0=A, 1=B, 2=C, 3=D, 4=E, 5=F.
"""
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class Scenario:
    key: str
    name: str
    description: str
    shortage: Optional[Tuple[int, int, float]] = None   # (start, end, fraction of normal supply)
    stuck: Tuple[Tuple[int, int, int, str], ...] = ()    # (farm, start, end, "wet" or "dry")
    offline: Tuple[Tuple[int, int, int], ...] = ()       # (farm, start, end): no readings at all
    missing_prob: float = 0.0                            # chance any single reading is lost
    event_window: Optional[Tuple[int, int]] = None       # days when the problem is active


SCENARIOS = {
    "normal": Scenario(
        "normal", "Normal",
        "Accurate sensors and a steady water supply.",
    ),
    "faulty_sensor": Scenario(
        "faulty_sensor", "Faulty sensor",
        "Farm C's sensor gets stuck reading 'wet' from day 9. "
        "Farm A's sensor gets stuck reading 'dry' on days 16-22.",
        stuck=((2, 8, 30, "wet"), (0, 15, 22, "dry")),
        event_window=(8, 30),
    ),
    "missing_data": Scenario(
        "missing_data", "Missing data",
        "20% of readings are lost at random, and Farm B's sensor goes offline on days 11-17.",
        offline=((1, 10, 17),),
        missing_prob=0.20,
        event_window=(10, 17),
    ),
    "water_shortage": Scenario(
        "water_shortage", "Water shortage",
        "Available water drops to 70% of normal on days 11-23.",
        shortage=(10, 23, 0.70),
        event_window=(10, 23),
    ),
    "combined": Scenario(
        "combined", "Everything at once",
        "Stuck sensors, missing readings and a water shortage together.",
        shortage=(10, 23, 0.70),
        stuck=((2, 8, 30, "wet"), (0, 15, 22, "dry")),
        offline=((1, 10, 17),),
        missing_prob=0.20,
        event_window=(8, 30),
    ),
}
