"""
Shared Epidemiological, Aerodynamic, and Atmospheric Constants for Nirmala Amritvayu.
Provides a single source of truth across physics models, GenAI tools, and fallback heuristics.
"""

PM25_UG_PER_CIGARETTE: float = 396.0  # Berkeley Earth: 22 ug/m3 24h = 1 cigarette (~396 ug daily inhaled dose)
ALVEOLAR_DEPOSITION_FRACTION: float = 0.65  # Fraction of inhaled PM2.5 depositing deep in lung alveoli
DEFAULT_MINUTE_VENTILATION_M3_HR: float = 0.75  # Standard adult resting respiratory minute volume

GOLDEN_VENTILATION_WINDOW: str = "12:30 PM - 03:30 PM (Convective Solar Mixing)"

FILTER_EFFICIENCIES: dict[str, float] = {
    "HEPA-H13": 0.9997,
    "HEPA-H11": 0.95,
    "MERV-13": 0.85,
    "MERV-11": 0.65,
    "FIBERGLASS_BASIC": 0.20,
}

PRESSURE_REDUCTION_FACTORS: dict[int, float] = {
    1: 0.45,
    2: 0.65,
    4: 0.80,
    5: 0.85,
}

ACTION_WEIGHTS: dict[str, float] = {
    "diy_purifier": 0.55,
    "commercial_purifier": 0.65,
    "inversion_timed_vent": 0.15,
    "window_seal_hacks": 0.18,
    "damp_mopping": 0.10,
    "n95_commute": 0.70,
    "carpool_transit": 0.20,
    "zero_burn_heating": 0.25,
}

POOR_SEALING_FACTOR: float = 0.75
MODERATE_SEALING_FACTOR: float = 0.60

AQI_BREAKPOINTS: tuple[tuple[int, float, int, float, float], ...] = (
    (50, 0.0, 0, 12.0, 50.0),
    (100, 12.1, 51, 23.3, 49.0),
    (200, 35.5, 101, 115.0, 99.0),
    (300, 150.5, 201, 100.0, 99.0),
    (400, 250.5, 301, 100.0, 99.0),
)
