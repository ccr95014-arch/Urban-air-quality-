"""
FastAPI Main Application for Nirmala Amritvayu (निर्मला अमृतवायु).
Enterprise Architecture with modular services, structured logging, OWASP security,
resilient error handling, and high-performance physics modeling.
"""

import re
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware

from .ai.gemini_client import GeminiClient
from .core.config import settings
from .core.logging_config import logger
from .core.middleware import (
    RequestCorrelationMiddleware,
    SecurityAndCacheMiddleware,
    SimpleRateLimiterMiddleware,
)
from .models.aqi_data import CITY_AQI_PRESETS, get_hourly_forecast
from .models.schemas import (
    AIChatRequest,
    AIChatResponse,
    CADRCalculationRequest,
    CADRCalculationResponse,
    DigitalTwinRequest,
    DigitalTwinResponse,
    HealthCheckResponse,
    HealthImpactRequest,
    HealthImpactResponse,
    HindiVoiceRequest,
    HindiVoiceResponse,
    IAQHacksResponse,
    MultiAgentCommandResponse,
    RouteNavigationResponse,
    SafeRouteRequest,
    SetApiKeyRequest,
    SustainableAlternativesResponse,
    TailoredRoutineResponse,
    TrackerStatusResponse,
    VisionAuditRequest,
    VisionAuditResponse,
    WhatIfRequest,
    WhatIfResponse,
)
from .models.scientific_math import (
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
from .services.tracker_service import get_tracker_status

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
STATIC_DIR = ROOT_DIR / "static" if (ROOT_DIR / "static").exists() else BASE_DIR / "static"
INDEX_FILE = ROOT_DIR / "index.html" if (ROOT_DIR / "index.html").exists() else BASE_DIR / "templates" / "index.html"
START_TIME = time.time()

# Instantiate FastAPI Application with OpenAPI metadata
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# 1. High-Performance GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=500)

# 2. CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Request-ID", "Accept"],
    expose_headers=["X-Request-ID", "X-Response-Time-Ms"],
)

# 3. Enterprise Observability & Security Middlewares (Order: Correlation -> Security -> Rate Limiting)
app.add_middleware(SimpleRateLimiterMiddleware)
app.add_middleware(SecurityAndCacheMiddleware)
app.add_middleware(RequestCorrelationMiddleware)


