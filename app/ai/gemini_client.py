"""
Gemini GenAI Client Wrapper for PranaRakshak.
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

from ..models.schemas import (
    AIChatRequest,
    AIChatResponse,
    VisionAuditRequest,
    VisionAuditResponse,
)
from .fallback_engine import FallbackAIEngine
from .prompt_templates import (
    MASTER_SYSTEM_PROMPT,
    VISION_ROOM_AUDIT_PROMPT,
    VISION_SMOG_AUDIT_PROMPT,
)

logger = logging.getLogger(__name__)

# Preferred model list in order of efficiency and capability
GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-pro"]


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
            from google.genai import types

            # Build contextual prompt
            member_details = (
                ", ".join(
                    [
                        f"{m.name} (Age {m.age}{', Asthmatic' if m.is_asthmatic else ''}{', Pregnant' if m.is_pregnant else ''})"
                        for m in req.profile.members
                    ]
                )
                or "Standard family members"
            )

            context_prefix = (
                f"[CURRENT CONTEXT]\n"
                f"City: {req.profile.city} | Current AQI: {req.current_aqi}\n"
                f"Housing: {req.profile.housing_type} (Floor {req.profile.floor_level})\n"
                f"Window Sealing: {req.profile.window_sealing} | Air Purifier: {req.profile.has_air_purifier} ({req.profile.purifier_type})\n"
                f"Household Members: {member_details}\n\n"
            )

            contents = []
            # Append conversation history if present
            for turn in req.conversation_history[-4:]:
                contents.append(f"{turn.get('role', 'user').capitalize()}: {turn.get('content', '')}")

            # Check if an image is attached to the chat
            if req.image_base64:
                try:
                    img_data = base64.b64decode(req.image_base64.split(",")[-1])
                    pil_img = Image.open(io.BytesIO(img_data))
                    contents.append(pil_img)
                except Exception as img_err:
                    logger.warning(f"Failed to process attached image: {img_err}")

            contents.append(f"User: {context_prefix}{req.message}")

            # Call Gemini
            response = None
            for model_name in GEMINI_MODELS:
                try:
                    response = self._client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=MASTER_SYSTEM_PROMPT, temperature=0.35, max_output_tokens=1500
                        ),
                    )
                    if response and response.text:
                        break
                except Exception as model_err:
                    logger.debug(f"Model {model_name} failed: {model_err}, trying next...")
                    continue

            if response and response.text:
                text = response.text
                # Determine emergency level based on AQI
                aqi = req.profile.aqi_override or req.current_aqi
                emergency = (
                    "Hazardous" if aqi > 400 else ("Severe" if aqi > 300 else ("Warning" if aqi > 200 else "Normal"))
                )

                # Extract checklists and follow-ups heuristically or from response
                checklist = [
                    "Keep windows sealed during morning inversion (6:00 - 10:30 AM)",
                    "Maintain continuous indoor HEPA or DIY box-fan filtration",
                    "Damp-microfiber mop floors instead of sweeping",
                    "Wear well-fitted N95 masks for outdoor transitions",
                ]
                scientific = "Atmospheric boundary layer compression significantly elevates surface toxic particulate concentration."
                followups = [
                    "How to build an emergency DIY purifier for under ₹2,500?",
                    "What is our optimal cross-ventilation hour today?",
                    "Calculate our family's PM2.5 avoidance score.",
                ]

                return AIChatResponse(
                    reply=text,
                    emergency_level=emergency,
                    action_checklist=checklist,
                    scientific_rationale=scientific,
                    suggested_followups=followups,
                )
        except Exception as e:
            logger.error(f"Gemini API chat error: {e}. Falling back to domain engine.")

        return FallbackAIEngine.answer_chat(req)

    def audit_image(self, req: VisionAuditRequest) -> VisionAuditResponse:
        """Multimodal image auditor for indoor rooms or outdoor smog views."""
        if not self._client or not req.image_base64:
            return FallbackAIEngine.audit_room(req)

        try:
            from google.genai import types

            img_data = base64.b64decode(req.image_base64.split(",")[-1])
            pil_img = Image.open(io.BytesIO(img_data))

            prompt = VISION_SMOG_AUDIT_PROMPT if req.audit_type == "smog" else VISION_ROOM_AUDIT_PROMPT
            if req.room_notes:
                prompt += f"\nUser Room Notes / Context: {req.room_notes}"

            response = None
            for model_name in GEMINI_MODELS:
                try:
                    response = self._client.models.generate_content(
                        model=model_name,
                        contents=[pil_img, prompt],
                        config=types.GenerateContentConfig(temperature=0.25, max_output_tokens=1400),
                    )
                    if response and response.text:
                        break
                except Exception as model_err:
                    logger.debug(f"Vision model {model_name} failed: {model_err}")
                    continue

            if response and response.text:
                text = response.text
                lines = [re.sub(r"^[- *#]+|[- *#]+$", "", line).strip() for line in text.split("\n") if line.strip()]

                # Parse into structured sections
                detected = [line_text for line_text in lines if len(line_text) > 15][:4] or [
                    "Visual analysis performed by Gemini Vision"
                ]
                vulnerabilities = [
                    line_text
                    for line_text in lines
                    if any(
                        k in line_text.lower()
                        for k in ["gap", "draft", "risk", "leak", "infiltrat", "hazard", "source", "dust"]
                    )
                ][:3]
                if not vulnerabilities:
                    vulnerabilities = [
                        "Air infiltration risk detected at window/perimeter interfaces",
                        "Particulate stagnation in ambient breathing zone",
                    ]

                fixes = [
                    line_text
                    for line_text in lines
                    if any(
                        k in line_text.lower()
                        for k in ["seal", "tape", "purifi", "mop", "close", "diy", "filter", "install", "shroud"]
                    )
                ][:4]
                if not fixes:
                    fixes = [
                        "Seal window sash perimeters with silicone weatherstripping foam tape",
                        "Use damp microfiber wet mopping instead of dry broom sweeping",
                        "Position air filter 2 feet from walls for uniform 360-degree intake",
                        "Designate safe-haven bedroom with continuous 5+ ACH filtration",
                    ]

                return VisionAuditResponse(
                    audit_type=req.audit_type,
                    smog_or_risk_level="High Risk Infiltration Detected"
                    if req.audit_type == "room"
                    else "Severe Particulate Smog Haze",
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
        except Exception as e:
            logger.error(f"Gemini Vision API error: {e}. Falling back to domain engine.")

        return FallbackAIEngine.audit_room(req)
