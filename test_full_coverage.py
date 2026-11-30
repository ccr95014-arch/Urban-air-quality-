"""
Exhaustive Branch & Edge-Case Test Suite for Nirmala Amritvayu.
Designed to achieve >95% statement and branch test coverage across all internal modules:
- app.ai.fallback_engine
- app.ai.gemini_client
- app.models.scientific_math
- app.models.aqi_data
- app.main (all endpoints and error boundaries)
"""

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.ai.fallback_engine import FallbackAIEngine
from app.ai.gemini_client import GeminiClient
from app.main import app, gemini_client
from app.models.aqi_data import CITY_AQI_PRESETS, get_hourly_forecast
from app.models.schemas import (
    AIChatRequest,
    CADRCalculationRequest,
    DigitalTwinRequest,
    FamilyMember,
    HealthImpactRequest,
    HindiVoiceRequest,
    HouseholdProfile,
    VisionAuditRequest,
    WhatIfRequest,
)
from app.models.scientific_math import (
    aqi_to_pm25,
    calculate_cadr,
    calculate_respiratory_rate,
    compute_health_impact,
    process_hindi_voice_query,
    simulate_digital_twin,
    simulate_what_if,
)

client = TestClient(app)


# =====================================================================
# 1. FALLBACK AI ENGINE EXHAUSTIVE BRANCH TESTS
# =====================================================================


def test_fallback_chat_branches():
    """Test all heuristic keyword branches in FallbackAIEngine."""
    profile = HouseholdProfile(city="Delhi-NCR", current_aqi=420)

    # Branch 1: Pediatric / Baby
    r1 = FallbackAIEngine.answer_chat(
        AIChatRequest(message="How to protect baby and school kids?", profile=profile, current_aqi=420)
    )
    assert "Pediatric Airway Shield" in r1.reply
    assert r1.emergency_level == "Hazardous"

    # Branch 2: DIY Purifier
    r2 = FallbackAIEngine.answer_chat(
        AIChatRequest(message="How to make cheap diy filter and box fan cadr?", profile=profile, current_aqi=350)
    )
    assert "Corsi-Rosenthal" in r2.reply
    assert r2.emergency_level == "Severe"

    # Branch 3: Cooking / Kitchen
    r3 = FallbackAIEngine.answer_chat(
        AIChatRequest(message="Cooking roti fry kitchen exhaust", profile=profile, current_aqi=250)
    )
    assert "Kitchen" in r3.reply
    assert r3.emergency_level == "Warning"

    # Branch 4: Window / Inversion
    r4 = FallbackAIEngine.answer_chat(
        AIChatRequest(message="When is best window ventilate time?", profile=profile, current_aqi=150)
    )
    assert "Inversion" in r4.reply
    assert r4.emergency_level == "Normal"

    # Branch 5: General fallback
    r5 = FallbackAIEngine.answer_chat(AIChatRequest(message="Tell me general tips", profile=profile, current_aqi=450))
    assert "Comprehensive Air Shield Advisory" in r5.reply


def test_fallback_audit_branches():
    """Test room and smog branches in FallbackAIEngine.audit_room."""
    # Room Audit
    r_room = FallbackAIEngine.audit_room(VisionAuditRequest(image_base64="fake_base64", audit_type="room"))
    assert r_room.audit_type == "room"
    assert len(r_room.critical_vulnerabilities) > 0

    # Smog Audit
    r_smog = FallbackAIEngine.audit_room(VisionAuditRequest(image_base64="fake_base64", audit_type="smog"))
    assert r_smog.audit_type == "smog"
    assert "Hazardous" in r_smog.smog_or_risk_level


# =====================================================================
# 2. GEMINI CLIENT UNIT & MOCK TESTS
# =====================================================================


def test_gemini_client_lifecycle():
    """Verify GeminiClient initialization, key updates, and configuration status."""
    gc = GeminiClient(api_key=None)
    assert not gc.is_configured()

    # Update key
    gc.update_key("AIzaSyFakeKeyForTesting12345")
    # Will attempt to create client
    assert gc.api_key == "AIzaSyFakeKeyForTesting12345"


