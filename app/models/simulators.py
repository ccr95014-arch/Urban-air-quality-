"""
Environmental Simulators & Mobility Exposure Calculators for Nirmala Amritvayu.
Covers:
1. What-If Pollution Intervention Scenario Simulator.
2. Safe Commute Route Particulate Exposure Comparator.
3. 60-Minute Differential Indoor Air Quality Digital Twin.
"""

import math
from typing import Any

from .constants import DEFAULT_MINUTE_VENTILATION_M3_HR, PM25_UG_PER_CIGARETTE
from .dosimetry import aqi_to_pm25
from .schemas import (
    DigitalTwinRequest,
    DigitalTwinResponse,
    RouteNavigationResponse,
    RouteOption,
    TrajectoryPoint,
    WhatIfRequest,
    WhatIfResponse,
)

# ================= WHAT-IF SCENARIO SIMULATOR =================


def _calculate_scenario_sealing_factor(sealing: str) -> float:
    """Determines building envelope infiltration multiplier."""
    if "Tight" in sealing:
        return 0.35
    if "Moderate" in sealing:
        return 0.55
    return 0.78


def _generate_what_if_feedback(req: WhatIfRequest) -> list[str]:
    """Generates targeted action feedback bullets for What-If scenario results."""
    feedback: list[str] = []
    if req.has_diy_purifier:
        feedback.append("Corsi-Rosenthal Box active: Clears ~72% of infiltrating fine soot.")
    if req.use_n95:
        feedback.append("Certified N95 mask blocks ~72% of transit vehicular particulates.")
    if req.delay_commute_hours >= 1.5:
        feedback.append("Shifting commute past 10:30 AM avoids morning boundary-layer inversion peak.")
    if "Induction" in req.cooking_style:
        feedback.append("Induction cooking eliminates internal NO2 and oil-droplet PM2.5 spikes.")
    return feedback


def _calculate_commute_exposure_multiplier(delay_hours: float, use_n95: bool) -> float:
    """Calculates compounding transit exposure mitigation multiplier."""
    factor = 1.0
    if delay_hours >= 1.5:
        factor *= 0.65
    if use_n95:
        factor *= 0.28
    return factor


def _calculate_simulated_indoor_pm25(outdoor_pm25: float, sealing: str, cooking: str, has_purifier: bool) -> float:
    """Computes steady-state indoor particulate level under intervention variables."""
    indoor = max(0.0, outdoor_pm25 * _calculate_scenario_sealing_factor(sealing))
    indoor += 10.0 if "Induction" in cooking else 75.0
    if has_purifier:
        indoor *= 0.28
    return indoor


def simulate_what_if(req: WhatIfRequest) -> WhatIfResponse:
    """Simulates particulate mass avoidance and risk reduction under parameterized lifestyle interventions."""
    outdoor_pm25 = aqi_to_pm25(req.outdoor_aqi) + (95.0 if req.active_burning_nearby else 0.0)

    base_indoor = max(1.0, outdoor_pm25 * 0.72 + 85.0)
    base_daily_inhaled = 24.0 * DEFAULT_MINUTE_VENTILATION_M3_HR * base_indoor

    sim_indoor = _calculate_simulated_indoor_pm25(
        outdoor_pm25, req.window_sealing, req.cooking_style, req.has_diy_purifier
    )
    commute_factor = _calculate_commute_exposure_multiplier(req.delay_commute_hours, req.use_n95)

    sim_daily_inhaled = (21.0 * DEFAULT_MINUTE_VENTILATION_M3_HR * sim_indoor) + (
        3.0 * DEFAULT_MINUTE_VENTILATION_M3_HR * outdoor_pm25 * commute_factor
    )
    avoided_ug = max(0.0, base_daily_inhaled - sim_daily_inhaled)
    cigs_saved = round(avoided_ug / PM25_UG_PER_CIGARETTE, 1)
    pct_cut = round(max(0.0, (1.0 - (sim_indoor / base_indoor)) * 100), 1)

    hazard_after = "WHO Safe / Good" if sim_indoor < 25 else ("Moderate Shield" if sim_indoor < 75 else "Unhealthy")

    return WhatIfResponse(
        baseline_indoor_pm25=round(base_indoor, 1),
        simulated_indoor_pm25=round(sim_indoor, 1),
        indoor_reduction_pct=pct_cut,
        daily_inhaled_ug_avoided=round(avoided_ug, 1),
        cigarettes_saved_daily=cigs_saved,
        hazard_level_before="Critical Exposure" if base_indoor > 200 else "High Risk",
        hazard_level_after=hazard_after,
        action_feedback=_generate_what_if_feedback(req),
    )


