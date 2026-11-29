from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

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
    aqi_override: Optional[int] = None
    housing_type: str = "Apartment (Mid/High-Rise)" # "Ground Floor Standalone", "Apartment", "Slum/Informal Dwelling"
    floor_level: int = 4
    window_sealing: str = "Moderate" # "Poor (Visible Gaps)", "Moderate", "Tight (Double Glazed)"
    cooking_fuel: str = "LPG / Induction" # "LPG / Induction", "Biomass / Kerosene", "Open Kitchen / Poor Exhaust"
    has_air_purifier: bool = False
    purifier_type: str = "None" # "None", "Commercial HEPA", "DIY Box Fan", "Both"
    room_area_sqft: float = 250.0
    ceiling_height_ft: float = 9.5
    members: List[FamilyMember] = []

class CADRCalculationRequest(BaseModel):
    room_length_ft: float = 16.0
    room_width_ft: float = 14.0
    ceiling_height_ft: float = 9.5
    fan_cfm: float = 450.0
    filter_type: str = "MERV-13" # "HEPA-H13", "MERV-13", "MERV-11"
    num_filters: int = 4 # for Corsi-Rosenthal box: 4 or 5 filters; 1 for single flat attachment
    target_ach: float = 5.0 # Air Changes per Hour (5 ACH recommended for high pollution)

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
    actionable_tips: List[str]

class ActionLog(BaseModel):
    action_id: str
    action_name: str
    category: str # "Routine", "Ventilation", "Purification", "Commute", "Heating"
    adherence_pct: float = 100.0

class HealthImpactRequest(BaseModel):
    profile: HouseholdProfile
    current_aqi: int
    actions_taken: List[str] = [] # list of action IDs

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
    members_breakdown: List[MemberImpact]
    key_takeaway: str

class AIChatRequest(BaseModel):
    message: str
    profile: HouseholdProfile
    current_aqi: int
    conversation_history: List[Dict[str, str]] = []
    image_base64: Optional[str] = None
    language: str = "en" # "en" or "hi"

class AIChatResponse(BaseModel):
    reply: str
    emergency_level: str # "Normal", "Warning", "Severe", "Hazardous"
    action_checklist: List[str]
    scientific_rationale: str
    suggested_followups: List[str]
    hindi_reply: Optional[str] = None

class VisionAuditRequest(BaseModel):
    image_base64: str
    audit_type: str = "room" # "room" (indoor) or "smog" (outdoor visibility)
    room_notes: Optional[str] = None
    profile: Optional[HouseholdProfile] = None

class VisionAuditResponse(BaseModel):
    audit_type: str
    smog_or_risk_level: str
    detected_elements: List[str]
    critical_vulnerabilities: List[str]
    actionable_fixes: List[str]
    estimated_indoor_aqi_impact: str
    diy_suggestions: List[str]

# ================= NEW ADVANCED MODULE SCHEMAS =================

class AgentStatus(BaseModel):
    id: str
    name: str
    hindi_name: str
    role: str
    domain: str
    status: str # "Active", "Analyzing", "Standby"
    confidence_pct: int
    latest_insight: str
    icon: str

class MultiAgentCommandResponse(BaseModel):
    orchestrator_summary: str
    consensus_threat_level: str
    agents: List[AgentStatus]
    reasoning_traces: List[str]

class WhatIfRequest(BaseModel):
    outdoor_aqi: int = 428
    window_sealing: str = "Moderate" # "Poor (Visible Gaps)", "Moderate", "Tight (Double Glazed)"
    cooking_style: str = "Open Frying / Gas" # "Open Frying / Gas", "Induction with Closed Doors"
    has_diy_purifier: bool = True
    delay_commute_hours: float = 0.0 # 0.0 to 3.0 hours delay past inversion peak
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
    action_feedback: List[str]

class RouteOption(BaseModel):
    id: str
    name: str
    transit_type: str # "Highway", "Tree Canopy Sub-Arterial", "Metro / Clean Rail"
    distance_km: float
    duration_mins: int
    average_pm25: float
    inhaled_pm25_ug: float
    co2_kg: float
    exposure_tier: str # "High Exposure Risk", "Moderate Exposure", "Shielded / Minimal"
    n95_required: bool

class RouteNavigationResponse(BaseModel):
    origin: str
    destination: str
    outdoor_ambient_aqi: int
    routes: List[RouteOption]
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
    trajectory: List[TrajectoryPoint]
    air_quality_verdict: str

class HindiVoiceRequest(BaseModel):
    query_text: str
    current_aqi: int = 428
    household_city: str = "Delhi-NCR"

class HindiVoiceResponse(BaseModel):
    hindi_reply: str
    english_translation: str
    suggested_actions_hindi: List[str]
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
    tabLink: Optional[str] = None
    description: str
    subtasks: List[TrackerSubtask] = []
    lastUpdated: str

class TrackerStatusResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    not_started_tasks: int
    percentage: int
    tasks: List[TrackerTask]