def test_gemini_client_fallback_execution():
    """Ensure GeminiClient delegates safely to FallbackAIEngine when unconfigured."""
    gc = GeminiClient(api_key=None)
    profile = HouseholdProfile(city="Delhi-NCR", current_aqi=320)

    chat_res = gc.generate_chat_response(
        AIChatRequest(message="How to protect baby?", profile=profile, current_aqi=320)
    )
    assert "Pediatric" in chat_res.reply

    audit_res = gc.audit_image(VisionAuditRequest(image_base64="test", audit_type="room"))
    assert audit_res.audit_type == "room"
    assert "Infiltration" in audit_res.smog_or_risk_level


def test_gemini_client_mocked_success():
    """Verify GeminiClient when Gemini returns valid content."""
    gc = GeminiClient(api_key="AIzaSyTest")
    mock_model_response = MagicMock()
    mock_model_response.text = (
        "- Feature 1: Detected standard sliding window\n- Vulnerability: Gap in seal\n- Fix: Apply weather tape"
    )

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_model_response
    gc._client = mock_client

    # Test chat with attached image
    small_png_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    profile = HouseholdProfile(
        city="Delhi-NCR", members=[FamilyMember(id="m1", name="Rohan", age=5, is_asthmatic=True)]
    )
    req = AIChatRequest(
        message="Check this room",
        profile=profile,
        current_aqi=410,
        image_base64=small_png_b64,
        conversation_history=[{"role": "user", "content": "hello"}],
    )
    res = gc.generate_chat_response(req)
    assert res.reply is not None
    assert res.emergency_level == "Hazardous"

    # Test vision audit parsing
    audit_req = VisionAuditRequest(image_base64=small_png_b64, audit_type="room")
    audit_res = gc.audit_image(audit_req)
    assert len(audit_res.detected_elements) > 0


# =====================================================================
# 3. SCIENTIFIC MATH DOSIMETRY & PHYSICS BRANCH COVERAGE
# =====================================================================


def test_respiratory_rate_all_brackets():
    """Test calculate_respiratory_rate for every age tier."""
    assert calculate_respiratory_rate(1) == 0.35  # <= 2
    assert calculate_respiratory_rate(5) == 0.45  # <= 6
    assert calculate_respiratory_rate(10) == 0.60  # <= 12
    assert calculate_respiratory_rate(25) == 0.75  # <= 65
    assert calculate_respiratory_rate(70) == 0.65  # > 65


def test_aqi_to_pm25_all_brackets():
    """Test aqi_to_pm25 conversion across all regulatory boundaries."""
    assert 0 <= aqi_to_pm25(30) <= 12.0  # <= 50
    assert 12.0 < aqi_to_pm25(80) <= 35.4  # <= 100
    assert 35.4 < aqi_to_pm25(150) <= 150.4  # <= 200
    assert 150.4 < aqi_to_pm25(250) <= 250.4  # <= 300
    assert 250.4 < aqi_to_pm25(350) <= 350.4  # <= 400
    assert aqi_to_pm25(500) > 350.4  # > 400


def test_calculate_cadr_ratings():
    """Test CADR ACH achieved ratings."""
    # Excellent ACH >= 6.0
    r_high = calculate_cadr(
        CADRCalculationRequest(
            room_length_ft=10.0,
            room_width_ft=10.0,
            ceiling_height_ft=8.0,
            fan_cfm=600.0,
            target_ach=6.0,
            num_filters=5,
            filter_type="HEPA-H13",
        )
    )
    assert "Excellent" in r_high.rating

    # Insufficient ACH < 3.0
    r_low = calculate_cadr(
        CADRCalculationRequest(
            room_length_ft=30.0,
            room_width_ft=30.0,
            ceiling_height_ft=12.0,
            fan_cfm=100.0,
            target_ach=6.0,
            num_filters=1,
            filter_type="FIBERGLASS_BASIC",
        )
    )
    assert "Insufficient" in r_low.rating