# ================= SAFE ROUTES NAVIGATOR =================

ROUTE_TOPOLOGIES: tuple[dict[str, Any], ...] = (
    {
        "id": "route_highway",
        "name": "Ring Road / Express Highway",
        "transit_type": "Personal Car / Auto-Rickshaw",
        "distance_km": 18.4,
        "duration_mins": 44,
        "pm25_factor": 1.35,
        "ve_factor": 0.90,
        "co2_kg": 3.8,
        "exposure_tier": "High Exposure Risk",
        "n95_required": True,
    },
    {
        "id": "route_canopy",
        "name": "Boulevard & Green Canopy Corridor",
        "transit_type": "Electric Bus / Carpool",
        "distance_km": 21.2,
        "duration_mins": 52,
        "pm25_factor": 0.78,
        "ve_factor": 0.75,
        "co2_kg": 1.4,
        "exposure_tier": "Moderate Exposure",
        "n95_required": True,
    },
    {
        "id": "route_metro",
        "name": "Underground Metro / Clean Rail Line",
        "transit_type": "Metro Rail + Short Walk",
        "distance_km": 19.0,
        "duration_mins": 38,
        "pm25_factor": 0.28,
        "ve_factor": 0.70,
        "co2_kg": 0.3,
        "exposure_tier": "Shielded / Minimal Inhalation",
        "n95_required": False,
    },
)


def _build_route_option(spec: dict[str, Any], base_pm25: float) -> RouteOption:
    """Computes single route exposure metrics from corridor physics spec."""
    avg_pm25 = round(base_pm25 * spec["pm25_factor"], 1)
    duration = spec["duration_mins"]
    inhaled = round((duration / 60.0) * spec["ve_factor"] * avg_pm25, 1)
    return RouteOption(
        id=spec["id"],
        name=spec["name"],
        transit_type=spec["transit_type"],
        distance_km=spec["distance_km"],
        duration_mins=duration,
        average_pm25=avg_pm25,
        inhaled_pm25_ug=inhaled,
        co2_kg=spec["co2_kg"],
        exposure_tier=spec["exposure_tier"],
        n95_required=spec["n95_required"],
    )


def calculate_safe_routes(origin: str, dest: str, aqi: int) -> RouteNavigationResponse:
    """Computes comparative particulate inhalation dosage across Highway, Canopy, and Metro routes."""
    base_pm25 = aqi_to_pm25(aqi)
    routes = [_build_route_option(spec, base_pm25) for spec in ROUTE_TOPOLOGIES]

    saved_ug = round(routes[0].inhaled_pm25_ug - routes[2].inhaled_pm25_ug, 1)
    advisory = (
        f"Switching from the Express Highway to the Underground Metro prevents {saved_ug} µg of PM2.5 "
        f"from lodging in your lungs per trip, while cutting travel emissions by 3.5 kg CO2!"
    )

    return RouteNavigationResponse(
        origin=origin or "Dwarka Sector 12",
        destination=dest or "Connaught Place",
        outdoor_ambient_aqi=aqi,
        routes=routes,
        recommended_route_id="route_metro",
        cleanest_route_savings_ug=saved_ug,
        transit_advisory=advisory,
    )


# ================= DIGITAL TWIN AERODYNAMIC CLEARANCE =================


