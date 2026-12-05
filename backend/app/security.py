from __future__ import annotations

import asyncio
import hmac
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, WebSocket

from .config import settings


class SlidingWindowRateLimiter:
    """Async per-client sliding-window HTTP rate limiter."""

    def __init__(self, *, max_requests: int = 60, window_seconds: float = 60.0) -> None:
        self.max_requests = max(1, int(max_requests))
        self.window_seconds = max(1.0, float(window_seconds))
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        async with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded for protected trading endpoint.",
                    headers={"Retry-After": str(retry_after)},
                )
            bucket.append(now)

    def reset(self) -> None:
        self._buckets.clear()


def _extract_request_token(request: Request) -> str:
    auth_header = request.headers.get("authorization", "").strip()
    if auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()
    return request.headers.get("x-api-key", "").strip()


async def require_api_auth(request: Request) -> None:
    """Verify Bearer / X-API-Key token when QUANTLOOM_API_TOKEN is configured."""
    expected = settings.quantloom_api_token.strip()
    if not expected:
        return
    provided = _extract_request_token(request)
    if not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing QuantLoom API token.",
        )


def _client_key(request: Request, scope: str) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{scope}:{host}"


broker_api_rate_limiter = SlidingWindowRateLimiter(
    max_requests=settings.broker_api_rate_limit_per_min,
    window_seconds=60.0,
)
kill_switch_rate_limiter = SlidingWindowRateLimiter(
    max_requests=settings.kill_switch_rate_limit_per_min,
    window_seconds=60.0,
)


async def enforce_broker_rate_limit(request: Request) -> None:
    await broker_api_rate_limiter.check(_client_key(request, "brokers"))


async def enforce_kill_switch_rate_limit(request: Request) -> None:
    await kill_switch_rate_limiter.check(_client_key(request, "kill_switch"))


async def verify_websocket_security(websocket: WebSocket) -> bool:
    """Verify WebSocket Origin allow-list and optional QUANTLOOM_API_TOKEN."""
    origin = (websocket.headers.get("origin") or "").strip().rstrip("/")
    allowed_origins = {o.strip().rstrip("/") for o in settings.cors_origins if o.strip()}
    if origin and allowed_origins and origin not in allowed_origins and "*" not in allowed_origins:
        await websocket.close(code=1008)
        return False

    expected = settings.quantloom_api_token.strip()
    if expected:
        auth_header = (websocket.headers.get("authorization") or "").strip()
        bearer = auth_header[7:].strip() if auth_header.lower().startswith("bearer ") else ""
        provided = (
            websocket.query_params.get("token", "").strip()
            or websocket.headers.get("x-api-key", "").strip()
            or bearer
        )
        if not provided or not hmac.compare_digest(provided, expected):
            await websocket.close(code=1008)
            return False

    return True
