"""
Scientific Calculation Engine for PranaRakshak.
Implements:
1. CADR (Clean Air Delivery Rate) and ACH (Air Changes per Hour) physics.
2. Inhalation dosimetry: PM2.5 mass inhaled based on age, respiratory minute volume, and exertion.
3. Cigarette equivalence based on the Berkeley Earth / Muller & Muller epidemiological formula.
4. Carbon footprint avoidance from low-emission commute and clean winter heating choices.
"""

from typing import Dict, Any, List
from .schemas import (
    CADRCalculationRequest, CADRCalculationResponse,
    HouseholdProfile, HealthImpactRequest, HealthImpactResponse, MemberImpact
)

# Filter efficiency coefficients for sub-micron particulate matter (PM2.5)
FILTER_EFFICIENCIES = {
    "HEPA-H13": 0.9997,
    "HEPA-H11": 0.95,
    "MERV-13": 0.85,
    "MERV-11": 0.65,
    "FIBERGLASS_BASIC": 0.20
}

# Corsi-Rosenthal Box static pressure reduction factor
# More filters in parallel reduce face velocity and pressure drop, maintaining higher CFM
PRESSURE_REDUCTION_FACTORS = {
    1: 0.45, # 1 flat filter choked against box fan face: ~55% CFM drop
    2: 0.65, # Wedge design (2 filters)
    4: 0.80, # 4-filter cube (Corsi-Rosenthal Box)
    5: 0.85  # 5-filter cube with shroud
}

def calculate_cadr(req: CADRCalculationRequest) -> CADRCalculationResponse:
    """
    Computes Clean Air Delivery Rate (CADR in CFM) and Air Changes per Hour (ACH).
    Standard formula: ACH = (CADR * 60) / Room Volume (cu ft).
    """
    volume = req.room_length_ft * req.room_width_ft * req.ceiling_height_ft
    area = req.room_length_ft * req.room_width_ft
    
    # Required CADR for target ACH (typically 5 ACH for severe smog)
    # ACH = (CADR * 60) / V  => CADR = (ACH * V) / 60
    required_cadr = (req.target_ach * volume) / 60.0
    
    # Filter and setup efficiency
    filter_eff = FILTER_EFFICIENCIES.get(req.filter_type, 0.85)
    pressure_factor = PRESSURE_REDUCTION_FACTORS.get(req.num_filters, 0.75)
    
    # Shrouded box fan optimization increases flow efficiency by 15%
    effective_cfm = req.fan_cfm * pressure_factor * 1.15
    estimated_cadr = round(effective_cfm * filter_eff, 1)
    
    ach_achieved = round((estimated_cadr * 60.0) / volume, 2)
    is_sufficient = ach_achieved >= req.target_ach
    
    # Rating assignment
    if ach_achieved >= 6.0:
        rating = "Excellent (Hospital/Cleanroom Grade)"
    elif ach_achieved >= 4.5:
        rating = "Good (Optimal Severe Smog Protection)"
    elif ach_achieved >= 3.0:
        rating = "Moderate (Acceptable for Mild Pollution)"
    else:
        rating = "Insufficient (High Risk for Vulnerable Inhabitants)"
        
    # Cost comparisons (approximate Indian Rupees / Global equivalent)
    # 4 MERV-13 filters + 20" Box Fan + Duct Tape ~ Rs 3,500 ($42)
    # Commercial purifier with 400 CADR ~ Rs 18,000 - 28,000 ($220 - $350)
    diy_cost = 1800.0 + (req.num_filters * 650.0)
    commercial_cost = max(14000.0, estimated_cadr * 60.0)
    
    # Filter lifespan estimate based on heavy winter particulate load (~250-400 ug/m3)
    filter_life_weeks = 8 if req.num_filters >= 4 else 4
    
    tips = [
        "Add a 14-inch circular cardboard shroud to the front of the box fan: increases CADR by 15-20% by preventing air backflow at blade tips.",
        "Ensure the fan blows OUTWARD from the box, pulling air inward through the pleated filter walls.",
        "Seal all perimeter edges and seams tightly with duct tape to prevent dirty air bypass.",
        "Place the purifier 1 to 2 feet away from walls in the central living or sleeping zone for uniform circulation."
    ]
    
    return CADRCalculationResponse(
        room_volume_cuft=round(volume, 1),
        room_area_sqft=round(area, 1),
        required_cadr=round(required_cadr, 1),
        estimated_cadr=estimated_cadr,
        ach_achieved=ach_achieved,
        rating=rating,
        is_sufficient=is_sufficient,
        filter_life_weeks=filter_life_weeks,
        estimated_cost_inr=diy_cost,
        commercial_purifier_equiv_cost_inr=commercial_cost,
        actionable_tips=tips
    )

