"""
Aerosol Filtration Physics & Respiratory Dosimetry Engine for Nirmala Amritvayu.
Covers:
1. Clean Air Delivery Rate (CADR) & Air Changes per Hour (ACH) calculations.
2. Indian National AQI -> PM2.5 mass concentration conversion.
3. Age-stratified minute ventilation and deep alveolar dosimetry.
4. Advisory dose avoidance and Berkeley Earth cigarette equivalence.
"""

from .constants import (
    ACTION_WEIGHTS,
    ALVEOLAR_DEPOSITION_FRACTION,
    AQI_BREAKPOINTS,
    FILTER_EFFICIENCIES,
    MODERATE_SEALING_FACTOR,
    PM25_UG_PER_CIGARETTE,
    POOR_SEALING_FACTOR,
    PRESSURE_REDUCTION_FACTORS,
)
from .schemas import (
    CADRCalculationRequest,
    CADRCalculationResponse,
    FamilyMember,
    HealthImpactRequest,
    HealthImpactResponse,
    MemberImpact,
)


def _evaluate_cadr_rating(ach: float) -> str:
    """Classifies air changes per hour (ACH) into standardized clinical cleanliness tiers."""
    if ach >= 6.0:
        return "Excellent (Hospital/Cleanroom Grade)"
    if ach >= 4.5:
        return "Good (Optimal Severe Smog Protection)"
    if ach >= 3.0:
        return "Moderate (Acceptable for Mild Pollution)"
    return "Insufficient (High Risk for Vulnerable Inhabitants)"


def calculate_cadr(req: CADRCalculationRequest) -> CADRCalculationResponse:
    """Calculates clean air delivery rate, room volume ACH, and DIY vs commercial costs."""
    length = max(0.1, req.room_length_ft)
    width = max(0.1, req.room_width_ft)
    height = max(0.1, req.ceiling_height_ft)
    volume = max(10.0, length * width * height)
    area = max(1.0, length * width)
    target_ach = max(0.0, req.target_ach)
    required_cadr = (target_ach * volume) / 60.0

    filter_eff = FILTER_EFFICIENCIES.get(req.filter_type, 0.85)
    pressure_factor = PRESSURE_REDUCTION_FACTORS.get(req.num_filters, 0.75)
    fan_cfm = max(0.0, req.fan_cfm)
    effective_cfm = fan_cfm * pressure_factor * 1.15
    estimated_cadr = round(max(0.0, effective_cfm * filter_eff), 1)

    ach_achieved = round(max(0.0, (estimated_cadr * 60.0) / volume), 2)
    diy_cost = 1800.0 + (max(0, req.num_filters) * 650.0)
    commercial_cost = max(14000.0, estimated_cadr * 60.0)
    filter_life_weeks = 8 if req.num_filters >= 4 else 4

    tips = [
        "Add a 14-inch circular cardboard shroud to the front of the box fan to eliminate blade tip vortex backflow.",
        "Ensure the fan blows OUTWARD from the box, pulling air inward through the pleated filter walls.",
        "Seal all perimeter edges and seams tightly with duct tape to prevent dirty air bypass.",
        "Place the purifier 1 to 2 feet away from walls in the central living or sleeping zone for uniform circulation.",
    ]

    return CADRCalculationResponse(
        room_volume_cuft=round(volume, 1),
        room_area_sqft=round(area, 1),
        required_cadr=round(required_cadr, 1),
        estimated_cadr=estimated_cadr,
        ach_achieved=ach_achieved,
        rating=_evaluate_cadr_rating(ach_achieved),
        is_sufficient=ach_achieved >= req.target_ach,
        filter_life_weeks=filter_life_weeks,
        estimated_cost_inr=diy_cost,
        commercial_purifier_equiv_cost_inr=commercial_cost,
        actionable_tips=tips,
    )


def calculate_respiratory_rate(age: int) -> float:
    """Returns resting minute volume (m³/hr) as an epidemiological function of age."""
    if age <= 2:
        return 0.35
    if age <= 6:
        return 0.45
    if age <= 12:
        return 0.60
    if age <= 65:
        return 0.75
    return 0.65


