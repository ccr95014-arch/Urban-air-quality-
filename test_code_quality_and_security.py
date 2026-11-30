"""
Comprehensive Security, Code Quality, Modularization, and Accessibility Verification Suite
for Nirmala Amritvayu (निर्मला अमृतवायु).
Runs synchronously in zero-socket environments (Windows & Linux CI).
"""

import base64
import io
import sys
from pathlib import Path
from types import SimpleNamespace

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.ai.gemini_client import (
    _decode_image_payload,
    _filter_actionable_fixes,
    _filter_critical_vulnerabilities,
)
from app.core.config import Settings
from app.core.logging_config import sanitize_and_mask_log
from app.core.middleware import (
    MAX_TRACKED_IPS,
    _apply_owasp_headers,
    _check_client_rate_limit,
    _sanitize_correlation_id,
)
from app.main import _extract_valid_api_key, _sanitize_text
from app.models.constants import ALVEOLAR_DEPOSITION_FRACTION, GOLDEN_VENTILATION_WINDOW, PM25_UG_PER_CIGARETTE
from app.models.dosimetry import estimate_advisory_dosimetry
from app.models.schemas import SetApiKeyRequest


def test_cwe117_log_sanitization_and_secret_masking():
    """Verify logs strip CR/LF injection payloads and mask Google, GitHub, and Bearer tokens."""
    sample_google = "AIza" + "SyDummySecretKey1234567890"
    sample_ghp = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3"
    sample_pat = "github_pat_" + "11ABCDEF_0123456789abcdef"
    raw = f"line1\r\nFAKE_LOG key={sample_google} gh={sample_ghp} pat={sample_pat} Bearer secret_token_xyz123"
    cleaned = sanitize_and_mask_log(raw)

    assert "\n" not in cleaned
    assert "\r" not in cleaned
    assert sample_google not in cleaned
    assert sample_ghp not in cleaned
    assert sample_pat not in cleaned
    assert "secret_token_xyz123" not in cleaned
    assert "***REDACTED***" in cleaned


def test_correlation_id_sanitization():
    """Verify X-Request-ID strips header injection vectors and accepts valid trace IDs."""
    malicious = "req-1\r\nSet-Cookie: evil=1; <script>"
    cleaned = _sanitize_correlation_id(malicious)
    assert "\r" not in cleaned
    assert "\n" not in cleaned
    assert "<" not in cleaned
    assert len(cleaned) <= 64
    assert _sanitize_correlation_id("valid-trace_123.abc") == "valid-trace_123.abc"
    assert len(_sanitize_correlation_id(None)) > 10


def test_owasp_headers_and_cors_policy():
    """Verify full OWASP defense-in-depth headers and safe CORS credential logic."""
    mock_resp = SimpleNamespace(headers={})
    https_req = SimpleNamespace(url=SimpleNamespace(scheme="https"), headers={})
    _apply_owasp_headers(https_req, mock_resp)

    assert mock_resp.headers["X-Content-Type-Options"] == "nosniff"
    assert mock_resp.headers["X-Frame-Options"] == "DENY"
    assert mock_resp.headers["Cross-Origin-Opener-Policy"] == "same-origin"
    assert mock_resp.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert mock_resp.headers["X-Permitted-Cross-Domain-Policies"] == "none"
    assert "object-src 'none'" in mock_resp.headers["Content-Security-Policy"]
    assert "Strict-Transport-Security" in mock_resp.headers

    wildcard_cfg = Settings(allowed_origins=["*"])
    assert wildcard_cfg.cors_allow_credentials is False
    strict_cfg = Settings(allowed_origins=["http://127.0.0.1:8000"])
    assert strict_cfg.cors_allow_credentials is True


def test_bounded_rate_limiter_memory_pruning():
    """Verify sliding-window rate limiter enforces limits and prunes stale entries above MAX_TRACKED_IPS."""
    hits: dict[str, tuple[float, int]] = {f"10.0.{i // 255}.{i % 255}": (0.0, 1) for i in range(MAX_TRACKED_IPS + 5)}
    assert len(hits) > MAX_TRACKED_IPS

    blocked = _check_client_rate_limit(hits, "192.168.1.50", limit=2, window=60.0)
    assert blocked is False
    # Stale epoch=0.0 entries pruned down safely
    assert len(hits) == 1
    assert not _check_client_rate_limit(hits, "192.168.1.50", limit=2, window=60.0)
    assert _check_client_rate_limit(hits, "192.168.1.50", limit=2, window=60.0) is True


