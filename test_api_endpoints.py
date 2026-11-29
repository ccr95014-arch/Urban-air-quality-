"""
Direct async integration tests for FastAPI endpoint functions.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.main import (
    api_cadr_calculate,
    api_chat,
    api_digital_twin_simulate,
    api_health_impact,
    api_hindi_voice_assist,
    api_multi_agent_status,
    api_safe_routes,
    api_status,
    api_tracker_status,
    api_what_if_simulate,
    get_city_presets,
    get_inversion_curve,
)
from app.models.schemas import (
    AIChatRequest,
    CADRCalculationRequest,
    DigitalTwinRequest,
    HealthImpactRequest,
    HindiVoiceRequest,
    HouseholdProfile,
    WhatIfRequest,
)


async def run_direct_tests():
    print("Testing API endpoints directly...")

    # 1. Presets
    res_presets = await get_city_presets()
    assert res_presets.status_code == 200
    print("✓ get_city_presets() returned 200")

    # 2. Inversion Forecast
    res_curve = await get_inversion_curve(aqi=420)
    assert res_curve.status_code == 200
    print("✓ get_inversion_curve() returned 200")

    # 3. CADR Calculate
    req_cadr = CADRCalculationRequest(
        room_length_ft=16.0,
        room_width_ft=14.0,
        ceiling_height_ft=9.5,
        fan_cfm=450.0,
        filter_type="MERV-13",
        num_filters=4,
    )
    res_cadr = await api_cadr_calculate(req_cadr)
    assert res_cadr.ach_achieved > 5.0
    print(f"✓ api_cadr_calculate() returned {res_cadr.ach_achieved} ACH")

    # 4. Health Impact
    profile = HouseholdProfile(city="Delhi-NCR")
    req_impact = HealthImpactRequest(profile=profile, current_aqi=425, actions_taken=["diy_purifier", "n95_commute"])
    res_impact = await api_health_impact(req_impact)
    assert res_impact.exposure_reduction_pct > 0
    print(f"✓ api_health_impact() returned {res_impact.exposure_reduction_pct}% reduction")

    # 5. Chat Endpoint
    req_chat = AIChatRequest(
        message="What is the safest window to air out the living room?", profile=profile, current_aqi=410
    )
    res_chat = await api_chat(req_chat)
    assert res_chat.emergency_level in ["Normal", "Warning", "Severe", "Hazardous"]
    assert len(res_chat.action_checklist) > 0
    print(f"✓ api_chat() returned: {res_chat.reply[:60]}...")

    # 6. Status Endpoint
    res_status = await api_status()
    assert res_status["status"] == "online"
    print("✓ api_status() returned online")

    # 7. Multi-Agent Command Centre Endpoint
    res_agents = await api_multi_agent_status(aqi=435, city="Delhi-NCR")
    assert len(res_agents.agents) == 7
    print(f"✓ api_multi_agent_status() returned 7 agents ({res_agents.consensus_threat_level})")

    # 8. What-If Simulator Endpoint
    req_whatif = WhatIfRequest(outdoor_aqi=450, has_diy_purifier=True, use_n95=True)
    res_whatif = await api_what_if_simulate(req_whatif)
    assert res_whatif.indoor_reduction_pct > 50
    print(f"✓ api_what_if_simulate() returned {res_whatif.indoor_reduction_pct}% reduction")

    # 9. Safe Routes Endpoint
    res_routes = await api_safe_routes({"origin": "Dwarka", "destination": "CP", "aqi": 420})
    assert len(res_routes.routes) == 3
    print(f"✓ api_safe_routes() returned {len(res_routes.routes)} route options")

    # 10. Digital Twin Endpoint
    req_twin = DigitalTwinRequest(room_length_ft=16, room_width_ft=14, ceiling_height_ft=9.5, outdoor_aqi=420)
    res_twin = await api_digital_twin_simulate(req_twin)
    assert res_twin.ach_achieved > 4.0
    print(f"✓ api_digital_twin_simulate() returned {res_twin.ach_achieved} ACH")

    # 11. Hindi Voice Assist Endpoint
    req_hindi = HindiVoiceRequest(query_text="बच्चों की सुरक्षा कैसे करें?", current_aqi=430)
    res_hindi = await api_hindi_voice_assist(req_hindi)
    assert len(res_hindi.hindi_reply) > 0
    print("✓ api_hindi_voice_assist() returned Hindi audio text")

    # 12. Development Tracker Endpoint
    res_tracker = await api_tracker_status()
    assert res_tracker.total_tasks == 10
    assert len(res_tracker.tasks) == 10
    print(f"✓ api_tracker_status() returned {res_tracker.total_tasks} development tasks ({res_tracker.percentage}%)")

    print("\n🎉 ALL ASYNC API ENDPOINTS VALIDATED SUCCESSFULLY!")


if __name__ == "__main__":
    asyncio.run(run_direct_tests())