def test_compute_health_impact_actions():
    """Test health impact calculation with all combinations of actions and housing."""
    # Tight housing, multiple actions
    profile_tight = HouseholdProfile(
        window_sealing="Tight (Double Glazed)",
        members=[
            FamilyMember(id="m1", name="Aarav", age=4),
            FamilyMember(id="m2", name="Pooja", age=30, is_pregnant=True),
            FamilyMember(id="m3", name="Dada", age=72, has_cardiac_issue=True),
        ],
    )
    req = HealthImpactRequest(
        profile=profile_tight,
        current_aqi=450,
        actions_taken=["diy_purifier", "n95_commute", "carpool_transit", "zero_burn_heating", "inversion_timed_vent"],
    )
    res = compute_health_impact(req)
    assert res.exposure_reduction_pct > 50.0
    assert res.co2_kg_avoided_daily > 0
    assert len(res.members_breakdown) == 3

    # Poor housing, moderate AQI
    profile_poor = HouseholdProfile(
        window_sealing="Poor (Visible Gaps)", members=[FamilyMember(id="m1", name="Sonu", age=22)]
    )
    res_poor = compute_health_impact(HealthImpactRequest(profile=profile_poor, current_aqi=220, actions_taken=[]))
    assert res_poor.household_avoided_pm25_ug >= 0


def test_simulate_what_if_variations():
    """Test What-If simulator with burning, sealing, induction, and commute shifts."""
    # Scenario A: Tight sealing + Induction + Delay + Purifier + N95
    res_a = simulate_what_if(
        WhatIfRequest(
            outdoor_aqi=500,
            window_sealing="Tight (Double Glazed)",
            cooking_style="Induction with Closed Doors",
            has_diy_purifier=True,
            delay_commute_hours=2.0,
            use_n95=True,
            active_burning_nearby=False,
        )
    )
    assert res_a.indoor_reduction_pct > 70.0

    # Scenario B: Nearby stubble burning + Poor sealing + Open frying + No mask
    res_b = simulate_what_if(
        WhatIfRequest(
            outdoor_aqi=300,
            window_sealing="Poor (Visible Gaps)",
            cooking_style="Open Frying / Gas",
            has_diy_purifier=False,
            delay_commute_hours=0.0,
            use_n95=False,
            active_burning_nearby=True,
        )
    )
    assert "Critical" in res_b.hazard_level_before or "Exposure" in res_b.hazard_level_before


def test_digital_twin_variations():
    """Test digital twin with purifier off and various sealing."""
    res_off = simulate_digital_twin(
        DigitalTwinRequest(
            room_length_ft=12.0,
            room_width_ft=10.0,
            ceiling_height_ft=9.0,
            outdoor_aqi=400,
            sealing_quality="Tight (Double Glazed)",
            purifier_cadr=0.0,
            purifier_running=False,
        )
    )
    assert res_off.ach_achieved == 0.0
    assert len(res_off.trajectory) == 13


def test_process_hindi_voice_branches():
    """Test all keyword response paths in Hindi voice query processor."""
    # Branch 1: Child / Baby
    r1 = process_hindi_voice_query(HindiVoiceRequest(query_text="bachhe ka khel", current_aqi=450))
    assert "छोटे बच्चों" in r1.hindi_reply

    # Branch 2: Purifier / Filter
    r2 = process_hindi_voice_query(
        HindiVoiceRequest(query_text="sasta diy filter purifier kaise banaye", current_aqi=400)
    )
    assert "कोर्सी-रोज़ेंथल" in r2.hindi_reply

    # Branch 3: Window / Ventilate
    r3 = process_hindi_voice_query(HindiVoiceRequest(query_text="khidki kholne ka time kya hai", current_aqi=380))
    assert "दोपहर 12:30" in r3.hindi_reply

    # Branch 4: General
    r4 = process_hindi_voice_query(HindiVoiceRequest(query_text="aaj kya kare", current_aqi=250))
    assert "निर्मला अमृतवायु में आपका स्वागत है" in r4.hindi_reply


# =====================================================================
# 4. AQI PRESETS & HOURLY FORECAST TESTS
# =====================================================================


def test_city_presets_all():
    """Verify all city presets in catalog have valid keys."""
    for _city, data in CITY_AQI_PRESETS.items():
        assert "current_aqi" in data
        assert "pm25" in data
        assert "pm10" in data
        assert "category" in data
        assert data["current_aqi"] > 0


def test_hourly_forecast_ranges():
    """Test forecast curve with high and low baseline AQIs."""
    fc_high = get_hourly_forecast(500)
    assert len(fc_high) == 12
    assert any(p["is_optimal_window"] for p in fc_high)

    fc_low = get_hourly_forecast(40)
    assert len(fc_low) == 12
    assert fc_low[0]["aqi"] >= 25


