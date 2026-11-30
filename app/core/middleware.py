"""
Enterprise Middleware Suite for Nirmala Amritvayu.
Implements:
1. Request ID / Correlation ID tracking with header-injection sanitization
2. Response latency tracking (X-Response-Time-Ms)
3. Bounded-memory Rate Limiting protection against DoS on expensive AI endpoints
4. Strict OWASP HTTP Security Headers (CSP, COOP, CORP, HSTS) & Caching
"""

import re
import time
import uuid
from typing import ClassVar

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from .config import settings
from .logging_config import logger

CORRELATION_ID_PATTERN = re.compile(r"[^A-Za-z0-9_.-]")
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://unpkg.com https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data: blob:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)
MAX_TRACKED_IPS = 1000


def _sanitize_correlation_id(raw_id: str | None) -> str:
    """Validates and sanitizes caller-provided X-Request-ID against header/log injection."""
    if not raw_id:
        return str(uuid.uuid4())
    cleaned = CORRELATION_ID_PATTERN.sub("", raw_id)[:64]
    return cleaned or str(uuid.uuid4())


class RequestCorrelationMiddleware(BaseHTTPMiddleware):
    """Assigns and propagates a unique Correlation ID for distributed tracing."""

    async def dispatch(self, request: Request, call_next):
        correlation_id = _sanitize_correlation_id(request.headers.get("X-Request-ID"))
        request.state.correlation_id = correlation_id
        start_time = time.perf_counter()

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["X-Request-ID"] = correlation_id
        response.headers["X-Response-Time-Ms"] = str(duration_ms)

        # Log request summary (static assets excluded to minimize noise)
        if not request.url.path.startswith("/static/"):
            logger.info(
                f"{request.method} {request.url.path} -> {response.status_code} ({duration_ms}ms) [id={correlation_id}]"
            )

        return response


def _apply_owasp_headers(request: Request, response) -> None:
    """Applies OWASP-recommended defense-in-depth security headers."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=(self), payment=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY

    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    if is_https:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"


class SecurityAndCacheMiddleware(BaseHTTPMiddleware):
    """Enforces OWASP-recommended HTTP security headers and intelligent browser caching."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        _apply_owasp_headers(request, response)

        if request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = (
                f"public, max-age={settings.static_cache_max_age_seconds}, "
                f"stale-while-revalidate={settings.static_cache_stale_seconds}"
            )

        return response


RATE_LIMITED_ENDPOINTS: tuple[str, ...] = (
    "/api/chat",
    "/api/vision-audit",
    "/api/what-if-simulate",
    "/api/digital-twin-simulate",
    "/api/hindi-voice-assist",
    "/api/set-api-key",
    "/api/agent/",
)


def _prune_stale_hits(hits: dict, now: float, window: float) -> None:
    """Evicts expired IP windows to prevent unbounded memory growth under churn."""
    if len(hits) <= MAX_TRACKED_IPS:
        return
    expired = [ip for ip, (start, _) in hits.items() if (now - start) > window]
    for ip in expired:
        hits.pop(ip, None)


def _check_client_rate_limit(hits: dict, ip: str, limit: int, window: float = 60.0) -> bool:
    """Returns True if the client IP has exceeded the allowed request limit within window."""
    now = time.time()
    _prune_stale_hits(hits, now, window)
    entry = hits.get(ip)
    if not entry or (now - entry[0]) > window:
        hits[ip] = (now, 1)
        return False
    window_start, count = entry
    if count >= limit:
        return True
    hits[ip] = (window_start, count + 1)
    return False


def _build_rate_limit_response(limit: int) -> JSONResponse:
    """Constructs standard RFC-compliant 429 Too Many Requests response."""
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Too many requests. Please slow down and try again in a moment.",
            "limit_per_minute": limit,
        },
        headers={"Retry-After": "30"},
    )


class SimpleRateLimiterMiddleware(BaseHTTPMiddleware):
    """
    Lightweight bounded in-memory IP rate limiter protecting against brute-force and DoS attacks.
    Enforces per-minute caps on high-cost AI, key configuration, and simulation endpoints.
    """

    # IP -> (timestamp_of_window_start, request_count)
    _hits: ClassVar[dict[str, tuple[float, int]]] = {}

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path.startswith(RATE_LIMITED_ENDPOINTS):
            client_ip = request.client.host if request.client else "unknown"
            limit = settings.ai_rate_limit_per_minute
            if _check_client_rate_limit(self._hits, client_ip, limit):
                logger.warning(f"Rate limit exceeded for client IP: {client_ip} on {path}")
                return _build_rate_limit_response(limit)

        return await call_next(request)
