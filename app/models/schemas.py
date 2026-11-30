"""
Strongly-Typed Pydantic v2 Domain Schemas for Nirmala Amritvayu (निर्मला अमृतवायु).
Enforces structural contracts, payload boundaries, and safe defaults across all API boundaries.
"""

from typing import Literal

from pydantic import BaseModel, Field


class FamilyMember(BaseModel):
    """Profile describing a single household member's respiratory risk profile."""

    id: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=80)
    age: int = Field(..., ge=0, le=120)
    is_asthmatic: bool = False
    is_pregnant: bool = False
    has_cardiac_issue: bool = False
    is_outdoor_worker_or_student: bool = False
    daily_outdoor_hours: float = Field(default=2.0, ge=0.0, le=24.0)


class HouseholdProfile(BaseModel):
    """Household dwelling, envelope sealing, and inhabitant configuration."""

    city: str = Field(default="Delhi-NCR", min_length=1, max_length=80)
    aqi_override: int | None = Field(default=None, ge=0, le=1500)
    housing_type: str = Field(default="Apartment (Mid/High-Rise)", max_length=80)
    floor_level: int = Field(default=4, ge=0, le=120)
    window_sealing: str = Field(default="Moderate", max_length=80)
    cooking_fuel: str = Field(default="LPG / Induction", max_length=80)
    has_air_purifier: bool = False
    purifier_type: str = Field(default="None", max_length=60)
    room_area_sqft: float = Field(default=250.0, ge=10.0, le=10000.0)
    ceiling_height_ft: float = Field(default=9.5, ge=5.0, le=30.0)
    members: list[FamilyMember] = Field(default_factory=list, max_length=20)


class CADRCalculationRequest(BaseModel):
    """Room dimensions and fan-filter specifications for CADR sizing."""

    room_length_ft: float = Field(default=16.0, le=500.0)
    room_width_ft: float = Field(default=14.0, le=500.0)
    ceiling_height_ft: float = Field(default=9.5, le=100.0)
    fan_cfm: float = Field(default=450.0, le=10000.0)
    filter_type: str = Field(default="MERV-13", max_length=40)
    num_filters: int = Field(default=4, le=24)
    target_ach: float = Field(default=5.0, le=50.0)


class CADRCalculationResponse(BaseModel):
    room_volume_cuft: float
    room_area_sqft: float
    required_cadr: float
    estimated_cadr: float
    ach_achieved: float
    rating: str
    is_sufficient: bool
    filter_life_weeks: int
    estimated_cost_inr: float
    commercial_purifier_equiv_cost_inr: float
    actionable_tips: list[str]


class ActionLog(BaseModel):
    action_id: str = Field(..., max_length=64)
    action_name: str = Field(..., max_length=120)
    category: str = Field(..., max_length=64)
    adherence_pct: float = Field(default=100.0, ge=0.0, le=100.0)


class HealthImpactRequest(BaseModel):
    profile: HouseholdProfile
    current_aqi: int = Field(..., le=1500)
    actions_taken: list[str] = Field(default_factory=list, max_length=50)


class MemberImpact(BaseModel):
    member_name: str
    age: int
    vulnerability_tier: str
    baseline_inhaled_ug: float
    mitigated_inhaled_ug: float
    avoided_inhaled_ug: float
    cigarettes_equivalent_avoided: float
    deep_alveolar_deposit_avoided_ug: float


class HealthImpactResponse(BaseModel):
    household_avoided_pm25_ug: float
    cigarettes_equivalent_saved_total: float
    co2_kg_avoided_daily: float
    exposure_reduction_pct: float
    lung_hazard_index_before: str
    lung_hazard_index_after: str
    members_breakdown: list[MemberImpact]
    key_takeaway: str


class AIChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    profile: HouseholdProfile
    current_aqi: int = Field(..., ge=0, le=1500)
    conversation_history: list[dict[str, str]] = Field(default_factory=list, max_length=20)
    image_base64: str | None = None
    language: Literal["en", "hi"] = "en"


class AIChatResponse(BaseModel):
    reply: str
    emergency_level: str  # "Normal", "Warning", "Severe", "Hazardous"
    action_checklist: list[str]
    scientific_rationale: str
    suggested_followups: list[str]
    hindi_reply: str | None = None
    pm25_avoided_ug: float = 0.0
    cigarettes_saved: float = 0.0
    golden_ventilation_window: str | None = None
    tool_calls_executed: list[str] = Field(default_factory=list)


class VisionAuditRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)
    audit_type: Literal["room", "smog"] = "room"
    room_notes: str | None = Field(default=None, max_length=500)
    profile: HouseholdProfile | None = None


class VisionAuditResponse(BaseModel):
    audit_type: str
    smog_or_risk_level: str
    detected_elements: list[str]
    critical_vulnerabilities: list[str]
    actionable_fixes: list[str]
    estimated_indoor_aqi_impact: str
    diy_suggestions: list[str]


# ================= NEW ADVANCED MODULE SCHEMAS =================


class AgentStatus(BaseModel):
    id: str
    name: str
    hindi_name: str
    role: str
    domain: str
    status: str  # "Active", "Analyzing", "Standby"
    confidence_pct: int
    latest_insight: str
    icon: str


class MultiAgentCommandResponse(BaseModel):
    orchestrator_summary: str
    consensus_threat_level: str
    agents: list[AgentStatus]
    reasoning_traces: list[str]