# =====================================================================
# 5. FASTAPI APPLICATION ROUTE COVERAGE
# =====================================================================


def test_all_api_routes_end_to_end():
    """Verify all FastAPI routes execute and return valid responses."""
    # Index
    r0 = client.get("/")
    assert r0.status_code == 200

    # Presets
    r1 = client.get("/api/presets")
    assert r1.status_code == 200

    # Inversion forecast
    r2 = client.get("/api/inversion-forecast?aqi=380")
    assert r2.status_code == 200

    # Status
    r3 = client.get("/api/status")
    assert r3.status_code == 200
    assert r3.json()["status"] == "online"

    # Multi-agent status
    r4 = client.get("/api/multi-agent-status?aqi=450&city=Lahore")
    assert r4.status_code == 200
    assert len(r4.json()["agents"]) == 7

    # CADR
    r5 = client.post(
        "/api/cadr-calculate",
        json={
            "room_length_ft": 16.0,
            "room_width_ft": 14.0,
            "ceiling_height_ft": 9.5,
            "fan_cfm": 450.0,
            "filter_type": "MERV-13",
            "num_filters": 4,
            "target_ach": 5.0,
        },
    )
    assert r5.status_code == 200

    # Health Impact
    r6 = client.post(
        "/api/health-impact",
        json={
            "profile": {"city": "Delhi-NCR", "current_aqi": 428, "members": []},
            "current_aqi": 428,
            "actions_taken": ["diy_purifier"],
        },
    )
    assert r6.status_code == 200

    # Chat
    r7 = client.post(
        "/api/chat",
        json={"message": "Hello air assistant", "profile": {"city": "Delhi-NCR", "members": []}, "current_aqi": 350},
    )
    assert r7.status_code == 200

    # Vision Audit
    r8 = client.post("/api/vision-audit", json={"image_base64": "test", "audit_type": "room"})
    assert r8.status_code == 200

    # Hindi Voice
    r9 = client.post("/api/hindi-voice-assist", json={"query_text": "khidki kab khole", "current_aqi": 400})
    assert r9.status_code == 200

    # Tracker status
    r10 = client.get("/api/tracker/status")
    assert r10.status_code == 200


def test_main_api_error_branches():
    """Verify exception branches in main API endpoints return expected HTTP status codes."""
    with patch("app.main.calculate_cadr", side_effect=ValueError("Test CADR error")):
        resp = client.post(
            "/api/cadr-calculate", json={"room_length_ft": 10.0, "room_width_ft": 10.0, "ceiling_height_ft": 8.0}
        )
        assert resp.status_code == 400

    with patch("app.main.compute_health_impact", side_effect=RuntimeError("Test Impact error")):
        resp = client.post("/api/health-impact", json={"profile": {"city": "Delhi", "members": []}, "current_aqi": 300})
        assert resp.status_code == 400

    with patch.object(gemini_client, "generate_chat_response", side_effect=Exception("Test Chat error")):
        resp = client.post(
            "/api/chat", json={"message": "hi", "profile": {"city": "Delhi", "members": []}, "current_aqi": 300}
        )
        assert resp.status_code == 500

    with patch.object(gemini_client, "audit_image", side_effect=Exception("Test Vision error")):
        resp = client.post("/api/vision-audit", json={"image_base64": "test", "audit_type": "room"})
        assert resp.status_code == 500

    with patch("app.main.get_multi_agent_status", side_effect=Exception("Test Agent error")):
        resp = client.get("/api/multi-agent-status?aqi=300")
        assert resp.status_code == 500

    with patch("app.main.simulate_what_if", side_effect=Exception("Test WhatIf error")):
        resp = client.post("/api/what-if-simulate", json={"outdoor_aqi": 300})
        assert resp.status_code == 400

    with patch("app.main.simulate_digital_twin", side_effect=Exception("Test Twin error")):
        resp = client.post("/api/digital-twin-simulate", json={"outdoor_aqi": 300})
        assert resp.status_code == 400

    with patch("app.main.process_hindi_voice_query", side_effect=Exception("Test Voice error")):
        resp = client.post("/api/hindi-voice-assist", json={"query_text": "namaste", "current_aqi": 300})
        assert resp.status_code == 400