def _calculate_infiltration_ach(sealing: str) -> float:
    """Returns baseline infiltration rate (air changes per hour) based on weatherproofing."""
    if "Tight" in sealing:
        return 0.4
    if "Moderate" in sealing:
        return 0.9
    return 1.8


def _compute_trajectory_step(
    minute: int, steady_state: float, initial_pm25: float, ach: float
) -> tuple[TrajectoryPoint, bool]:
    """Calculates clearance point at given minute timestep and checks safe threshold."""
    c_t = steady_state + (initial_pm25 - steady_state) * math.exp(-ach * (minute / 60.0))
    c_t = round(max(10.0, c_t), 1)
    clean_pct = round(max(0.0, min(100.0, (1.0 - (c_t / initial_pm25)) * 100)), 1)
    is_safe = c_t <= 35.0
    return TrajectoryPoint(minute=minute, indoor_pm25=c_t, cleanliness_pct=clean_pct), is_safe


def _resolve_minutes_to_clean(cleaned_flag: bool, minutes: int, purifier_ach: float) -> int:
    """Returns minutes to reach WHO safe threshold or fallback estimate."""
    if cleaned_flag:
        return minutes
    return 45 if purifier_ach >= 4.0 else 90


def _compute_trajectory(
    steady_state: float, initial_pm25: float, total_effective_ach: float, purifier_ach: float
) -> tuple[list[TrajectoryPoint], int]:
    """Generates 60-minute time-step exponential clearance curve and calculates time-to-clean."""
    trajectory: list[TrajectoryPoint] = []
    minutes_to_clean = 0
    cleaned_flag = False

    for m in range(0, 65, 5):
        pt, is_safe = _compute_trajectory_step(m, steady_state, initial_pm25, total_effective_ach)
        trajectory.append(pt)
        if is_safe and not cleaned_flag:
            minutes_to_clean = m
            cleaned_flag = True

    resolved_minutes = _resolve_minutes_to_clean(cleaned_flag, minutes_to_clean, purifier_ach)
    return trajectory, resolved_minutes


def _compute_initial_indoor_pm25(outdoor_pm25: float, infil_ach: float) -> float:
    """Estimates unmitigated ambient particulate equilibrium within the room."""
    factor = 0.55 if infil_ach < 1.0 else 0.75
    return round(max(5.0, outdoor_pm25 * factor), 1)


def simulate_digital_twin(req: DigitalTwinRequest) -> DigitalTwinResponse:
    """Models 60-minute spatial air quality differential clearance curves inside rooms."""
    volume = max(10.0, req.room_length_ft * req.room_width_ft * req.ceiling_height_ft)
    outdoor_pm25 = max(5.0, aqi_to_pm25(req.outdoor_aqi))

    infil_ach = _calculate_infiltration_ach(req.sealing_quality)
    initial_pm25 = _compute_initial_indoor_pm25(outdoor_pm25, infil_ach)

    cadr = req.purifier_cadr if req.purifier_running else 0.0
    purifier_ach = (cadr * 60.0) / volume if volume > 0 else 0.0
    total_effective_ach = infil_ach + purifier_ach

    steady_state = (infil_ach * outdoor_pm25) / total_effective_ach if total_effective_ach > 0 else initial_pm25
    trajectory, minutes_to_clean = _compute_trajectory(steady_state, initial_pm25, total_effective_ach, purifier_ach)

    verdict = (
        f"At {round(purifier_ach, 1)} ACH filtration rate, your room drops from {initial_pm25} µg/m³ "
        f"to a clean sanctuary of ~{round(steady_state, 1)} µg/m³ in approximately {minutes_to_clean} minutes."
    )

    return DigitalTwinResponse(
        room_volume_cuft=round(volume, 1),
        initial_indoor_pm25=initial_pm25,
        current_indoor_pm25=trajectory[4].indoor_pm25 if len(trajectory) > 4 else initial_pm25,
        steady_state_pm25=round(steady_state, 1),
        ach_achieved=round(purifier_ach, 2),
        minutes_to_clean=minutes_to_clean,
        trajectory=trajectory,
        air_quality_verdict=verdict,
    )
