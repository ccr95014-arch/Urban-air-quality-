"""
Unit and Integration Tests for PranaRakshak / Vayu-Rakshak (प्राणरक्षक / वायु-रक्षक).
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.models.schemas import (
    CADRCalculationRequest, HouseholdProfile, FamilyMember,
    HealthImpactRequest, AIChatRequest, VisionAuditRequest,
    WhatIfRequest, DigitalTwinRequest, HindiVoiceRequest
)
from app.models.scientific_math import (
    calculate_cadr, compute_health_impact, calculate_respiratory_rate,
    simulate_what_if, calculate_safe_routes, simulate_digital_twin,
    get_multi_agent_status, process_hindi_voice_query
)
from app.models.aqi_data import (
    CITY_AQI_PRESETS, get_hourly_forecast
)
from app.ai.fallback_engine import FallbackAIEngine

def test_cadr_calculation():
    print("Testing CADR Calculation Engine...")
    req = CADRCalculationRequest(
        room_length_ft=16.0,
        room_width_ft=14.0,
        ceiling_height_ft=9.5,
        fan_cfm=450.0,
        filter_type="MERV-13",
        num_filters=4,
        target_ach=5.0
    )
    res = calculate_cadr(req)
    assert res.room_volume_cuft == 2128.0
    assert res.estimated_cadr > 300
    assert res.ach_achieved > 5.0
    assert res.is_sufficient is True
    print(f"✓ CADR Math Validated: {res.estimated_cadr} CFM, {res.ach_achieved} ACH, Cost: ₹{res.estimated_cost_inr}")

def test_health_impact_calculation():
    print("Testing Health Impact & Dosimetry Engine...")
    profile = HouseholdProfile(
        city="Delhi-NCR",
        aqi_override=420,
        members=[
            FamilyMember(id="1", name="Rohan", age=5, is_asthmatic=True, daily_outdoor_hours=2.0),
            FamilyMember(id="2", name="Anita", age=35, is_asthmatic=False, daily_outdoor_hours=3.0)
        ]
    )
    req = HealthImpactRequest(
        profile=profile,
        current_aqi=420,
        actions_taken=["diy_purifier", "window_seal_hacks", "inversion_timed_vent", "n95_commute"]
    )
    res = compute_health_impact(req)
    assert res.household_avoided_pm25_ug > 500.0
    assert res.cigarettes_equivalent_saved_total > 1.0
    assert res.exposure_reduction_pct > 50.0
    print(f"✓ Health Impact Validated: Avoided {res.household_avoided_pm25_ug} µg PM2.5, {res.cigarettes_equivalent_saved_total} cigs saved")

def test_what_if_simulator():
    print("Testing What-If Pollution Scenario Simulator...")
    req = WhatIfRequest(
        outdoor_aqi=450,
        window_sealing="Tight (Double Glazed)",
        cooking_style="Induction with Closed Doors",
        has_diy_purifier=True,
        delay_commute_hours=2.0,
        use_n95=True
    )
    res = simulate_what_if(req)
    assert res.simulated_indoor_pm25 < res.baseline_indoor_pm25
    assert res.indoor_reduction_pct > 50.0
    assert res.daily_inhaled_ug_avoided > 1000.0
    print(f"✓ What-If Simulator Validated: {res.indoor_reduction_pct}% indoor cut, {res.daily_inhaled_ug_avoided} µg avoided")

def test_safe_routes():
    print("Testing AI Safe Route Navigator...")
    res = calculate_safe_routes("Dwarka", "Connaught Place", 430)
    assert len(res.routes) == 3
    assert res.recommended_route_id == "route_metro"
    assert res.cleanest_route_savings_ug > 0
    print(f"✓ Route Navigator Validated: Metro saves {res.cleanest_route_savings_ug} µg PM2.5 over Highway")

def test_digital_twin():
    print("Testing Indoor Air Quality Digital Twin...")
    req = DigitalTwinRequest(
        room_length_ft=16.0,
        room_width_ft=14.0,
        ceiling_height_ft=9.5,
        outdoor_aqi=425,
        sealing_quality="Moderate",
        purifier_cadr=380.0,
        purifier_running=True
    )
    res = simulate_digital_twin(req)
    assert res.ach_achieved > 5.0
    assert len(res.trajectory) == 13
    assert res.steady_state_pm25 < res.initial_indoor_pm25
    print(f"✓ Digital Twin Validated: Room cleans in ~{res.minutes_to_clean} mins down to {res.steady_state_pm25} µg/m³")

def test_multi_agent_system():
    print("Testing Multi-Agent Command Centre...")
    res = get_multi_agent_status(435, "Delhi-NCR")
    assert len(res.agents) == 7
    assert any(a.id == "agent_orchestrator" for a in res.agents)
    assert any(a.id == "agent_pediatric" for a in res.agents)
    assert len(res.reasoning_traces) > 0
    print(f"✓ Multi-Agent System Validated: Orchestrator + 6 Specialists Active, Threat: {res.consensus_threat_level}")

def test_hindi_voice_assist():
    print("Testing Hindi Voice Assistant...")
    req = HindiVoiceRequest(query_text="क्या बच्चों को आज बाहर खेलने भेजें?", current_aqi=440)
    res = process_hindi_voice_query(req)
    assert "नमस्ते" in res.hindi_reply or "बच्चों" in res.hindi_reply
    assert len(res.suggested_actions_hindi) > 0
    print("✓ Hindi Voice Assistant Validated.")

if __name__ == "__main__":
    test_cadr_calculation()
    test_health_impact_calculation()
    test_what_if_simulator()
    test_safe_routes()
    test_digital_twin()
    test_multi_agent_system()
    test_hindi_voice_assist()
    print("\n🎉 ALL ADVANCED PRANARAKSHAK SUITES PASSED CLEANLY!")
