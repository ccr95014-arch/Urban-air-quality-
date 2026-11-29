"""
Direct async integration tests for FastAPI endpoint functions.
"""

import sys
import asyncio
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.main import (
    get_city_presets, get_inversion_curve, api_cadr_calculate,
    api_health_impact, api_chat, api_status
)
from app.models.schemas import (
    CADRCalculationRequest, HouseholdProfile, HealthImpactRequest, AIChatRequest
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
        num_filters=4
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
        message="What is the safest window to air out the living room?",
        profile=profile,
        current_aqi=410
    )
    res_chat = await api_chat(req_chat)
    assert res_chat.emergency_level in ["Normal", "Warning", "Severe", "Hazardous"]
    assert len(res_chat.action_checklist) > 0
    print(f"✓ api_chat() returned: {res_chat.reply[:60]}...")

    # 6. Status Endpoint
    res_status = await api_status()
    assert res_status["status"] == "online"
    print("✓ api_status() returned online")

    print("\n🎉 ALL ASYNC API ENDPOINTS VALIDATED SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(run_direct_tests())
