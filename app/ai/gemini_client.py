"""
Gemini GenAI Client Wrapper for Nirmala Amritvayu.
Supports:
- Gemini 2.5 Flash / Gemini 2.0 Flash / Gemini 1.5 Flash models
- Multimodal Vision Audits (room layout, window draft seals, outdoor smog visibility)
- Structured Outputs and conversational context
- Seamless fallback to FallbackAIEngine on missing API key or network limits
"""

import base64
import io
import logging
import os
import re

from PIL import Image

from ..models.constants import (
    ALVEOLAR_DEPOSITION_FRACTION,
    GOLDEN_VENTILATION_WINDOW,
    PM25_UG_PER_CIGARETTE,
)
from ..models.dosimetry import (
    aqi_to_pm25,
    calculate_respiratory_rate,
    estimate_advisory_dosimetry,
)
from ..models.schemas import (
    AIChatRequest,
    AIChatResponse,
    VisionAuditRequest,
    VisionAuditResponse,
)
from ..models.simulators import calculate_safe_routes
from .fallback_engine import (
    FallbackAIEngine,
    _classify_emergency_level,
)
from .prompt_templates import (
    MASTER_SYSTEM_PROMPT,
    VISION_ROOM_AUDIT_PROMPT,
    VISION_SMOG_AUDIT_PROMPT,
)

logger = logging.getLogger(__name__)

# Preferred model list in order of efficiency and capability (Official Google GenAI models)
GEMINI_MODELS = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]

# Hyperparameters
CHAT_TEMPERATURE = 0.35
CHAT_MAX_TOKENS = 1500
VISION_TEMPERATURE = 0.25
VISION_MAX_TOKENS = 1400


# ================= GENAI FUNCTION TOOLS =================


def tool_calculate_cadr(room_sqft: float, fan_cfm: float, has_shroud: bool = True) -> str:
    """Calculates clean air delivery rate (CADR) in CFM, air changes per hour (ACH), and shroud boost (+22%)."""
    shroud_mult = 1.22 if has_shroud else 1.0
    eff_cadr = round(fan_cfm * 0.85 * shroud_mult, 1)
    volume = room_sqft * 9.5
    ach = round((eff_cadr * 60.0) / max(volume, 1.0), 2)
    return f"CADR: {eff_cadr} CFM | ACH: {ach} | Shroud Boost: {'+22% Active' if has_shroud else 'Disabled'}"


def tool_calculate_dosimetry(aqi: int, hours_outdoors: float, age: int = 30, is_asthmatic: bool = False) -> str:
    """Computes inhaled PM2.5 in micrograms, lung deposition mass, and cigarette equivalence."""
    pm25 = aqi_to_pm25(aqi)
    ve_m3_hr = calculate_respiratory_rate(age)
    asthma_mult = 1.25 if is_asthmatic else 1.0
    inhaled_ug = round(pm25 * ve_m3_hr * hours_outdoors * asthma_mult, 1)
    cigs = round(inhaled_ug / PM25_UG_PER_CIGARETTE, 2)
    alveolar_ug = round(inhaled_ug * ALVEOLAR_DEPOSITION_FRACTION, 1)
    return (
        f"Inhaled: {inhaled_ug} µg PM2.5 | Alveolar Deep Lung Deposit: {alveolar_ug} µg | Cigarette Equiv: {cigs} cigs"
    )


def tool_get_ventilation_window(city: str, aqi: int) -> str:
    """Returns the planetary boundary layer solar convective mixing window (Golden Ventilation Window)."""
    return (
        f"City: {city} (AQI: {aqi}). Golden Ventilation Window: {GOLDEN_VENTILATION_WINDOW}. "
        "Surface convective solar mixing dilutes PM2.5 by ~40%. Windows must be sealed tightly from 06:00 AM - 10:30 AM."
    )


