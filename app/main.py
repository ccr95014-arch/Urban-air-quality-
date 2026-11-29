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
    VisionAuditRequest, VisionAuditResponse
)
from .models.scientific_math import calculate_cadr, compute_health_impact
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
        "version": "1.0.0"
    }
