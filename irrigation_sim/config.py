"""Farm definitions and simulation settings.

All water amounts are in millimetres (mm) of water in a farm's root zone.
The numbers are made up for the simulation; they are chosen so that each
farm behaves differently, not to match any real farm.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class FarmSpec:
    name: str
    crop: str
    capacity: float  # most water the soil can hold; anything above drains away (wasted)
    target: float    # ideal moisture level
    min_ok: float    # below this level the crop is stressed (need not met)
    et_mean: float   # average water lost per day (evaporation + plant use)


FARMS = [
    FarmSpec("Farm A", "Date palms", capacity=120, target=85, min_ok=55, et_mean=7.0),
    FarmSpec("Farm B", "Wheat",      capacity=90,  target=65, min_ok=40, et_mean=5.0),
    FarmSpec("Farm C", "Tomatoes",   capacity=80,  target=60, min_ok=42, et_mean=6.0),
    FarmSpec("Farm D", "Alfalfa",    capacity=110, target=80, min_ok=50, et_mean=8.0),
    FarmSpec("Farm E", "Cucumbers",  capacity=70,  target=52, min_ok=38, et_mean=5.5),
    FarmSpec("Farm F", "Citrus",     capacity=100, target=72, min_ok=48, et_mean=6.5),
]

DAYS = 30                    # length of one simulation
SENSOR_NOISE = 1.5           # normal sensor error (standard deviation, mm)
ET_VARIATION = 0.15          # daily water loss varies +/- 15% around the average
NORMAL_SUPPLY_FACTOR = 1.10  # on a normal day, supply = 110% of average total loss