def calculate_respiratory_rate(age: int) -> float:
    """
    Returns average minute ventilation (m^3 of air inhaled per hour).
    Children have significantly higher respiratory rates relative to body weight.
    """
    if age <= 2:
        return 0.35 # Infant
    elif age <= 6:
        return 0.45 # Young child
    elif age <= 12:
        return 0.60 # Older child
    elif age <= 65:
        return 0.75 # Adult (light activity)
    else:
        return 0.65 # Senior

def compute_health_impact(req: HealthImpactRequest) -> HealthImpactResponse:
    """
    Computes tangible direct biological impact:
    - PM2.5 micrograms avoided
    - Cigarette equivalents saved (Muller-Berkeley formula: 22 ug/m3 24h = 1 cigarette)
    - Deep alveolar lung burden averted
    - CO2 emissions saved
    """
    profile = req.profile
    aqi = profile.aqi_override if profile.aqi_override else req.current_aqi
    # Conversion of AQI to PM2.5 in ug/m3 (approximate piecewise linear model for CPCB/US-EPA)
    if aqi <= 50:
        pm25_conc = aqi * (12.0 / 50.0)
    elif aqi <= 100:
        pm25_conc = 12.1 + (aqi - 51) * (23.3 / 49.0)
    elif aqi <= 200:
        pm25_conc = 35.5 + (aqi - 101) * (115.0 / 99.0)
    elif aqi <= 300:
        pm25_conc = 150.5 + (aqi - 201) * (100.0 / 99.0)
    elif aqi <= 400:
        pm25_conc = 250.5 + (aqi - 301) * (100.0 / 99.0)
    else:
        pm25_conc = 350.5 + (aqi - 401) * (150.0 / 99.0)
    
    # Mitigation reduction factor calculated from implemented actions
    action_weights = {
        "diy_purifier": 0.55,           # 55% reduction in indoor PM2.5
        "commercial_purifier": 0.65,    # 65% reduction in indoor PM2.5
        "inversion_timed_vent": 0.15,   # avoiding morning inversion indoor spikes
        "window_seal_hacks": 0.18,      # prevents outdoor infiltration
        "damp_mopping": 0.10,           # prevents particulate re-suspension
        "n95_commute": 0.70,            # 70% reduction during outdoor commute
        "carpool_transit": 0.20,        # lower stationary traffic exposure
        "zero_burn_heating": 0.25       # zero local emission generation
    }
    
    # Combine actions with diminishing returns
    combined_indoor_mitigation = 0.0
    for act in req.actions_taken:
        w = action_weights.get(act, 0.08)
        combined_indoor_mitigation = combined_indoor_mitigation + w * (1.0 - combined_indoor_mitigation)
    
    # Baseline assumed indoor pollution without mitigation is 70% of outdoor in typical dwellings
    baseline_indoor_factor = 0.75 if profile.window_sealing == "Poor (Visible Gaps)" else 0.60
    mitigated_indoor_factor = baseline_indoor_factor * (1.0 - combined_indoor_mitigation)
    
    members_breakdown: List[MemberImpact] = []
    total_avoided_ug = 0.0
    
    for member in profile.members:
        resp_rate = calculate_respiratory_rate(member.age)
        outdoor_hrs = member.daily_outdoor_hours
        indoor_hrs = max(0.0, 24.0 - outdoor_hrs)
        
        # Asthmatic or cardiac individuals have higher biological susceptibility
        tier = "Standard"
        if member.is_asthmatic or member.is_pregnant:
            tier = "High Vulnerability"
        elif member.age <= 5 or member.age >= 68:
            tier = "Severe Pediatric/Geriatric"
            
        # Baseline inhalation
        baseline_outdoor_dose = outdoor_hrs * resp_rate * pm25_conc
        baseline_indoor_dose = indoor_hrs * resp_rate * (pm25_conc * baseline_indoor_factor)
        baseline_dose = baseline_outdoor_dose + baseline_indoor_dose
        
        # Mitigated inhalation (with N95 mask outdoors if commute action logged)
        outdoor_mask_factor = 0.30 if "n95_commute" in req.actions_taken else 1.0
        mitigated_outdoor_dose = outdoor_hrs * resp_rate * (pm25_conc * outdoor_mask_factor)
        mitigated_indoor_dose = indoor_hrs * resp_rate * (pm25_conc * mitigated_indoor_factor)
        mitigated_dose = mitigated_outdoor_dose + mitigated_indoor_dose
        
        avoided_ug = max(0.0, baseline_dose - mitigated_dose)
        total_avoided_ug += avoided_ug
        
        # Muller-Berkeley formula: 22 ug/m3 over 24h = 1 cigarette
        # Inhaled mass for 1 cigarette = 24h * 0.75 m3/h * 22 ug/m3 = ~396 ug inhaled
        cigs_saved = round(avoided_ug / 396.0, 1)
        # Deep alveolar deposition ~ 65% of PM2.5
        alveolar_deposit = round(avoided_ug * 0.65, 1)
        
        members_breakdown.append(MemberImpact(
            member_name=member.name,
            age=member.age,
            vulnerability_tier=tier,
            baseline_inhaled_ug=round(baseline_dose, 1),
            mitigated_inhaled_ug=round(mitigated_dose, 1),
            avoided_inhaled_ug=round(avoided_ug, 1),
            cigarettes_equivalent_avoided=cigs_saved,
            deep_alveolar_deposit_avoided_ug=alveolar_deposit
        ))
        
    total_cigs_saved = round(sum(m.cigarettes_equivalent_avoided for m in members_breakdown), 1)
    
    # Calculate CO2 avoided daily through sustainable lifestyle shifts
    # Switching from personal car to metro/shared transit = ~3.2 kg CO2 / day
    # Clean electric heating over kerosene/wood heating = ~2.8 kg CO2 / day
    co2_kg = 0.0
    if "carpool_transit" in req.actions_taken:
        co2_kg += 3.2
    if "zero_burn_heating" in req.actions_taken:
        co2_kg += 2.8
    if "inversion_timed_vent" in req.actions_taken:
        co2_kg += 0.4
        
    exposure_pct = round(min(88.0, combined_indoor_mitigation * 100), 1)
    
    # Lung Hazard Index
    if aqi > 380:
        hazard_before = "Hazardous / Emergency Infiltration"
        hazard_after = "Moderate Shielded / Acceptable IAQ" if exposure_pct > 50 else "Poor Shielding"
    elif aqi > 250:
        hazard_before = "Severe Chronic Stress"
        hazard_after = "Cleaned Breathing Zone" if exposure_pct > 40 else "Sub-optimal Protection"
    else:
        hazard_before = "Unhealthy Atmospheric Burden"
        hazard_after = "Safe Household Microclimate"
        
    takeaway = (
        f"Your household prevented an estimated {round(total_avoided_ug, 0):,.0f} µg of PM2.5 from entering family lungs today, "
        f"equivalent to saving your family from smoking {total_cigs_saved} toxic cigarettes. "
        f"Your sustainable commute and heating choices also avoided {round(co2_kg, 1)} kg of CO2 emissions!"
    )
    
    return HealthImpactResponse(
        household_avoided_pm25_ug=round(total_avoided_ug, 1),
        cigarettes_equivalent_saved_total=total_cigs_saved,
        co2_kg_avoided_daily=round(co2_kg, 1),
        exposure_reduction_pct=exposure_pct,
        lung_hazard_index_before=hazard_before,
        lung_hazard_index_after=hazard_after,
        members_breakdown=members_breakdown,
        key_takeaway=takeaway
    )
