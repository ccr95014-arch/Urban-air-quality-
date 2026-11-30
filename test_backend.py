"""
Unit and Integration Tests for Nirmala Amritvayu (निर्मला अमृतवायु).
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.models.schemas import (
    CADRCalculationRequest,
    DigitalTwinRequest,
    FamilyMember,
    HealthImpactRequest,
    HindiVoiceRequest,
    HouseholdProfile,
    IAQHacksResponse,
    SustainableAlternativesResponse,
    TailoredRoutineResponse,
    WhatIfRequest,
)
from app.models.scientific_math import (
    calculate_cadr,
    calculate_safe_routes,
    compute_health_impact,
    generate_iaq_hacks,
    generate_sustainable_alternatives,
    generate_tailored_routine,
    get_multi_agent_status,
    process_hindi_voice_query,
    simulate_digital_twin,
    simulate_what_if,
)


def test_cadr_calculation():
    print("Testing CADR Calculation Engine...")
    req = CADRCalculationRequest(
        room_length_ft=16.0,
        room_width_ft=14.0,
        ceiling_height_ft=9.5,
        fan_cfm=450.0,
        filter_type="MERV-13",
        num_filters=4,
        target_ach=5.0,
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
            FamilyMember(id="2", name="Anita", age=35, is_asthmatic=False, daily_outdoor_hours=3.0),
        ],
    )
    req = HealthImpactRequest(
        profile=profile,
        current_aqi=420,
        actions_taken=["diy_purifier", "window_seal_hacks", "inversion_timed_vent", "n95_commute"],
    )
    res = compute_health_impact(req)
    assert res.household_avoided_pm25_ug > 500.0
    assert res.cigarettes_equivalent_saved_total > 1.0
    assert res.exposure_reduction_pct > 50.0
    print(
        f"✓ Health Impact Validated: Avoided {res.household_avoided_pm25_ug} µg PM2.5, {res.cigarettes_equivalent_saved_total} cigs saved"
    )


def test_what_if_simulator():
    print("Testing What-If Pollution Scenario Simulator...")
    req = WhatIfRequest(
        outdoor_aqi=450,
        window_sealing="Tight (Double Glazed)",
        cooking_style="Induction with Closed Doors",
        has_diy_purifier=True,
        delay_commute_hours=2.0,
        use_n95=True,
    )
    res = simulate_what_if(req)
    assert res.simulated_indoor_pm25 < res.baseline_indoor_pm25
    assert res.indoor_reduction_pct > 50.0
    assert res.daily_inhaled_ug_avoided > 1000.0
    print(
        f"✓ What-If Simulator Validated: {res.indoor_reduction_pct}% indoor cut, {res.daily_inhaled_ug_avoided} µg avoided"
    )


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
        purifier_running=True,
    )
    res = simulate_digital_twin(req)
    assert res.ach_achieved > 5.0
    assert len(res.trajectory) == 13
    assert res.steady_state_pm25 < res.initial_indoor_pm25
    print(
        f"✓ Digital Twin Validated: Room cleans in ~{res.minutes_to_clean} mins down to {res.steady_state_pm25} µg/m³"
    )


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


def test_tailored_routine():
    print("Testing Tailored Routine Generator...")
    res = generate_tailored_routine("Delhi-NCR", 420)
    assert isinstance(res, TailoredRoutineResponse)
    assert len(res.schedule) == 6
    assert res.total_daily_ug_avoided > 0
    assert res.cigarettes_equivalent_saved > 0
    assert "12:30 PM" in res.golden_ventilation_window
    print(
        f"✓ Routine Validated: {res.total_daily_ug_avoided} µg PM2.5 avoided ({res.cigarettes_equivalent_saved} cigs)."
    )


def test_iaq_hacks():
    print("Testing IAQ Hacks Generator...")
    res = generate_iaq_hacks(250.0, 420)
    assert isinstance(res, IAQHacksResponse)
    assert len(res.hacks) == 4
    assert res.projected_clean_indoor_pm25 < res.current_indoor_pm25
    assert any(h.id == "hack_corsi_box" for h in res.hacks)
    assert any(h.id == "hack_shroud" for h in res.hacks)
    print(f"✓ IAQ Hacks Validated: Indoor PM2.5 drops to {res.projected_clean_indoor_pm25} µg/m³.")


def test_sustainable_alternatives():
    print("Testing Sustainable Alternatives Generator...")
    res = generate_sustainable_alternatives("Delhi-NCR", 420)
    assert isinstance(res, SustainableAlternativesResponse)
    assert len(res.options) == 4
    assert res.total_co2_kg_saved_potential > 0
    assert res.total_pm25_ug_saved_potential > 0
    print(f"✓ Sustainable Alternatives Validated: Saved {res.total_co2_kg_saved_potential} kg CO2.")


def test_genai_agent_tools():
    print("Testing GenAI Agent Function Tools...")
    from app.ai.gemini_client import (
        tool_calculate_cadr,
        tool_calculate_dosimetry,
        tool_compare_transit,
        tool_get_ventilation_window,
        tool_recommend_iaq_hacks,
    )

    cadr_out = tool_calculate_cadr(250.0, 450.0, has_shroud=True)
    assert "CADR:" in cadr_out and "+22% Active" in cadr_out

    dosim_out = tool_calculate_dosimetry(400, 2.0, 30, False)
    assert "Inhaled:" in dosim_out and "Alveolar" in dosim_out

    vent_out = tool_get_ventilation_window("Delhi-NCR", 420)
    assert "12:30 PM - 03:30 PM" in vent_out

    transit_out = tool_compare_transit("Dwarka", "Connaught Place", 420)
    assert "Best Route:" in transit_out

    hacks_out = tool_recommend_iaq_hacks(250.0, 420)
    assert "Corsi-Rosenthal" in hacks_out
    print("✓ All 5 GenAI Function Tools Validated.")


if __name__ == "__main__":
    test_cadr_calculation()
    test_health_impact_calculation()
    test_what_if_simulator()
    test_safe_routes()
    test_digital_twin()
    test_multi_agent_system()
    test_hindi_voice_assist()
    test_tailored_routine()
    test_iaq_hacks()
    test_sustainable_alternatives()
    test_genai_agent_tools()
    print("\n🎉 ALL ADVANCED NIRMALA AMRITVAYU SUITES PASSED CLEANLY!")
