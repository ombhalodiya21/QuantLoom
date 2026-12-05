import asyncio
import contextlib
import json
import time
from collections.abc import Awaitable, Callable

import httpx
import websockets

from .base import (
    LiveTick,
    MarketDataProvider,
    OHLCVBar,
    ProviderNotConfiguredError,
    ProviderRateLimitError,
    normalize_utc_timestamp,
)

_FINNHUB_REST_BASE = "https://finnhub.io/api/v1"
FINNHUB_WS_URL = "wss://ws.finnhub.io"
FINNHUB_FREE_TIER_MAX_SYMBOLS = 50

_RESOLUTION_MAP: dict[str, tuple[str, int]] = {
    "1m": ("1", 60 * 240),
    "5m": ("5", 5 * 60 * 240),
    "15m": ("15", 15 * 60 * 240),
    "1h": ("60", 60 * 60 * 240),
    "1d": ("D", 86400 * 240),
}


def normalize_finnhub_symbol(symbol: str) -> str:
    cleaned = symbol.strip().upper()
    if "/" in cleaned and len(cleaned) == 7:
        base, quote = cleaned.split("/", 1)
        return f"OANDA:{base}_{quote}"
    return cleaned


class FinnhubProvider(MarketDataProvider):
    """Global stock & forex quotes/trades with 429 exponential backoff (max 50 WS symbols)."""

    name = "finnhub"
    label = "Finnhub"
    max_ws_symbols = FINNHUB_FREE_TIER_MAX_SYMBOLS

    def __init__(
        self,
        api_key: str = "",
        transport: httpx.AsyncBaseTransport | None = None,
        backoff_base: float = 0.5,
    ) -> None:
        self._api_key = api_key.strip()
        self._transport = transport
        self._backoff_base = backoff_base

    def is_configured(self) -> bool:
        return bool(self._api_key)

    def status_badge(self) -> str | None:
        return None if self.is_configured() else "Connect Finnhub"

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=10.0, transport=self._transport)

    async def _get_with_backoff(
        self,
        path: str,
        params: dict[str, str | int],
        max_retries: int = 3,
    ) -> dict[str, object]:
        if not self.is_configured():
            raise ProviderNotConfiguredError("Finnhub API key is not configured.")

        query = {**params, "token": self._api_key}
        async with self._client() as client:
            for attempt in range(max_retries + 1):
                response = await client.get(f"{_FINNHUB_REST_BASE}{path}", params=query)
                if response.status_code != 429:
                    response.raise_for_status()
                    data = response.json()
                    return data if isinstance(data, dict) else {}

                if attempt >= max_retries:
                    raise ProviderRateLimitError(
                        "Finnhub HTTP 429 rate limit exceeded after retries"
                    )

                retry_after = response.headers.get("Retry-After")
                delay = (
                    float(retry_after)
                    if retry_after and retry_after.replace(".", "", 1).isdigit()
                    else self._backoff_base * (2**attempt)
                )
                await asyncio.sleep(delay)

        raise ProviderRateLimitError("Finnhub rate limit exceeded")

    async def get_candles(
        self,
        symbol: str,
        timeframe: str = "1h",
        limit: int = 200,
    ) -> list[OHLCVBar]:
        resolution, lookback_seconds = _RESOLUTION_MAP.get(timeframe, ("60", 60 * 60 * 240))
        now = int(time.time())
        clean_symbol = normalize_finnhub_symbol(symbol)
        endpoint = "/forex/candle" if clean_symbol.startswith("OANDA:") else "/stock/candle"

        data = await self._get_with_backoff(
            endpoint,
            {
                "symbol": clean_symbol,
                "resolution": resolution,
                "from": now - lookback_seconds,
                "to": now,
            },
        )
        if data.get("s") != "ok":
            return []

        timestamps = data.get("t") or []
        if not isinstance(timestamps, list):
            return []

        opens = data.get("o") or []
        highs = data.get("h") or []
        lows = data.get("l") or []
        closes = data.get("c") or []
        volumes = data.get("v") or [0.0] * len(timestamps)

        open_list = opens if isinstance(opens, list) else []
        high_list = highs if isinstance(highs, list) else []
        low_list = lows if isinstance(lows, list) else []
        close_list = closes if isinstance(closes, list) else []
        vol_list = volumes if isinstance(volumes, list) else []

        bars: list[OHLCVBar] = []
        slice_start = max(0, len(timestamps) - limit)
        for pos in range(slice_start, len(timestamps)):
            bars.append(
                OHLCVBar(
                    timestamp=normalize_utc_timestamp(timestamps[pos], default_tz="UTC"),
                    open=float(open_list[pos]),
                    high=float(high_list[pos]),
                    low=float(low_list[pos]),
                    close=float(close_list[pos]),
                    volume=max(0.0, float(vol_list[pos])) if pos < len(vol_list) else 0.0,
                )
            )
        return bars

    async def get_quote(self, symbol: str) -> LiveTick:
        clean_symbol = normalize_finnhub_symbol(symbol)
        data = await self._get_with_backoff("/quote", {"symbol": clean_symbol})
        raw_c = data.get("c", 0.0)
        raw_dp = data.get("dp", 0.0)
        raw_t = data.get("t", int(time.time()))
        price = float(raw_c) if isinstance(raw_c, int | float | str) else 0.0
        change_pct = float(raw_dp) if isinstance(raw_dp, int | float | str) else 0.0
        stamp = (
            normalize_utc_timestamp(raw_t, default_tz="UTC")
            if isinstance(raw_t, int | float | str)
            else int(time.time())
        )
        return LiveTick(
            symbol=symbol.strip().upper(),
            price=price,
            bid=price,
            ask=price,
            change_pct=round(change_pct, 4),
            timestamp=stamp,
            source=self.name,
        )

    async def stream_quotes(
        self,
        symbols: list[str],
        on_tick: Callable[[LiveTick], Awaitable[None]],
        stop_event: asyncio.Event,
    ) -> None:
        """Stream Finnhub trades via WS (<=50 free-tier symbols) with backoff and ping/pong."""
        if not self.is_configured():
            return
        targets = [normalize_finnhub_symbol(sym) for sym in symbols if sym.strip()][
            :FINNHUB_FREE_TIER_MAX_SYMBOLS
        ]
        if not targets:
            return

        ws_url = f"{FINNHUB_WS_URL}?token={self._api_key}"
        backoff = 1.0
        while not stop_event.is_set():
            try:
                async with websockets.connect(
                    ws_url,
                    ping_interval=20,
                    ping_timeout=20,
                    close_timeout=5,
                ) as ws:
                    for sym in targets:
                        await ws.send(json.dumps({"type": "subscribe", "symbol": sym}))
                    backoff = 1.0
                    while not stop_event.is_set():
                        raw = await asyncio.wait_for(ws.recv(), timeout=35.0)
                        payload = json.loads(raw)
                        if payload.get("type") != "trade":
                            continue
                        for item in payload.get("data") or []:
                            px = float(item.get("p", 0.0) or 0.0)
                            if px <= 0:
                                continue
                            ts = normalize_utc_timestamp(
                                item.get("t", int(time.time() * 1000)),
                                default_tz="UTC",
                            )
                            tick = LiveTick(
                                symbol=str(item.get("s", "")).upper(),
                                price=px,
                                bid=px,
                                ask=px,
                                change_pct=0.0,
                                timestamp=ts,
                                source=self.name,
                            )
                            await on_tick(tick)
            except asyncio.CancelledError:
                raise
            except Exception:
                if stop_event.is_set():
                    break
                with contextlib.suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(stop_event.wait(), timeout=backoff)
                backoff = min(backoff * 2.0, 30.0)
