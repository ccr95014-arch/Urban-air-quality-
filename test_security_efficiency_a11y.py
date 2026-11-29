"""
Comprehensive Security, Efficiency, Code Quality, and Accessibility Test Suite
for Vayu-Rakshak (वायु-रक्षक) / PranaRakshak.
"""

import unittest
import os
import re
from fastapi.testclient import TestClient
from app.main import app
from app.models.scientific_math import calculate_cadr, simulate_digital_twin
from app.models.schemas import CADRCalculationRequest, DigitalTwinRequest

client = TestClient(app)

class TestSecurityEfficiencyA11y(unittest.TestCase):
    
    def test_01_security_headers_present(self):
        """Verify essential HTTP security headers are enforced."""
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(response.headers.get("x-frame-options"), "DENY")
        self.assertEqual(response.headers.get("x-xss-protection"), "1; mode=block")
        self.assertEqual(response.headers.get("referrer-policy"), "strict-origin-when-cross-origin")
        self.assertIn("microphone=(self)", response.headers.get("permissions-policy", ""))

    def test_02_static_cache_headers(self):
        """Verify static files receive proper Cache-Control headers."""
        response = client.get("/static/css/style.css")
        self.assertEqual(response.status_code, 200)
        cache_control = response.headers.get("cache-control", "")
        self.assertIn("public", cache_control)
        self.assertIn("max-age=86400", cache_control)

    def test_03_vision_audit_payload_security_limit(self):
        """Verify payload over 15MB base64 limit is rejected with HTTP 413."""
        huge_payload = "A" * (16 * 1024 * 1024)
        response = client.post("/api/vision-audit", json={
            "image_base64": huge_payload,
            "audit_type": "room"
        })
        self.assertEqual(response.status_code, 413)
        self.assertIn("Payload too large", response.text)

    def test_04_safe_routes_input_sanitization_and_bounds(self):
        """Verify safe-routes sanitizes oversized strings and clamps AQI values safely."""
        long_origin = "A" * 500
        response = client.post("/api/safe-routes", json={
            "origin": long_origin,
            "destination": "Noida Sector 62",
            "aqi": 999999
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("routes", data)
        self.assertEqual(len(data["routes"]), 3)
        # Origin truncated to 100 chars
        self.assertLessEqual(len(data["origin"]), 100)

    def test_05_cadr_zero_division_guard(self):
        """Verify mathematical robustness against 0-dimension rooms."""
        req = CADRCalculationRequest(
            room_length_ft=0.0,
            room_width_ft=0.0,
            ceiling_height_ft=0.0,
            fan_cfm=450.0,
            filter_type="MERV-13",
            num_filters=4,
            target_ach=5.0
        )
        res = calculate_cadr(req)
        # Volume clamped to max(10.0, ...) and area to max(1.0, ...)
        self.assertGreaterEqual(res.room_volume_cuft, 10.0)
        self.assertGreaterEqual(res.room_area_sqft, 1.0)
        self.assertIsInstance(res.ach_achieved, float)

    def test_06_digital_twin_zero_division_guard(self):
        """Verify digital twin handles extreme 0 volume inputs without crashing."""
        req = DigitalTwinRequest(
            room_length_ft=0.0,
            room_width_ft=0.0,
            ceiling_height_ft=0.0,
            outdoor_aqi=-50,
            purifier_cadr=0.0,
            sealing_quality="Poor (Visible Gaps)",
            purifier_running=False
        )
        res = simulate_digital_twin(req)
        self.assertEqual(len(res.trajectory), 13)
        self.assertGreaterEqual(res.room_volume_cuft, 10.0)

    def test_07_accessibility_markup_verification(self):
        """Verify index.html contains ARIA attributes, live regions, and screen reader utilities."""
        with open("index.html", "r", encoding="utf-8") as f:
            html = f.read()
        self.assertIn('aria-label="Toggle Command Navigation Sidebar"', html)
        self.assertIn('aria-label="Select Target City for Real-Time AQI"', html)
        self.assertIn('aria-live="polite"', html)
        self.assertIn('aria-label="Simulated Outdoor AQI"', html)
        self.assertIn('aria-label="Speak in Hindi"', html)

    def test_08_css_accessibility_classes(self):
        """Verify style.css includes :focus-visible, .sr-only, and prefers-reduced-motion."""
        with open("static/css/style.css", "r", encoding="utf-8") as f:
            css = f.read()
        self.assertIn(":focus-visible", css)
        self.assertIn(".sr-only", css)
        self.assertIn("prefers-reduced-motion: reduce", css)

if __name__ == "__main__":
    unittest.main()