def test_image_payload_security_validation():
    """Verify _decode_image_payload allows valid PNG/JPEG and rejects corrupted/unsupported payloads."""
    buf = io.BytesIO()
    Image.new("RGB", (4, 4), color=(16, 185, 129)).save(buf, format="PNG")
    valid_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    img = _decode_image_payload(valid_b64)
    assert img is not None
    assert img.size == (4, 4)

    bmp_buf = io.BytesIO()
    Image.new("RGB", (4, 4), color=(16, 185, 129)).save(bmp_buf, format="BMP")
    bmp_b64 = base64.b64encode(bmp_buf.getvalue()).decode("ascii")
    assert _decode_image_payload(bmp_b64) is None
    assert _decode_image_payload("<svg onload=alert(1)>") is None


def test_input_sanitization_and_api_key_validation():
    """Verify input string sanitization and runtime API key injection resistance."""
    dirty = "Delhi\x00\n<script>alert(1)</script>Sector 12"
    cleaned = _sanitize_text(dirty, "DefaultCity", max_len=40)
    assert "<" not in cleaned
    assert ">" not in cleaned
    assert "\x00" not in cleaned
    assert "\n" not in cleaned

    assert _extract_valid_api_key(SetApiKeyRequest(api_key="valid_test_key_12345")) == "valid_test_key_12345"
    assert _extract_valid_api_key({"api_key": "short"}) is None
    assert _extract_valid_api_key({"api_key": "injected_key\nFAKE_HEADER: 1"}) is None


def test_modular_architecture_and_shared_constants():
    """Verify SRP modularization, shared constants, DRY advisory calculations, and Render entrypoint."""
    import main as root_main

    assert hasattr(root_main, "app")
    assert PM25_UG_PER_CIGARETTE == 396.0
    assert ALVEOLAR_DEPOSITION_FRACTION == 0.65
    assert "12:30 PM" in GOLDEN_VENTILATION_WINDOW

    dose, cigs = estimate_advisory_dosimetry(400)
    assert dose > 0
    assert cigs == round(dose / PM25_UG_PER_CIGARETTE, 2)

    lines = ["Big gap near window", "Apply silicone seal tape", "Neutral descriptive sentence"]
    vulns = _filter_critical_vulnerabilities(lines)
    fixes = _filter_actionable_fixes(lines)
    assert len(vulns) == 1 and "gap" in vulns[0]
    assert len(fixes) == 1 and "seal" in fixes[0]


def test_frontend_security_and_wcag_accessibility():
    """Verify WCAG 2.1 AA accessibility markers and XSS-safe DOM rendering across frontend assets."""
    root = Path(__file__).resolve().parent
    html = (root / "index.html").read_text(encoding="utf-8")
    app_js = (root / "static/js/app.js").read_text(encoding="utf-8")
    tracker_js = (root / "static/js/tracker.js").read_text(encoding="utf-8")

    # WCAG 2.1 AA landmarks, skip link, live region, modals, bilingual lang attributes
    assert 'href="#mainContent"' in html
    assert 'id="a11yLiveAnnouncer"' in html
    assert 'aria-live="polite"' in html
    assert 'role="dialog"' in html
    assert 'aria-modal="true"' in html
    assert 'role="tablist"' in html
    assert 'lang="hi"' in html

    # XSS protection & no browser native alert/prompt/raw localStorage secrets
    assert "function escapeHtml(" in app_js
    assert "function openModalById(" in app_js
    assert "function showToast(" in app_js
    assert "alert(" not in app_js
    assert "prompt(" not in app_js
    assert 'localStorage.setItem("VAYU_GEMINI_KEY"' not in app_js

    # Tracker JS consistency & safety
    assert "safeEscape(" in tracker_js
    assert "notifyTracker(" in tracker_js
    assert "alert(" not in tracker_js
    assert "prompt(" not in tracker_js
    assert "aria-label=" in tracker_js


if __name__ == "__main__":
    test_cwe117_log_sanitization_and_secret_masking()
    test_correlation_id_sanitization()
    test_owasp_headers_and_cors_policy()
    test_bounded_rate_limiter_memory_pruning()
    test_image_payload_security_validation()
    test_input_sanitization_and_api_key_validation()
    test_modular_architecture_and_shared_constants()
    test_frontend_security_and_wcag_accessibility()
    print("✓ All 8 Security, Code Quality & Accessibility verification checks passed!")
