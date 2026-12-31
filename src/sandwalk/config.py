from dataclasses import dataclass

@dataclass(frozen=True)
class Weights:
    distance: float = 1.0
    water: float = 1.8
    vibration: float = 3.0
    risk: float = 7.0
    spice: float = 0.8

@dataclass(frozen=True)
class Config:
    width: int = 14
    height: int = 10
    seed: int = 41
    initial_water: float = 100.0
    move_water: float = 0.45
    harvest_water: float = 2.2
    harvest_rate: float = 5.0
    weights: Weights = Weights()
