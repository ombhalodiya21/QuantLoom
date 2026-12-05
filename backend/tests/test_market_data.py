import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.market_data.alpaca import AlpacaProvider
from app.market_data.base import ProviderNotConfiguredError, ProviderRateLimitError
from app.market_data.binance import BinanceProvider, normalize_binance_symbol
from app.market_data.finnhub import FinnhubProvider, normalize_finnhub_symbol
from app.market_data.kotak_neo import KotakNeoDataProvider

client = TestClient(app)


def test_binance_provider_normalization_and_rest() -> None:
    assert normalize_binance_symbol("BTC-USD") == "BTCUSDT"
    assert normalize_binance_symbol("eth/usdt") == "ETHUSDT"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/klines"):
            return httpx.Response(
                200,
                json=[[1700000000000, "95000", "95500", "94800", "95400", "123.45"]],
            )
        if request.url.path.endswith("/ticker/24hr"):
            return httpx.Response(
                200,
                json={
                    "lastPrice": "95420.5",
                    "bidPrice": "95419.0",
                    "askPrice": "95421.0",
                    "priceChangePercent": "2.15",
                    "closeTime": 1700000050000,
                },
            )
        return httpx.Response(404)

    provider = BinanceProvider(transport=httpx.MockTransport(handler))
    bars = asyncio.run(provider.get_candles("BTCUSDT", timeframe="1h", limit=10))
    assert len(bars) == 1
    assert bars[0].timestamp == 1700000000
    assert bars[0].close == 95400.0

    tick = asyncio.run(provider.get_quote("BTCUSDT"))
    assert tick.symbol == "BTCUSDT"
    assert tick.price == 95420.5
    assert tick.source == "binance"


def test_alpaca_provider_unconfigured_and_mocked() -> None:
    empty = AlpacaProvider()
    assert empty.is_configured() is False
    assert empty.status_badge() == "Connect Alpaca"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/bars"):
            return httpx.Response(
                200,
                json={
                    "bars": [
                        {
                            "t": "2026-12-01T14:30:00Z",
                            "o": 140.0,
                            "h": 143.0,
                            "l": 139.5,
                            "c": 142.5,
                            "v": 5000,
                        }
                    ]
                },
            )
        return httpx.Response(404)

    provider = AlpacaProvider(
        api_key="test-key",
        api_secret="test-secret",
        transport=httpx.MockTransport(handler),
    )
    bars = asyncio.run(provider.get_candles("NVDA", timeframe="1h"))
    assert len(bars) == 1
    assert bars[0].close == 142.5


def test_finnhub_rate_limit_exponential_backoff() -> None:
    assert normalize_finnhub_symbol("EUR/USD") == "OANDA:EUR_USD"
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return httpx.Response(429, headers={"Retry-After": "0.01"})
        return httpx.Response(200, json={"c": 234.5, "dp": 1.25, "t": 1700000100})

    provider = FinnhubProvider(
        api_key="demo-finnhub",
        transport=httpx.MockTransport(handler),
        backoff_base=0.01,
    )
    tick = asyncio.run(provider.get_quote("AAPL"))
    assert attempts == 3
    assert tick.price == 234.5
    assert tick.source == "finnhub"

    def always_429(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429)

    exhausted = FinnhubProvider(
        api_key="demo-finnhub",
        transport=httpx.MockTransport(always_429),
        backoff_base=0.001,
    )
    try:
        asyncio.run(exhausted.get_quote("AAPL"))
        raise AssertionError("Expected ProviderRateLimitError")
    except ProviderRateLimitError:
        pass


def test_kotak_neo_gracefully_disabled_when_unconfigured() -> None:
    provider = KotakNeoDataProvider()
    assert provider.is_configured() is False
    assert provider.status_badge() == "Connect Kotak Neo"
    try:
        asyncio.run(provider.get_quote("RELIANCE.NS"))
        raise AssertionError("Expected ProviderNotConfiguredError")
    except ProviderNotConfiguredError as exc:
        assert "Connect Kotak Neo" in str(exc)


def test_markets_endpoints_and_ws_quotes() -> None:
    providers_res = client.get("/api/v1/markets/providers")
    assert providers_res.status_code == 200
    statuses = {item["provider"]: item for item in providers_res.json()}
    assert statuses["binance"]["configured"] is True
    assert statuses["kotak_neo"]["badge"] == "Connect Kotak Neo"

    candles_res = client.get(
        "/api/v1/markets/candles?symbol=RELIANCE.NS&timeframe=15m&provider=kotak_neo"
    )
    assert candles_res.status_code == 200
    payload = candles_res.json()
    assert payload["provider"] == "kotak_neo"
    assert payload["provider_status"]["badge"] == "Connect Kotak Neo"
    assert len(payload["bars"]) == 120

    with client.websocket_connect("/ws/quotes?symbols=NVDA,BTCUSDT") as ws:
        ws.send_text(json.dumps({"action": "subscribe", "symbols": ["ETHUSDT"]}))
        msg = ws.receive_json()
        assert {"symbol", "price", "bid", "ask", "change_pct", "timestamp", "source"}.issubset(
            msg.keys()
        )