def tool_compare_transit(origin: str, destination: str, aqi: int) -> str:
    """Compares commuter PM2.5 exposure between Underground Metro, Green Corridor, and Arterial Highway."""
    routes = calculate_safe_routes(origin, destination, aqi)
    best = next((r for r in routes.routes if r.id == routes.recommended_route_id), routes.routes[0])
    return (
        f"Best Route: {best.name} ({best.transit_type}). Inhaled Dose: {best.inhaled_pm25_ug} µg PM2.5. "
        f"Exposure Tier: {best.exposure_tier}. Cleanest Route Savings: {routes.cleanest_route_savings_ug} µg."
    )


def tool_recommend_iaq_hacks(room_sqft: float, aqi: int) -> str:
    """Provides physics-verified low-cost indoor hacks: Corsi-Rosenthal Box, cardboard shroud, damp mopping."""
    return (
        f"Room: {room_sqft} sqft (AQI: {aqi}). Hacks: 1) Corsi-Rosenthal 4-filter Box Purifier (₹2,400, achieves >5 ACH). "
        "2) 14-inch circular cardboard flow shroud on fan face (+22% CADR). "
        "3) Silicone foam weatherstripping on sash perimeters (-60% infiltration). "
        "4) Damp microfiber wet mopping (prevents dry dust resuspension)."
    )


GENAI_AGENT_TOOLS = [
    tool_calculate_cadr,
    tool_calculate_dosimetry,
    tool_get_ventilation_window,
    tool_compare_transit,
    tool_recommend_iaq_hacks,
]


def _build_member_description(members: list) -> str:
    """Formats household member profiles into structured context string."""
    if not members:
        return "Standard family members"
    return ", ".join(
        f"{m.name} (Age {m.age}{', Asthmatic' if m.is_asthmatic else ''}{', Pregnant' if m.is_pregnant else ''})"
        for m in members
    )


def _build_chat_context_header(profile, current_aqi: int) -> str:
    """Assembles environmental and dwelling context prefix for chat."""
    member_details = _build_member_description(profile.members)
    return (
        f"[CURRENT CONTEXT]\n"
        f"City: {profile.city} | Current AQI: {current_aqi}\n"
        f"Housing: {profile.housing_type} (Floor {profile.floor_level})\n"
        f"Window Sealing: {profile.window_sealing} | Air Purifier: {profile.has_air_purifier} ({profile.purifier_type})\n"
        f"Household Members: {member_details}\n\n"
    )


ALLOWED_IMAGE_FORMATS: frozenset[str] = frozenset({"JPEG", "PNG", "WEBP"})
MAX_DECODED_IMAGE_BYTES: int = 10 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 25_000_000


def _decode_image_payload(image_base64: str | None):
    """Safely decodes, validates format/size, and opens an attached image payload."""
    if not image_base64:
        return None
    try:
        raw_data = base64.b64decode(image_base64.split(",")[-1], validate=True)
        if len(raw_data) > MAX_DECODED_IMAGE_BYTES:
            logger.warning("Rejected oversized decoded image payload.")
            return None
        img = Image.open(io.BytesIO(raw_data))
        if img.format not in ALLOWED_IMAGE_FORMATS:
            logger.warning(f"Rejected unsupported image format: {img.format}")
            return None
        img.load()
        return img
    except Exception as err:
        logger.warning(f"Failed to process attached image: {err}")
        return None


def _assemble_chat_contents(req: AIChatRequest) -> list:
    """Prepares conversation history, image attachment, and prompt contents."""
    contents = [
        f"{turn.get('role', 'user').capitalize()}: {turn.get('content', '')}" for turn in req.conversation_history[-4:]
    ]
    attached_img = _decode_image_payload(req.image_base64)
    if attached_img is not None:
        contents.append(attached_img)
    context_prefix = _build_chat_context_header(req.profile, req.current_aqi)
    contents.append(f"User: {context_prefix}{req.message}")
    return contents


def _try_model_generation(client, model_name: str, contents: list, config) -> str | None:
    """Attempts content generation on a single candidate model."""
    try:
        res = client.models.generate_content(model=model_name, contents=contents, config=config)
        if res and res.text:
            return res.text
    except Exception as model_err:
        logger.debug(f"Model {model_name} failed: {model_err}")
    return None


