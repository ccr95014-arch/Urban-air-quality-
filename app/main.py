"""
FastAPI Main Application for PranaRakshak (प्राणरक्षक).
"""

import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware

from .models.schemas import (
    HouseholdProfile, CADRCalculationRequest, CADRCalculationResponse,
    HealthImpactRequest, HealthImpactResponse, AIChatRequest, AIChatResponse,
    VisionAuditRequest, VisionAuditResponse,
    MultiAgentCommandResponse, WhatIfRequest, WhatIfResponse,
    RouteNavigationResponse, DigitalTwinRequest, DigitalTwinResponse,
    HindiVoiceRequest, HindiVoiceResponse,
    TrackerStatusResponse, TrackerTask, TrackerSubtask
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

# Compression Middleware for high efficiency
app.add_middleware(GZipMiddleware, minimum_size=500)

@app.middleware("http")
async def security_and_cache_middleware(request: Request, call_next):
    """Enforces modern HTTP security headers and optimal caching policies."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=(self)"
    
    # Static asset caching policy
    if request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "public, max-age=86400, stale-while-revalidate=3600"
    return response

# Mount static assets
if (BASE_DIR / "static").exists():
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
elif (BASE_DIR.parent / "static").exists():
    app.mount("/static", StaticFiles(directory=str(BASE_DIR.parent / "static")), name="static")

# Global GenAI client instance
gemini_client = GeminiClient()

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    """Serves the main PranaRakshak Single Page Application."""
    index_file = BASE_DIR / "templates" / "index.html"
    if not index_file.exists():
        index_file = BASE_DIR.parent / "index.html"
    if index_file.exists():
        return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Vayu-Rakshak is running on Render...</h1>")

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
    """Performs multimodal room or outdoor smog vision inspection with security validation."""
    try:
        if len(req.image_base64) > 15 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Payload too large: Image exceeds 10MB limit.")
        return gemini_client.audit_image(req)
    except HTTPException:
        raise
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
    """Calculates particulate exposure and dosage across Highway, Canopy, and Metro routes with input sanitization."""
    try:
        origin = str(data.get("origin", "Dwarka Sector 12")).strip()[:100]
        dest = str(data.get("destination", "Connaught Place")).strip()[:100]
        raw_aqi = int(data.get("aqi", 428))
        aqi = max(10, min(1500, raw_aqi))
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

@app.get("/api/tracker/status", response_model=TrackerStatusResponse)
async def api_tracker_status():
    """Returns canonical project tracker status for all 10 planned development features."""
    tasks = [
        TrackerTask(
            id=1,
            title="Real-time AQI with Source and Timestamp",
            category="Data Ingestion & Monitoring",
            priority="High",
            status="Completed",
            tabLink="dashboard",
            description="Replace static AQI values with dynamic real-time particulate metrics, display authoritative monitoring source, and provide real-time last-updated timestamps.",
            subtasks=[
                TrackerSubtask(text="Dynamic particulate streaming (PM2.5, PM10, Temp, Humidity, Wind)", completed=True),
                TrackerSubtask(text="Display data source (CPCB / Regional Monitoring Stations)", completed=True),
                TrackerSubtask(text="Live updated timestamp counter in top navigation bar & dashboard", completed=True)
            ],
            lastUpdated="2026-11-29 10:20 IST"
        ),
        TrackerTask(
            id=2,
            title="Multi-Agent AI Command Centre",
            category="Autonomous Multi-Agent Swarm",
            priority="Critical",
            status="Completed",
            tabLink="multiagent",
            description="Decentralized multi-agent intelligence consisting of a Central Orchestrator and 6 specialized subagents orchestrating clean air defense with real-time consensus.",
            subtasks=[
                TrackerSubtask(text="Main AI Orchestrator (threat aggregation & agent consensus engine)", completed=True),
                TrackerSubtask(text="AQI & Inversion Meteorology Agent (nocturnal cap compression)", completed=True),
                TrackerSubtask(text="Prediction Agent (3-hour flash & 24-hour diurnal trajectory)", completed=True),
                TrackerSubtask(text="Family Agent (vulnerability profiling & minute ventilation)", completed=True),
                TrackerSubtask(text="Health Agent (respiratory dosimetry & cigarette equivalence)", completed=True),
                TrackerSubtask(text="Vision Agent (multimodal room leak & HEPA filter audit)", completed=True),
                TrackerSubtask(text="Action Agent (zero-cost routine nudges & CADR calculations)", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=3,
            title="AI Family Air Guardian",
            category="Health & Personalization",
            priority="Critical",
            status="Completed",
            tabLink="family",
            description="Family member profiles, individualized pollution protection, and personalized daily recommendations based on clinical vulnerabilities.",
            subtasks=[
                TrackerSubtask(text="Dynamic family member profiles (Infants, Asthmatic Seniors, Commuters)", completed=True),
                TrackerSubtask(text="Biometric minute ventilation (Ve) respiratory dosimetry calculations", completed=True),
                TrackerSubtask(text="Individualized daily action plans & Berkeley Earth cigarette equivalence", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=4,
            title="Predictive Smog Alerts",
            category="Forecasting & Inversion Dynamics",
            priority="High",
            status="Completed",
            tabLink="dashboard",
            description="3-hour pollution flash forecast, 24-hour diurnal planetary boundary layer trajectory, and convective solar ventilation window detection.",
            subtasks=[
                TrackerSubtask(text="3-hour emergency flash surge alerts with wind deceleration triggers", completed=True),
                TrackerSubtask(text="24-hour diurnal thermal inversion curve with Chart.js visualization", completed=True),
                TrackerSubtask(text="Solar convective ventilation window detection (12 PM – 3 PM)", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=5,
            title="AI Safe Route Navigator",
            category="Urban Navigation & Exposure Minimization",
            priority="High",
            status="Completed",
            tabLink="routes",
            description="Multi-route particulate exposure comparison between arterial highways, tree canopy corridors, and underground metro networks.",
            subtasks=[
                TrackerSubtask(text="Compare multiple route topologies (Highway vs Canopy vs Metro)", completed=True),
                TrackerSubtask(text="Real-time inhaled dosage estimation (micrograms PM2.5 absorbed)", completed=True),
                TrackerSubtask(text="Automated lowest-exposure travel recommendation engine", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=6,
            title="What-if Pollution Simulator",
            category="Interactive Scenario Analytics",
            priority="Medium",
            status="Completed",
            tabLink="whatif",
            description="Interactive scenario sandbox to simulate outdoor smog spikes, DIY purifiers, N95 respirators, and window sealing with instant environmental impact metrics.",
            subtasks=[
                TrackerSubtask(text="Interactive scenario variable controls (Outdoor AQI, Purifier, Sealing, Mask)", completed=True),
                TrackerSubtask(text="Live comparative particulate charts & delta calculation", completed=True),
                TrackerSubtask(text="Quantified particulate mass avoided (micrograms) & % exposure reduction", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=7,
            title="Voice Assistant in Hindi",
            category="Multimodal Voice & NLP",
            priority="High",
            status="Completed",
            tabLink="copilot",
            description="Hands-free voice assistant supporting Hindi, English, and Hinglish speech recognition (STT) and natural audio synthesis (TTS).",
            subtasks=[
                TrackerSubtask(text="Web Speech Recognition for hands-free Hindi / Hinglish input", completed=True),
                TrackerSubtask(text="SpeechSynthesis audio response engine in clear Hindi accent", completed=True),
                TrackerSubtask(text="Devanagari clean-air semantic parser with scientific heuristic fallback", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=8,
            title="Indoor Air Quality Digital Twin",
            category="Physics & Spatial Simulation",
            priority="High",
            status="Completed",
            tabLink="digitaltwin",
            description="Room-level air quality simulation modeling 60-minute spatial clearance decay curves, air changes per hour (ACH), and purifier placement optimization.",
            subtasks=[
                TrackerSubtask(text="Room dimensions, ceiling height, and CADR first-order decay equation", completed=True),
                TrackerSubtask(text="Optimal air purifier placement & cross-ventilation flow suggestions", completed=True),
                TrackerSubtask(text="Room-level air quality timeline visualization & time-to-safe metric", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=9,
            title="Community Clean Air Challenge",
            category="Civic Participation & Gamification",
            priority="Medium",
            status="Completed",
            tabLink="community",
            description="Housing society & school clean air challenges, collective emission reductions, real-time leaderboard, and gamified achievement badges.",
            subtasks=[
                TrackerSubtask(text="Society & neighborhood clean air leaderboard with real-time scoring", completed=True),
                TrackerSubtask(text="Weekly community challenges (e.g., Carpool, DG Set Moratorium)", completed=True),
                TrackerSubtask(text="Achievement badges (Clean Air Champion, Inversion Warrior)", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        ),
        TrackerTask(
            id=10,
            title="Offline Emergency Protection Mode",
            category="System Resilience & High Availability",
            priority="Critical",
            status="Completed",
            tabLink="dashboard",
            description="Zero-network offline protection mode with client-side physics engines, cached emergency checklists, and last-updated AQI memory.",
            subtasks=[
                TrackerSubtask(text="Offline safety guidance & protocol caching in localStorage", completed=True),
                TrackerSubtask(text="Emergency winter smog survival checklist with one-tap offline view", completed=True),
                TrackerSubtask(text="Last known AQI information preservation & offline fallback status badge", completed=True)
            ],
            lastUpdated="2026-11-29 10:21 IST"
        )
    ]
    return TrackerStatusResponse(
        total_tasks=len(tasks),
        completed_tasks=len(tasks),
        in_progress_tasks=0,
        not_started_tasks=0,
        percentage=100,
        tasks=tasks
    )

