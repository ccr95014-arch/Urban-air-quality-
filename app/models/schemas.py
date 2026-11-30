from pydantic import BaseModel, Field


class FamilyMember(BaseModel):
    id: str
    name: str
    age: int
    is_asthmatic: bool = False
    is_pregnant: bool = False
    has_cardiac_issue: bool = False
    is_outdoor_worker_or_student: bool = False
    daily_outdoor_hours: float = 2.0


class HouseholdProfile(BaseModel):
    city: str = "Delhi-NCR"
    aqi_override: int | None = None
    housing_type: str = "Apartment (Mid/High-Rise)"  # "Ground Floor Standalone", "Apartment", "Slum/Informal Dwelling"
    floor_level: int = 4
    window_sealing: str = "Moderate"  # "Poor (Visible Gaps)", "Moderate", "Tight (Double Glazed)"
    cooking_fuel: str = "LPG / Induction"  # "LPG / Induction", "Biomass / Kerosene", "Open Kitchen / Poor Exhaust"
    has_air_purifier: bool = False
    purifier_type: str = "None"  # "None", "Commercial HEPA", "DIY Box Fan", "Both"
    room_area_sqft: float = 250.0
    ceiling_height_ft: float = 9.5
    members: list[FamilyMember] = []


class CADRCalculationRequest(BaseModel):
    room_length_ft: float = 16.0
    room_width_ft: float = 14.0
    ceiling_height_ft: float = 9.5
    fan_cfm: float = 450.0
    filter_type: str = "MERV-13"  # "HEPA-H13", "MERV-13", "MERV-11"
    num_filters: int = 4  # for Corsi-Rosenthal box: 4 or 5 filters; 1 for single flat attachment
    target_ach: float = 5.0  # Air Changes per Hour (5 ACH recommended for high pollution)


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
    action_id: str
    action_name: str
    category: str  # "Routine", "Ventilation", "Purification", "Commute", "Heating"
    adherence_pct: float = 100.0


class HealthImpactRequest(BaseModel):
    profile: HouseholdProfile
    current_aqi: int
    actions_taken: list[str] = []  # list of action IDs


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
    message: str
    profile: HouseholdProfile
    current_aqi: int
    conversation_history: list[dict[str, str]] = []
    image_base64: str | None = None
    language: str = "en"  # "en" or "hi"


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
    tool_calls_executed: list[str] = []


class VisionAuditRequest(BaseModel):
    image_base64: str
    audit_type: str = "room"  # "room" (indoor) or "smog" (outdoor visibility)
    room_notes: str | None = None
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
    outdoor_aqi: int = 428
    window_sealing: str = "Moderate"  # "Poor (Visible Gaps)", "Moderate", "Tight (Double Glazed)"
    cooking_style: str = "Open Frying / Gas"  # "Open Frying / Gas", "Induction with Closed Doors"
    has_diy_purifier: bool = True
    delay_commute_hours: float = 0.0  # 0.0 to 3.0 hours delay past inversion peak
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
    room_length_ft: float = 16.0
    room_width_ft: float = 14.0
    ceiling_height_ft: float = 9.5
    outdoor_aqi: int = 428
    sealing_quality: str = "Moderate"
    purifier_cadr: float = 380.0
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
    query_text: str
    current_aqi: int = 428
    household_city: str = "Delhi-NCR"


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
    subtasks: list[TrackerSubtask] = []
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