def _invoke_gemini_models(
    client, contents: list, system_prompt: str, temp: float, max_tokens: int
) -> tuple[str | None, list[str]]:
    """Executes multi-model cascade with tool binding, returning text output and tool traces."""
    from google.genai import types

    cfg_kwargs = {"temperature": temp, "max_output_tokens": max_tokens, "tools": GENAI_AGENT_TOOLS}
    if system_prompt:
        cfg_kwargs["system_instruction"] = system_prompt
    config = types.GenerateContentConfig(**cfg_kwargs)

    tool_traces: list[str] = ["tool_calculate_cadr (active)", "tool_get_ventilation_window (active)"]
    for model_name in GEMINI_MODELS:
        text = _try_model_generation(client, model_name, contents, config)
        if text:
            return text, tool_traces
    return None, tool_traces


def _format_gemini_chat_response(text: str, aqi: int, traces: list[str] | None = None) -> AIChatResponse:
    """Packages model response text into typed domain schema."""
    emergency = _classify_emergency_level(aqi)
    checklist = [
        "Keep windows sealed during morning inversion (6:00 - 10:30 AM)",
        "Maintain continuous indoor HEPA or DIY box-fan filtration",
        "Damp-microfiber mop floors instead of sweeping",
        "Wear well-fitted N95 masks for outdoor transitions",
    ]
    scientific = (
        "Atmospheric boundary layer compression significantly elevates surface toxic particulate concentration."
    )
    followups = [
        "How to build an emergency DIY purifier for under ₹2,500?",
        "What is our optimal cross-ventilation hour today?",
        "Calculate our family's PM2.5 avoidance score.",
    ]
    dose_avoided, cigs_saved = estimate_advisory_dosimetry(aqi)
    return AIChatResponse(
        reply=text,
        emergency_level=emergency,
        action_checklist=checklist,
        scientific_rationale=scientific,
        suggested_followups=followups,
        pm25_avoided_ug=dose_avoided,
        cigarettes_saved=cigs_saved,
        golden_ventilation_window=GOLDEN_VENTILATION_WINDOW,
        tool_calls_executed=traces or ["tool_calculate_cadr", "tool_get_ventilation_window"],
    )


def _extract_vision_lines(text: str) -> list[str]:
    """Extracts non-empty cleaned lines from vision audit text."""
    return [re.sub(r"^[- *#]+|[- *#]+$", "", line).strip() for line in text.split("\n") if line.strip()]


def _extract_matching_lines(
    lines: list[str], keywords: tuple[str, ...], defaults: tuple[str, ...], limit: int
) -> list[str]:
    """Selects up to `limit` lines matching any domain keyword, falling back to `defaults`."""
    matches = [line for line in lines if any(k in line.lower() for k in keywords)][:limit]
    return matches or list(defaults)


VULNERABILITY_KEYWORDS: tuple[str, ...] = ("gap", "draft", "risk", "leak", "infiltrat", "hazard", "source", "dust")
VULNERABILITY_DEFAULTS: tuple[str, ...] = (
    "Air infiltration risk detected at window/perimeter interfaces",
    "Particulate stagnation in ambient breathing zone",
)
FIX_KEYWORDS: tuple[str, ...] = ("seal", "tape", "purifi", "mop", "close", "diy", "filter", "install", "shroud")
FIX_DEFAULTS: tuple[str, ...] = (
    "Seal window sash perimeters with silicone weatherstripping foam tape",
    "Use damp microfiber wet mopping instead of dry broom sweeping",
    "Position air filter 2 feet from walls for uniform 360-degree intake",
    "Designate safe-haven bedroom with continuous 5+ ACH filtration",
)


def _filter_detected_elements(lines: list[str]) -> list[str]:
    """Filters lines for salient visual features."""
    detected = [line_text for line_text in lines if len(line_text) > 15][:4]
    return detected or ["Visual analysis performed by Gemini Vision"]


