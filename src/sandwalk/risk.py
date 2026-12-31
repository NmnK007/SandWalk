"""Rule-based normalized exposure model."""
import math

def estimate(vibration: float, distance_to_worm: float, duration: float=1.0, active: bool=False) -> float:
    proximity=math.exp(-max(0.0,distance_to_worm)/4.0)
    duration_factor=1-math.exp(-max(0.0,duration)/5.0)
    return max(0.0,min(1.0,proximity*(.15+.85*max(0.0,min(1.0,vibration)))*(.65+.35*duration_factor)+(.1 if active else 0)))