class WhatIfRequest(BaseModel):
    outdoor_aqi: int = Field(default=428, le=1500)
    window_sealing: str = Field(default="Moderate", max_length=80)
    cooking_style: str = Field(default="Open Frying / Gas", max_length=80)
    has_diy_purifier: bool = True
    delay_commute_hours: float = Field(default=0.0, ge=0.0, le=12.0)
    use_n95: bool = True
    active_burning_nearby: bool = False


class WhatIfResponse(BaseModel):
    baseline_indoor_pm25: float
    simulated_indoor_pm25: float
    indoor_reduction_pct: float
    daily_inhaled_ug_avoided: float
    cigarettes_saved_daily: float
    hazard_level_before: str
    hazard_level_after: str
    action_feedback: list[str]


class RouteOption(BaseModel):
    id: str
    name: str
    transit_type: str  # "Highway", "Tree Canopy Sub-Arterial", "Metro / Clean Rail"
    distance_km: float
    duration_mins: int
    average_pm25: float
    inhaled_pm25_ug: float
    co2_kg: float
    exposure_tier: str  # "High Exposure Risk", "Moderate Exposure", "Shielded / Minimal"
    n95_required: bool


class RouteNavigationResponse(BaseModel):
    origin: str
    destination: str
    outdoor_ambient_aqi: int
    routes: list[RouteOption]
    recommended_route_id: str
    cleanest_route_savings_ug: float
    transit_advisory: str


class DigitalTwinRequest(BaseModel):
    room_length_ft: float = Field(default=16.0, le=500.0)
    room_width_ft: float = Field(default=14.0, le=500.0)
    ceiling_height_ft: float = Field(default=9.5, le=100.0)
    outdoor_aqi: int = Field(default=428, le=1500)
    sealing_quality: str = Field(default="Moderate", max_length=80)
    purifier_cadr: float = Field(default=380.0, le=10000.0)
    purifier_running: bool = True


class TrajectoryPoint(BaseModel):
    minute: int
    indoor_pm25: float
    cleanliness_pct: float


class DigitalTwinResponse(BaseModel):
    room_volume_cuft: float
    initial_indoor_pm25: float
    current_indoor_pm25: float
    steady_state_pm25: float
    ach_achieved: float
    minutes_to_clean: int
    trajectory: list[TrajectoryPoint]
    air_quality_verdict: str


class HindiVoiceRequest(BaseModel):
    query_text: str = Field(default="", max_length=1000)
    current_aqi: int = Field(default=428, ge=0, le=1500)
    household_city: str = Field(default="Delhi-NCR", min_length=1, max_length=80)


class HindiVoiceResponse(BaseModel):
    hindi_reply: str
    english_translation: str
    suggested_actions_hindi: list[str]
    tts_text_hindi: str


class TrackerSubtask(BaseModel):
    text: str
    completed: bool = False


class TrackerTask(BaseModel):
    id: int
    title: str
    category: str
    priority: str
    status: str
    tabLink: str | None = None
    description: str
    subtasks: list[TrackerSubtask] = Field(default_factory=list)
    lastUpdated: str


class TrackerStatusResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    not_started_tasks: int
    percentage: int
    tasks: list[TrackerTask]


class SafeRouteRequest(BaseModel):
    origin: str = Field(default="Dwarka Sector 12", min_length=1, max_length=100)
    destination: str = Field(default="Connaught Place", min_length=1, max_length=100)
    aqi: int = Field(default=428, ge=10, le=1500)


class SetApiKeyRequest(BaseModel):
    api_key: str = Field(..., min_length=5, max_length=256)


class HealthCheckResponse(BaseModel):
    status: str
    app: str
    version: str
    environment: str
    gemini_configured: bool
    uptime_seconds: float
    subsystems: dict[str, str]


# ================= GENAI ROUTINES, IAQ HACKS & SUSTAINABLE ALTERNATIVES =================


class TailoredRoutineSlot(BaseModel):
    time_range: str
    activity_type: str
    smog_inversion_status: str
    low_emission_recommendation: str
    ventilation_status: str
    avoided_inhalation_ug: float


class TailoredRoutineResponse(BaseModel):
    city: str
    current_aqi: int
    daily_inversion_summary: str
    golden_ventilation_window: str
    schedule: list[TailoredRoutineSlot]
    total_daily_ug_avoided: float
    cigarettes_equivalent_saved: float
    takeaway_advice: str


class IAQHackItem(BaseModel):
    id: str
    title: str
    hindi_title: str
    cost_inr: float
    efficiency_boost_pct: float
    pm25_reduction_pct: float
    physics_mechanism: str
    action_steps: list[str]


class IAQHacksResponse(BaseModel):
    room_area_sqft: float
    current_indoor_pm25: float
    projected_clean_indoor_pm25: float
    primary_cadr_hack: str
    hacks: list[IAQHackItem]
    scientific_rationale: str


class SustainableOption(BaseModel):
    category: str
    conventional_choice: str
    sustainable_alternative: str
    pm25_avoided_ug: float
    co2_kg_saved: float
    impact_explanation: str


class SustainableAlternativesResponse(BaseModel):
    city: str
    current_aqi: int
    total_co2_kg_saved_potential: float
    total_pm25_ug_saved_potential: float
    options: list[SustainableOption]
    community_synergy_tip: str