# Centralized Exception Handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Sanitizes Pydantic input validation errors into a clean, safe JSON format."""
    logger.warning(f"Validation failed on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=422, content={"error": "Validation Error", "detail": exc.errors(), "path": request.url.path}
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Centralized fallback for unexpected errors to avoid leaking internal tracebacks."""
    correlation_id = getattr(request.state, "correlation_id", "unknown")
    logger.error(f"Unhandled exception on {request.url.path} [id={correlation_id}]: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later.",
            "request_id": correlation_id,
        },
    )


# Mount static assets
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Global GenAI client instance
gemini_client = GeminiClient()

# ================= CORE & HEALTH CHECK ENDPOINTS =================


@app.get("/health", response_model=HealthCheckResponse, tags=["Observability"])
@app.get("/healthz", response_model=HealthCheckResponse, tags=["Observability"])
async def health_check():
    """Returns application health, uptime, version, and subsystem status."""
    uptime = round(time.time() - START_TIME, 2)
    return HealthCheckResponse(
        status="healthy",
        app=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        gemini_configured=gemini_client.is_configured(),
        uptime_seconds=uptime,
        subsystems={
            "physics_engine": "operational",
            "ai_engine": "active" if gemini_client.is_configured() else "fallback_active",
            "telemetry_stream": "online",
            "tracker_service": "online",
        },
    )


@app.get("/ready", tags=["Observability"])
async def readiness_probe():
    """Readiness probe for container orchestrators and Render health checks."""
    return {"status": "ready", "timestamp": time.time()}


@app.get("/", response_class=HTMLResponse, tags=["Presentation"])
async def serve_index(request: Request):
    """Serves the main Nirmala Amritvayu single-page application."""
    if INDEX_FILE.exists():
        return HTMLResponse(content=INDEX_FILE.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Nirmala Amritvayu is running on Render...</h1>")


# ================= DOMAIN APIS =================


@app.get("/api/presets", tags=["Telemetry"])
async def get_city_presets():
    """Returns authoritative particulate preset data for major urban centers."""
    return JSONResponse(content=CITY_AQI_PRESETS)


@app.get("/api/inversion-forecast", tags=["Forecasting"])
async def get_inversion_curve(aqi: int = Query(default=428, ge=1, le=1500)):
    """Calculates diurnal temperature inversion forecast based on atmospheric boundary layer dynamics."""
    forecast = get_hourly_forecast(aqi)
    return JSONResponse(content={"current_aqi": aqi, "hourly_curve": forecast})


@app.post("/api/cadr-calculate", response_model=CADRCalculationResponse, tags=["IAQ Engineering"])
async def api_cadr_calculate(req: CADRCalculationRequest):
    """Calculates room CADR, ACH, filter life, and cost comparison."""
    try:
        return calculate_cadr(req)
    except Exception as e:
        logger.error(f"Error calculating CADR: {e}")
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.post("/api/health-impact", response_model=HealthImpactResponse, tags=["Dosimetry"])
async def api_health_impact(req: HealthImpactRequest):
    """Calculates PM2.5 mass inhaled, avoided, cigarette equivalents, and CO2 reduction."""
    try:
        return compute_health_impact(req)
    except Exception as e:
        logger.error(f"Error computing health impact: {e}")
        raise HTTPException(status_code=400, detail=str(e)) from e


CONTROL_AND_HTML_CHARS = re.compile(r"[\x00-\x1f\x7f<>]")


def _sanitize_text(raw: Any, default: str, max_len: int = 80) -> str:
    """Strips control/HTML characters and enforces deterministic length caps."""
    cleaned = CONTROL_AND_HTML_CHARS.sub("", str(raw or "")).strip()[:max_len]
    return cleaned or default


def _extract_route_params(data: SafeRouteRequest | dict[str, Any]) -> tuple[str, str, int]:
    """Extracts and bounds route calculation parameters cleanly."""
    if isinstance(data, SafeRouteRequest):
        return (
            _sanitize_text(data.origin, "Dwarka Sector 12", 100),
            _sanitize_text(data.destination, "Connaught Place", 100),
            data.aqi,
        )
    origin = _sanitize_text(data.get("origin"), "Dwarka Sector 12", 100)
    dest = _sanitize_text(data.get("destination"), "Connaught Place", 100)
    raw_aqi = int(data.get("aqi", 428))
    return origin, dest, max(10, min(1500, raw_aqi))


@app.post("/api/chat", response_model=AIChatResponse, tags=["AI Copilot"])
async def api_chat(req: AIChatRequest):
    """Executes multi-agent AI consultation via Gemini or domain fallback."""
    try:
        return gemini_client.generate_chat_response(req)
    except Exception as e:
        logger.error(f"Error generating chat response: {e}")
        raise HTTPException(status_code=500, detail="AI consultation temporarily unavailable.") from e


@app.post("/api/vision-audit", response_model=VisionAuditResponse, tags=["Vision AI"])
async def api_vision_audit(req: VisionAuditRequest):
    """Performs multimodal room or outdoor smog vision inspection with security validation."""
    try:
        if len(req.image_base64) > settings.max_upload_size_bytes:
            raise HTTPException(status_code=413, detail="Payload too large: Image exceeds 10MB limit.")
        if req.image_base64.lower().lstrip().startswith("data:image/svg"):
            raise HTTPException(status_code=400, detail="Unsupported image format: SVG payloads are rejected.")
        return gemini_client.audit_image(req)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during vision audit: {e}")
        raise HTTPException(status_code=500, detail="Vision audit service encountered an internal error.") from e


INVALID_KEY_CHARS = re.compile(r"[\r\n\x00]")


def _extract_valid_api_key(data: SetApiKeyRequest | dict[str, Any]) -> str | None:
    """Extracts and validates a runtime API key without newline or null injection characters."""
    raw_key = data.api_key if isinstance(data, SetApiKeyRequest) else data.get("api_key", "")
    candidate = str(raw_key or "").strip()
    if len(candidate) < 8 or INVALID_KEY_CHARS.search(candidate):
        return None
    return candidate


@app.post("/api/set-api-key", tags=["Configuration"])
async def api_set_api_key(data: SetApiKeyRequest | dict[str, Any]):
    """Sets or updates the Gemini API key during runtime."""
    new_key = _extract_valid_api_key(data)
    if new_key is None:
        return {"status": "error", "message": "Valid API key is required.", "configured": gemini_client.is_configured()}

    gemini_client.update_key(new_key)
    logger.info("Gemini API key updated via configuration endpoint.")
    return {"status": "success", "message": "Gemini API key configured successfully!", "configured": True}


@app.get("/api/status", tags=["Observability"])
async def api_status():
    """Returns current status and GenAI readiness."""
    return {
        "status": "online",
        "gemini_active": gemini_client.is_configured(),
        "default_city": "Delhi-NCR",
        "version": settings.app_version,
    }


@app.get("/api/multi-agent-status", response_model=MultiAgentCommandResponse, tags=["Autonomous Agents"])
async def api_multi_agent_status(
    aqi: int = Query(default=428, ge=1, le=1500), city: str = Query(default="Delhi-NCR", max_length=100)
):
    """Returns real-time status and insights for Orchestrator and 6 Specialized AI Agents."""
    try:
        safe_city = _sanitize_text(city, "Delhi-NCR", 80)
        return get_multi_agent_status(aqi, safe_city)
    except Exception as e:
        logger.error(f"Error fetching multi-agent status: {e}")
        raise HTTPException(status_code=500, detail="Multi-agent status temporarily unavailable.") from e


@app.post("/api/what-if-simulate", response_model=WhatIfResponse, tags=["Simulation"])
async def api_what_if_simulate(req: WhatIfRequest):
    """Calculates live scenario what-if simulations for lifestyle and pollution shifts."""
    try:
        return simulate_what_if(req)
    except Exception as e:
        logger.error(f"Error running what-if simulation: {e}")
        raise HTTPException(status_code=400, detail="Invalid simulation parameters.") from e


@app.post("/api/safe-routes", response_model=RouteNavigationResponse, tags=["Navigation"])
async def api_safe_routes(data: SafeRouteRequest | dict[str, Any]):
    """Calculates particulate exposure and dosage across Highway, Canopy, and Metro routes with input sanitization."""
    try:
        origin, dest, aqi = _extract_route_params(data)
        return calculate_safe_routes(origin, dest, aqi)
    except Exception as e:
        logger.error(f"Error calculating safe routes: {e}")
        raise HTTPException(status_code=400, detail="Invalid route parameters.") from e


@app.post("/api/digital-twin-simulate", response_model=DigitalTwinResponse, tags=["Simulation"])
async def api_digital_twin_simulate(req: DigitalTwinRequest):
    """Simulates 60-minute indoor aerodynamic clearance trajectory."""
    try:
        return simulate_digital_twin(req)
    except Exception as e:
        logger.error(f"Error simulating digital twin: {e}")
        raise HTTPException(status_code=400, detail="Invalid digital twin parameters.") from e


@app.post("/api/hindi-voice-assist", response_model=HindiVoiceResponse, tags=["Voice AI"])
async def api_hindi_voice_assist(req: HindiVoiceRequest):
    """Processes Hindi hands-free voice interactions."""
    try:
        return process_hindi_voice_query(req)
    except Exception as e:
        logger.error(f"Error processing Hindi voice query: {e}")
        raise HTTPException(status_code=400, detail="Invalid voice query parameters.") from e


@app.get("/api/tracker/status", response_model=TrackerStatusResponse, tags=["Project Management"])
async def api_tracker_status():
    """Returns canonical project tracker status for all 10 planned development features."""
    return get_tracker_status()


# ================= TAILORED ROUTINES, IAQ HACKS & SUSTAINABLE ALTERNATIVES =================


@app.get("/api/agent/tailored-routine", response_model=TailoredRoutineResponse, tags=["AI Agents"])
@app.post("/api/agent/tailored-routine", response_model=TailoredRoutineResponse, tags=["AI Agents"])
async def api_tailored_routine(
    city: str = Query(default="Delhi-NCR", min_length=1, max_length=80),
    aqi: int = Query(default=420, ge=10, le=1500),
):
    """Generates hour-by-hour diurnal low-emission routine tailored to location and atmospheric inversion."""
    return generate_tailored_routine(_sanitize_text(city, "Delhi-NCR", 80), aqi)


@app.get("/api/agent/iaq-hacks", response_model=IAQHacksResponse, tags=["AI Agents"])
@app.post("/api/agent/iaq-hacks", response_model=IAQHacksResponse, tags=["AI Agents"])
async def api_iaq_hacks(
    room_sqft: float = Query(default=250.0, ge=20.0, le=5000.0),
    aqi: int = Query(default=420, ge=10, le=1500),
):
    """Provides physics-grounded indoor air quality hacks: Corsi-Rosenthal Box, flow shroud, and sash sealing."""
    return generate_iaq_hacks(room_sqft, aqi)


@app.get("/api/agent/sustainable-alternatives", response_model=SustainableAlternativesResponse, tags=["AI Agents"])
@app.post("/api/agent/sustainable-alternatives", response_model=SustainableAlternativesResponse, tags=["AI Agents"])
async def api_sustainable_alternatives(
    city: str = Query(default="Delhi-NCR", min_length=1, max_length=80),
    aqi: int = Query(default=420, ge=10, le=1500),
):
    """Recommends sustainable urban routine alternatives with carbon and particulate reduction metrics."""
    return generate_sustainable_alternatives(_sanitize_text(city, "Delhi-NCR", 80), aqi)