def aqi_to_pm25(aqi: int) -> float:
    """Converts regulatory Indian National AQI into ambient PM2.5 mass concentration (µg/m³)."""
    clamped_aqi = max(0, aqi)
    for upper, base, offset, num, den in AQI_BREAKPOINTS:
        if clamped_aqi <= upper:
            return base + (clamped_aqi - offset) * (num / den)
    return 350.5 + (clamped_aqi - 401) * (150.0 / 99.0)


def estimate_advisory_dosimetry(aqi: int) -> tuple[float, float]:
    """Computes standardized avoided PM2.5 dose (µg) and cigarette equivalence for guidance cards."""
    pm25 = max(aqi * 0.95, 10.0)
    dose_avoided = round(pm25 * 0.45 * 2.5, 1)
    cigs_saved = round(dose_avoided / PM25_UG_PER_CIGARETTE, 2)
    return dose_avoided, cigs_saved


def _calculate_combined_mitigation(actions_taken: list[str]) -> float:
    """Computes compounding indoor particulate reduction factor from active defensive measures."""
    mitigation = 0.0
    for act in actions_taken:
        weight = ACTION_WEIGHTS.get(act, 0.08)
        mitigation = mitigation + weight * (1.0 - mitigation)
    return mitigation


def _classify_vulnerability_tier(member: FamilyMember) -> str:
    """Categorizes pulmonary clinical vulnerability based on medical history and age."""
    if member.is_asthmatic or member.is_pregnant:
        return "High Vulnerability"
    if member.age <= 5 or member.age >= 68:
        return "Severe Pediatric/Geriatric"
    return "Standard"


def _calculate_member_dosimetry(
    member: FamilyMember,
    pm25_conc: float,
    baseline_indoor_factor: float,
    mitigated_indoor_factor: float,
    outdoor_mask_factor: float,
) -> MemberImpact:
    """Calculates inhaled, mitigated, and alveolar particulate mass for an individual household member."""
    resp_rate = calculate_respiratory_rate(member.age)
    outdoor_hrs = member.daily_outdoor_hours
    indoor_hrs = max(0.0, 24.0 - outdoor_hrs)

    baseline_dose = (outdoor_hrs * resp_rate * pm25_conc) + (
        indoor_hrs * resp_rate * (pm25_conc * baseline_indoor_factor)
    )
    mitigated_dose = (outdoor_hrs * resp_rate * (pm25_conc * outdoor_mask_factor)) + (
        indoor_hrs * resp_rate * (pm25_conc * mitigated_indoor_factor)
    )

    avoided_ug = max(0.0, baseline_dose - mitigated_dose)
    cigs_saved = round(avoided_ug / PM25_UG_PER_CIGARETTE, 1)
    alveolar_deposit = round(avoided_ug * ALVEOLAR_DEPOSITION_FRACTION, 1)

    return MemberImpact(
        member_name=member.name,
        age=member.age,
        vulnerability_tier=_classify_vulnerability_tier(member),
        baseline_inhaled_ug=round(baseline_dose, 1),
        mitigated_inhaled_ug=round(mitigated_dose, 1),
        avoided_inhaled_ug=round(avoided_ug, 1),
        cigarettes_equivalent_avoided=cigs_saved,
        deep_alveolar_deposit_avoided_ug=alveolar_deposit,
    )


CARBON_ACTION_SAVINGS_KG: dict[str, float] = {
    "carpool_transit": 3.2,
    "zero_burn_heating": 2.8,
    "inversion_timed_vent": 0.4,
}


def _calculate_carbon_avoidance(actions_taken: list[str]) -> float:
    """Estimates daily avoided greenhouse gas (CO2) emissions in kilograms."""
    return round(sum(val for key, val in CARBON_ACTION_SAVINGS_KG.items() if key in actions_taken), 1)


