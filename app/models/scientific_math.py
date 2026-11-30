"""
Scientific Calculation Engine Facade for Nirmala Amritvayu (निर्मला अमृतवायु).
Re-exports domain-separated physics, dosimetry, simulator, and advisory modules cleanly.
"""

from .advisories import (
    HINDI_TOPIC_HANDLERS,
    IAQ_HACKS_DATA,
    ROUTINE_SLOTS_DATA,
    SUSTAINABLE_OPTIONS_DATA,
    generate_iaq_hacks,
    generate_sustainable_alternatives,
    generate_tailored_routine,
    get_multi_agent_status,
    process_hindi_voice_query,
)
from .constants import (
    ACTION_WEIGHTS,
    ALVEOLAR_DEPOSITION_FRACTION,
    AQI_BREAKPOINTS,
    DEFAULT_MINUTE_VENTILATION_M3_HR,
    FILTER_EFFICIENCIES,
    GOLDEN_VENTILATION_WINDOW,
    MODERATE_SEALING_FACTOR,
    PM25_UG_PER_CIGARETTE,
    POOR_SEALING_FACTOR,
    PRESSURE_REDUCTION_FACTORS,
)
from .dosimetry import (
    _evaluate_cadr_rating,
    _evaluate_hazard_levels,
    aqi_to_pm25,
    calculate_cadr,
    calculate_respiratory_rate,
    compute_health_impact,
    estimate_advisory_dosimetry,
)
from .simulators import (
    calculate_safe_routes,
    simulate_digital_twin,
    simulate_what_if,
)

__all__ = [
    "ACTION_WEIGHTS",
    "ALVEOLAR_DEPOSITION_FRACTION",
    "AQI_BREAKPOINTS",
    "DEFAULT_MINUTE_VENTILATION_M3_HR",
    "FILTER_EFFICIENCIES",
    "GOLDEN_VENTILATION_WINDOW",
    "HINDI_TOPIC_HANDLERS",
    "IAQ_HACKS_DATA",
    "MODERATE_SEALING_FACTOR",
    "PM25_UG_PER_CIGARETTE",
    "POOR_SEALING_FACTOR",
    "PRESSURE_REDUCTION_FACTORS",
    "ROUTINE_SLOTS_DATA",
    "SUSTAINABLE_OPTIONS_DATA",
    "_evaluate_cadr_rating",
    "_evaluate_hazard_levels",
    "aqi_to_pm25",
    "calculate_cadr",
    "calculate_respiratory_rate",
    "calculate_safe_routes",
    "compute_health_impact",
    "estimate_advisory_dosimetry",
    "generate_iaq_hacks",
    "generate_sustainable_alternatives",
    "generate_tailored_routine",
    "get_multi_agent_status",
    "process_hindi_voice_query",
    "simulate_digital_twin",
    "simulate_what_if",
]
