"""
FastAPI Main Application for PranaRakshak (प्राणरक्षक).
"""

import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .models.schemas import (
    HouseholdProfile, CADRCalculationRequest, CADRCalculationResponse,
    HealthImpactRequest, HealthImpactResponse, AIChatRequest, AIChatResponse,
    VisionAuditRequest, VisionAuditResponse,
    MultiAgentCommandResponse, WhatIfRequest, WhatIfResponse,
    RouteNavigationResponse, DigitalTwinRequest, DigitalTwinResponse,
    HindiVoiceRequest, HindiVoiceResponse
)
from .models.scientific_math import (
    calculate_cadr, compute_health_impact,
    simulate_what_if, calculate_safe_routes, simulate_digital_twin,
    get_multi_agent_status, process_hindi_voice_query
)
from .models.aqi_data import CITY_AQI_PRESETS, get_hourly_forecast
from .ai.gemini_client import GeminiClient

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="PranaRakshak (प्राणरक्षक) — Winter Smog & Clean Air Assistant",
    description="GenAI-powered clean-air assistant helping families and communities navigate severe winter smog and urban air pollution.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static assets
if (BASE_DIR / "static").exists():
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Global GenAI client instance
gemini_client = GeminiClient()

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    """Serves the main PranaRakshak Single Page Application."""
    index_file = BASE_DIR / "templates" / "index.html"
    if index_file.exists():
        return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Vayu-Rakshak is running...</h1>")

@app.get("/api/presets")
async def get_city_presets():
    """Returns preset data for major urban centers."""
    return JSONResponse(content=CITY_AQI_PRESETS)

@app.get("/api/inversion-forecast")
async def get_inversion_curve(aqi: int = 428):
    """Calculates diurnal temperature inversion forecast."""
    forecast = get_hourly_forecast(aqi)
    return JSONResponse(content={"current_aqi": aqi, "hourly_curve": forecast})

@app.post("/api/cadr-calculate", response_model=CADRCalculationResponse)
async def api_cadr_calculate(req: CADRCalculationRequest):
    """Calculates room CADR, ACH, filter life, and cost comparison."""
    try:
        return calculate_cadr(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/health-impact", response_model=HealthImpactResponse)
async def api_health_impact(req: HealthImpactRequest):
    """Calculates PM2.5 inhaled, avoided, cigarette equivalents, and CO2 reduction."""
    try:
        return compute_health_impact(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/chat", response_model=AIChatResponse)
async def api_chat(req: AIChatRequest):
    """Executes multi-agent AI consultation via Gemini or domain fallback."""
    try:
        return gemini_client.generate_chat_response(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/vision-audit", response_model=VisionAuditResponse)
async def api_vision_audit(req: VisionAuditRequest):
    """Performs multimodal room or outdoor smog vision inspection."""
    try:
        return gemini_client.audit_image(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/set-api-key")
async def api_set_api_key(data: dict):
    """Sets or updates the Gemini API key during runtime."""
    new_key = data.get("api_key", "").strip()
    if new_key:
        gemini_client.update_key(new_key)
        return {"status": "success", "message": "Gemini API key configured successfully!", "configured": True}
    return {"status": "error", "message": "API key cannot be empty", "configured": gemini_client.is_configured()}

@app.get("/api/status")
async def api_status():
    """Returns current status and GenAI readiness."""
    return {
        "status": "online",
        "gemini_active": gemini_client.is_configured(),
        "default_city": "Delhi-NCR",
        "version": "2.0.0"
    }

@app.get("/api/multi-agent-status", response_model=MultiAgentCommandResponse)
async def api_multi_agent_status(aqi: int = 428, city: str = "Delhi-NCR"):
    """Returns real-time status and insights for Orchestrator and 6 Specialized AI Agents."""
    try:
        return get_multi_agent_status(aqi, city)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/what-if-simulate", response_model=WhatIfResponse)
async def api_what_if_simulate(req: WhatIfRequest):
    """Calculates live scenario what-if simulations for lifestyle and pollution shifts."""
    try:
        return simulate_what_if(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/safe-routes", response_model=RouteNavigationResponse)
async def api_safe_routes(data: dict):
    """Calculates particulate exposure and dosage across Highway, Canopy, and Metro routes."""
    try:
        origin = data.get("origin", "Dwarka Sector 12")
        dest = data.get("destination", "Connaught Place")
        aqi = int(data.get("aqi", 428))
        return calculate_safe_routes(origin, dest, aqi)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/digital-twin-simulate", response_model=DigitalTwinResponse)
async def api_digital_twin_simulate(req: DigitalTwinRequest):
    """Simulates 60-minute indoor aerodynamic clearance trajectory."""
    try:
        return simulate_digital_twin(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/hindi-voice-assist", response_model=HindiVoiceResponse)
async def api_hindi_voice_assist(req: HindiVoiceRequest):
    """Processes Hindi hands-free voice interactions."""
    try:
        return process_hindi_voice_query(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
