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

class AIChatResponse(BaseModel):
    reply: str
    emergency_level: str # "Normal", "Warning", "Severe", "Hazardous"
    action_checklist: List[str]
    scientific_rationale: str
    suggested_followups: List[str]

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
