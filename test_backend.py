"""
Unit and Integration Tests for PranaRakshak (प्राणरक्षक).
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.models.schemas import (
    CADRCalculationRequest, HouseholdProfile, FamilyMember,
    HealthImpactRequest, AIChatRequest, VisionAuditRequest
)
from app.models.scientific_math import (
    calculate_cadr, compute_health_impact, calculate_respiratory_rate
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
    assert res.room_volume_cuft == 2128.0, f"Unexpected volume: {res.room_volume_cuft}"
    assert res.estimated_cadr > 300, f"CADR too low: {res.estimated_cadr}"
    assert res.ach_achieved > 5.0, f"ACH too low: {res.ach_achieved}"
    assert res.is_sufficient is True
    assert res.commercial_purifier_equiv_cost_inr > res.estimated_cost_inr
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
    assert res.household_avoided_pm25_ug > 500.0, f"Expected higher avoided mass: {res.household_avoided_pm25_ug}"
    assert res.cigarettes_equivalent_saved_total > 1.0, f"Expected saved cigarettes: {res.cigarettes_equivalent_saved_total}"
    assert res.exposure_reduction_pct > 50.0, f"Expected >50% cut: {res.exposure_reduction_pct}"
    assert len(res.members_breakdown) == 2
    print(f"✓ Health Impact Validated: Avoided {res.household_avoided_pm25_ug} µg PM2.5, {res.cigarettes_equivalent_saved_total} cigs saved")

def test_diurnal_inversion_curve():
    print("Testing Diurnal Temperature Inversion Curve...")
    forecast = get_hourly_forecast(400)
    assert len(forecast) == 12
    # Verify midday convective mixing is lowest AQI
    morning_point = next(p for p in forecast if p["hour"] == 6)
    midday_point = next(p for p in forecast if p["hour"] == 14)
    assert morning_point["aqi"] > midday_point["aqi"], "Morning inversion should be worse than midday"
    assert midday_point["is_optimal_window"] is True
    print(f"✓ Inversion Curve Validated: 6 AM AQI = {morning_point['aqi']} vs 2 PM AQI = {midday_point['aqi']}")

def test_fallback_ai_engine():
    print("Testing Fallback AI Engine...")
    profile = HouseholdProfile(city="Delhi-NCR")
    chat_req = AIChatRequest(
        message="How to build a DIY box fan filter for my room?",
        profile=profile,
        current_aqi=425
    )
    chat_res = FallbackAIEngine.answer_chat(chat_req)
    assert "Corsi-Rosenthal" in chat_res.reply or "MERV-13" in chat_res.reply
    assert len(chat_res.action_checklist) > 0

    vision_req = VisionAuditRequest(image_base64="fake_base64", audit_type="room")
    vision_res = FallbackAIEngine.audit_room(vision_req)
    assert len(vision_res.actionable_fixes) > 0
    assert len(vision_res.critical_vulnerabilities) > 0
    print("✓ Fallback AI Engine Validated.")

if __name__ == "__main__":
    test_cadr_calculation()
    test_health_impact_calculation()
    test_diurnal_inversion_curve()
    test_fallback_ai_engine()
    print("\n🎉 ALL PRANARAKSHAK TEST SUITES PASSED CLEANLY!")