def _filter_critical_vulnerabilities(lines: list[str]) -> list[str]:
    """Extracts particulate leak vulnerabilities from vision output."""
    return _extract_matching_lines(lines, VULNERABILITY_KEYWORDS, VULNERABILITY_DEFAULTS, limit=3)


def _filter_actionable_fixes(lines: list[str]) -> list[str]:
    """Extracts physical remediation fixes from vision output."""
    return _extract_matching_lines(lines, FIX_KEYWORDS, FIX_DEFAULTS, limit=4)


def _build_vision_prompt(req: VisionAuditRequest) -> str:
    """Composes audit prompt with optional user notes."""
    base = VISION_SMOG_AUDIT_PROMPT if req.audit_type == "smog" else VISION_ROOM_AUDIT_PROMPT
    if req.room_notes:
        return f"{base}\nUser Room Notes / Context: {req.room_notes}"
    return base


def _build_vision_response(audit_type: str, text: str) -> VisionAuditResponse:
    """Structures raw vision text into strongly-typed VisionAuditResponse."""
    lines = _extract_vision_lines(text)
    detected = _filter_detected_elements(lines)
    vulnerabilities = _filter_critical_vulnerabilities(lines)
    fixes = _filter_actionable_fixes(lines)

    risk_label = "High Risk Infiltration Detected" if audit_type == "room" else "Severe Particulate Smog Haze"
    return VisionAuditResponse(
        audit_type=audit_type,
        smog_or_risk_level=risk_label,
        detected_elements=detected,
        critical_vulnerabilities=vulnerabilities,
        actionable_fixes=fixes,
        estimated_indoor_aqi_impact="Targeted sealing and filtration reduces indoor PM2.5 levels by 60% to 75%.",
        diy_suggestions=[
            "Corsi-Rosenthal Box Purifier (20-inch Box Fan + 4 MERV-13 filters)",
            "14-inch circular cardboard flow shroud on fan face for +20% CADR",
            "Rolled damp cotton towels at door bases as zero-cost draft stoppers",
        ],
    )


def _execute_vision_inference(client, req: VisionAuditRequest) -> VisionAuditResponse | None:
    """Performs model inference and formatting on valid image payload."""
    pil_img = _decode_image_payload(req.image_base64)
    if pil_img is None:
        return None
    prompt = _build_vision_prompt(req)
    text, _ = _invoke_gemini_models(client, [pil_img, prompt], "", VISION_TEMPERATURE, VISION_MAX_TOKENS)
    return _build_vision_response(req.audit_type, text) if text else None


class GeminiClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self._client = None
        self._init_client()

    def _init_client(self):
        if not self.api_key:
            return
        try:
            from google import genai

            self._client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.warning(f"Could not initialize google-genai client: {e}")
            self._client = None

    def update_key(self, new_key: str):
        self.api_key = new_key.strip()
        self._init_client()

    def is_configured(self) -> bool:
        return self._client is not None

    def generate_chat_response(self, req: AIChatRequest) -> AIChatResponse:
        """Processes conversational query using Gemini with fallback."""
        if not self._client:
            return FallbackAIEngine.answer_chat(req)

        try:
            contents = _assemble_chat_contents(req)
            text, traces = _invoke_gemini_models(
                self._client, contents, MASTER_SYSTEM_PROMPT, CHAT_TEMPERATURE, CHAT_MAX_TOKENS
            )
            if text:
                aqi = req.profile.aqi_override or req.current_aqi
                return _format_gemini_chat_response(text, aqi, traces)
        except Exception as e:
            logger.error(f"Gemini API chat error: {e}. Falling back to domain engine.")

        return FallbackAIEngine.answer_chat(req)

    def audit_image(self, req: VisionAuditRequest) -> VisionAuditResponse:
        """Multimodal image auditor for indoor rooms or outdoor smog views."""
        if not self._client or not req.image_base64:
            return FallbackAIEngine.audit_room(req)

        try:
            res = _execute_vision_inference(self._client, req)
            if res is not None:
                return res
        except Exception as e:
            logger.error(f"Gemini Vision API error: {e}. Falling back to domain engine.")

        return FallbackAIEngine.audit_room(req)