def _evaluate_hazard_levels(aqi: int, exposure_pct: float) -> tuple[str, str]:
    """Determines comparative pulmonary hazard tiers before and after mitigations."""
    if aqi > 380:
        return (
            "Hazardous / Emergency Infiltration",
            "Moderate Shielded / Acceptable IAQ" if exposure_pct > 50 else "Poor Shielding",
        )
    if aqi > 250:
        return (
            "Severe Chronic Stress",
            "Cleaned Breathing Zone" if exposure_pct > 40 else "Sub-optimal Protection",
        )
    return "Unhealthy Atmospheric Burden", "Safe Household Microclimate"


def _get_baseline_indoor_factor(sealing: str) -> float:
    """Returns baseline infiltration multiplier based on dwelling window sealing."""
    return POOR_SEALING_FACTOR if sealing == "Poor (Visible Gaps)" else MODERATE_SEALING_FACTOR


def _build_health_takeaway_text(total_avoided_ug: float, total_cigs_saved: float, co2_kg: float) -> str:
    """Formats clinical and ecological impact summary string."""
    return (
        f"Your household prevented an estimated {round(total_avoided_ug, 0):,.0f} µg of PM2.5 from entering family lungs today, "
        f"equivalent to saving your family from smoking {total_cigs_saved} toxic cigarettes. "
        f"Your sustainable commute and heating choices also avoided {co2_kg} kg of CO2 emissions!"
    )


def _calculate_outdoor_mask_factor(actions_taken: list[str]) -> float:
    """Returns inhaled particulate transmission factor for transit commute."""
    return 0.30 if "n95_commute" in actions_taken else 1.0


def _build_members_breakdown(
    members: list[FamilyMember],
    pm25_conc: float,
    baseline_factor: float,
    mitigated_factor: float,
    mask_factor: float,
) -> list[MemberImpact]:
    """Generates per-member respiratory dosimetry and avoided toxic mass."""
    return [
        _calculate_member_dosimetry(
            member=m,
            pm25_conc=pm25_conc,
            baseline_indoor_factor=baseline_factor,
            mitigated_indoor_factor=mitigated_factor,
            outdoor_mask_factor=mask_factor,
        )
        for m in members
    ]


def compute_health_impact(req: HealthImpactRequest) -> HealthImpactResponse:
    """Calculates household respiratory particulate dosimetry, cigarettes saved, and CO2 reduction."""
    profile = req.profile
    aqi = profile.aqi_override or req.current_aqi
    pm25_conc = aqi_to_pm25(aqi)

    combined_mitigation = _calculate_combined_mitigation(req.actions_taken)
    baseline_indoor_factor = _get_baseline_indoor_factor(profile.window_sealing)
    mitigated_indoor_factor = baseline_indoor_factor * (1.0 - combined_mitigation)
    outdoor_mask_factor = _calculate_outdoor_mask_factor(req.actions_taken)

    members_breakdown = _build_members_breakdown(
        profile.members, pm25_conc, baseline_indoor_factor, mitigated_indoor_factor, outdoor_mask_factor
    )

    total_avoided_ug = sum(m.avoided_inhaled_ug for m in members_breakdown)
    total_cigs_saved = round(sum(m.cigarettes_equivalent_avoided for m in members_breakdown), 1)
    co2_kg = _calculate_carbon_avoidance(req.actions_taken)
    exposure_pct = round(min(88.0, combined_mitigation * 100), 1)
    hazard_before, hazard_after = _evaluate_hazard_levels(aqi, exposure_pct)
    takeaway = _build_health_takeaway_text(total_avoided_ug, total_cigs_saved, co2_kg)

    return HealthImpactResponse(
        household_avoided_pm25_ug=round(total_avoided_ug, 1),
        cigarettes_equivalent_saved_total=total_cigs_saved,
        co2_kg_avoided_daily=co2_kg,
        exposure_reduction_pct=exposure_pct,
        lung_hazard_index_before=hazard_before,
        lung_hazard_index_after=hazard_after,
        members_breakdown=members_breakdown,
        key_takeaway=takeaway,
    )