def test_extreme_boundary_and_edge_cases():
    """Validates robust handling of zero, negative, empty, and malformed inputs."""
    from app.ai.gemini_client import _decode_image_payload, _filter_actionable_fixes, _filter_critical_vulnerabilities
    from app.models.scientific_math import (
        calculate_cadr,
        calculate_safe_routes,
        compute_health_impact,
        process_hindi_voice_query,
        simulate_digital_twin,
        simulate_what_if,
    )

    # 1. Zero/negative CADR dimensions
    cadr_edge = calculate_cadr(
        CADRCalculationRequest(
            room_length_ft=0.0,
            room_width_ft=-5.0,
            ceiling_height_ft=0.0,
            fan_cfm=-100.0,
            num_filters=0,
            target_ach=0.0,
        )
    )
    assert cadr_edge.room_volume_cuft >= 10.0
    assert cadr_edge.estimated_cadr >= 0.0

    # 2. Negative AQI & empty members list in health impact
    health_edge = compute_health_impact(
        HealthImpactRequest(
            profile=HouseholdProfile(city="TestCity", members=[]),
            current_aqi=-150,
            actions_taken=["unknown_action_xyz"],
        )
    )
    assert health_edge.household_avoided_pm25_ug >= 0.0
    assert len(health_edge.members_breakdown) == 0

    # 3. Negative outdoor AQI in What-If simulator
    whatif_edge = simulate_what_if(
        WhatIfRequest(
            outdoor_aqi=-50,
            window_sealing="Tight (Weatherstripped)",
            has_diy_purifier=False,
            use_n95=False,
            delay_commute_hours=0.0,
            cooking_style="Gas",
        )
    )
    assert whatif_edge.simulated_indoor_pm25 >= 0.0
    assert whatif_edge.daily_inhaled_ug_avoided >= 0.0

    # 4. Safe routes with empty strings and negative AQI
    routes_edge = calculate_safe_routes(origin="", dest="", aqi=-100)
    assert routes_edge.origin == "Dwarka Sector 12"
    assert routes_edge.destination == "Connaught Place"
    assert len(routes_edge.routes) == 3

    # 5. Digital Twin with zero volume and negative AQI
    twin_edge = simulate_digital_twin(
        DigitalTwinRequest(
            room_length_ft=0.0,
            room_width_ft=0.0,
            ceiling_height_ft=0.0,
            outdoor_aqi=-200,
            purifier_cadr=-50.0,
            purifier_running=False,
        )
    )
    assert twin_edge.room_volume_cuft >= 10.0
    assert len(twin_edge.trajectory) > 0

    # 6. Hindi voice assistant with empty / whitespace strings
    voice_edge1 = process_hindi_voice_query(HindiVoiceRequest(query_text="", current_aqi=300))
    assert len(voice_edge1.hindi_reply) > 0
    voice_edge2 = process_hindi_voice_query(HindiVoiceRequest(query_text="   \t\n  ", current_aqi=300))
    assert len(voice_edge2.hindi_reply) > 0

    # 7. Hourly forecast with extreme high & negative AQIs
    fc_neg = get_hourly_forecast(-500)
    assert all(pt["aqi"] >= 25 for pt in fc_neg)
    fc_extreme = get_hourly_forecast(2500)
    assert all(pt["aqi"] <= 850 for pt in fc_extreme)

    # 8. Malformed image decoding
    assert _decode_image_payload("invalid-corrupted-base64===") is None
    assert _decode_image_payload(None) is None

    # 9. Vision line filters with empty lines
    assert len(_filter_critical_vulnerabilities([])) > 0
    assert len(_filter_actionable_fixes([])) > 0


def test_reach_100_percent_coverage():
    """Systematically covers all remaining edge branches across every module."""
    import logging

    from app.core.config import settings
    from app.core.logging_config import MaskingFormatter, setup_logging
    from app.core.middleware import _build_rate_limit_response, _check_client_rate_limit
    from app.models.aqi_data import _classify_forecast_severity
    from app.models.scientific_math import _evaluate_cadr_rating, _evaluate_hazard_levels

    # 1. Logging config branches
    fmt = MaskingFormatter("%(message)s [req: %(request_id)s]")
    rec_no_id = logging.LogRecord("test", logging.INFO, "test.py", 1, "test message", (), None)
    out1 = fmt.format(rec_no_id)
    assert "req: -" in out1
    rec_with_id = logging.LogRecord("test", logging.INFO, "test.py", 1, "test message", (), None)
    rec_with_id.request_id = "trace-999"
    out2 = fmt.format(rec_with_id)
    assert "req: trace-999" in out2
    assert setup_logging() is not None

    # 2. Middleware rate limiter branches
    hits_map = {}
    assert not _check_client_rate_limit(hits_map, "10.0.0.1", 2)
    assert not _check_client_rate_limit(hits_map, "10.0.0.1", 2)
    assert _check_client_rate_limit(hits_map, "10.0.0.1", 2)
    resp429 = _build_rate_limit_response(2)
    assert resp429.status_code == 429

    # Trigger live 429 response through FastAPI middleware
    from app.core.middleware import SimpleRateLimiterMiddleware

    for _ in range(settings.ai_rate_limit_per_minute + 2):
        r = client.post("/api/what-if-simulate", json={"outdoor_aqi": 200})
        if r.status_code == 429:
            assert r.json()["limit_per_minute"] == settings.ai_rate_limit_per_minute
            break
    SimpleRateLimiterMiddleware._hits.clear()

    # 3. Main.py missing lines
    # Unhandled exception handler (lines 107-109)
    import asyncio

    from starlette.requests import Request

    from app.main import serve_index, unhandled_exception_handler

    dummy_req = Request({"type": "http", "method": "GET", "path": "/test", "headers": []})
    resp_500 = asyncio.run(unhandled_exception_handler(dummy_req, RuntimeError("Unhandled test error")))
    assert resp_500.status_code == 500

    # Index file missing fallback (line 161)
    with patch("app.main.INDEX_FILE.exists", return_value=False):
        resp_fallback = asyncio.run(serve_index(dummy_req))
        assert resp_fallback.status_code == 200
        assert "Nirmala Amritvayu is running" in resp_fallback.body.decode("utf-8")

    # Safe routes error branch (lines 286-288)
    with patch("app.main.calculate_safe_routes", side_effect=RuntimeError("Routes failure")):
        r_routes_err = client.post("/api/safe-routes", json={"origin": "A", "destination": "B", "current_aqi": 300})
        assert r_routes_err.status_code == 400

    # 4. AQI Data line 166 (AQI between 201 and 300)
    label, color = _classify_forecast_severity(250)
    assert label == "Very Poor"
    assert color.startswith("#")

    # 5. Scientific Math branches (lines 82, 84, 236-237)
    assert "Optimal Severe Smog" in _evaluate_cadr_rating(4.6)
    assert "Moderate" in _evaluate_cadr_rating(3.2)
    b, a = _evaluate_hazard_levels(280, 20.0)
    assert b == "Severe Chronic Stress"
    assert a == "Sub-optimal Protection"

    # 6. Gemini Client edge branches (notes, init failure, chat error, vision error)
    from app.ai.gemini_client import GeminiClient, _build_vision_prompt

    audit_with_notes = VisionAuditRequest(image_base64="abc", audit_type="room", room_notes="Balcony door draft")
    prompt_str = _build_vision_prompt(audit_with_notes)
    assert "Balcony door draft" in prompt_str

    # Init failure fallback
    with patch("builtins.__import__", side_effect=ImportError("No genai")):
        gc_fail = GeminiClient(api_key="test-key")
        assert not gc_fail.is_configured()

    # Chat & vision error fallbacks
    gc_live = GeminiClient(api_key=None)
    with patch.object(gc_live, "_client", MagicMock()):
        with patch("app.ai.gemini_client._assemble_chat_contents", side_effect=ValueError("Chat fail")):
            chat_fallback = gc_live.generate_chat_response(
                AIChatRequest(message="test", profile=HouseholdProfile(city="Delhi", members=[]), current_aqi=300)
            )
            assert chat_fallback is not None

        with patch("app.ai.gemini_client._execute_vision_inference", side_effect=ValueError("Vision fail")):
            vis_fallback = gc_live.audit_image(VisionAuditRequest(image_base64="abc", audit_type="room"))
            assert vis_fallback is not None
