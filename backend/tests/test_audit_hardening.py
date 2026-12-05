from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app import main as main_mod
from app import security as sec_mod
from app.market_data.base import LiveTick, normalize_utc_timestamp
from app.market_data.hub import MarketDataRegistry
from app.paper import (
    AlpacaPaperBroker,
    BinanceTestnetBroker,
    PaperTradingEngine,
    create_paper_engine,
    create_paper_session_factory,
    init_paper_db,
)


def test_utc_timestamp_normalization_ist_est_crypto() -> None:
    # 09:15 IST (+05:30) == 03:45 UTC
    ist_epoch = normalize_utc_timestamp("2026-12-04 09:15:00", default_tz="Asia/Kolkata")
    assert datetime.fromtimestamp(ist_epoch, tz=UTC).hour == 3
    assert datetime.fromtimestamp(ist_epoch, tz=UTC).minute == 45

    # 09:30 EST (-05:00 in Dec) == 14:30 UTC
    est_epoch = normalize_utc_timestamp("2026-12-04 09:30:00", default_tz="America/New_York")
    assert datetime.fromtimestamp(est_epoch, tz=UTC).hour == 14
    assert datetime.fromtimestamp(est_epoch, tz=UTC).minute == 30

    # Millisecond integer epoch -> seconds UTC
    assert normalize_utc_timestamp(1_700_000_000_000, default_tz="UTC") == 1_700_000_000


def test_decimal_paper_ledger_zero_float_drift(tmp_path: Path) -> None:
    async def scenario() -> None:
        db_engine = create_paper_engine(
            f"sqlite+aiosqlite:///{(tmp_path / 'decimal_paper.db').as_posix()}"
        )
        await init_paper_db(db_engine)
        session_factory = create_paper_session_factory(db_engine)
        registry = MarketDataRegistry()
        engine = PaperTradingEngine(
            session_factory=session_factory,
            market_registry=registry,
            binance_testnet=BinanceTestnetBroker(),
            alpaca_paper=AlpacaPaperBroker(),
        )
        try:
            await engine.reset_portfolio(initial_cash=1000.0, currency="USD", slippage_bps=0.0)
            await registry._broadcast_tick(
                LiveTick(
                    symbol="SOLUSDT",
                    price=10.0,
                    bid=10.0,
                    ask=10.0,
                    change_pct=0.0,
                    timestamp=1_700_000_000,
                    source="test",
                )
            )
            # In binary float, 0.1 + 0.2 == 0.30000000000000004; Decimal must stay exact
            await engine.submit_order(symbol="SOLUSDT", side="BUY", order_type="MARKET", qty=0.1)
            await engine.submit_order(symbol="SOLUSDT", side="BUY", order_type="MARKET", qty=0.2)
            snap = await engine.get_snapshot()
            pos = snap["positions"][0]  # type: ignore[index]
            assert pos["qty"] == pytest.approx(0.3, abs=1e-9)
        finally:
            await db_engine.dispose()

    asyncio.run(scenario())


def test_api_token_auth_ws_origin_and_rate_limiting(monkeypatch: pytest.MonkeyPatch) -> None:
    sec_mod.broker_api_rate_limiter.reset()
    sec_mod.kill_switch_rate_limiter.reset()
    monkeypatch.setattr(sec_mod.settings, "quantloom_api_token", "unit-test-token")
    monkeypatch.setattr(sec_mod.broker_api_rate_limiter, "max_requests", 3)

    with TestClient(main_mod.app) as client:
        # 1. Disallowed WS Origin must be rejected cleanly
        with (
            pytest.raises(WebSocketDisconnect) as ws_exc,
            client.websocket_connect(
                "/ws/quotes?symbols=BTCUSDT",
                headers={"Origin": "https://untrusted.example.com"},
            ),
        ):
            pass
        assert ws_exc.value.code == 1008

        # 2. Protected broker endpoint rejects missing/wrong token (401)
        unauth = client.get("/api/v1/brokers/plugins")
        assert unauth.status_code == 401

        # 3. Valid token succeeds up to rate limit, then returns HTTP 429 with Retry-After
        headers = {"Authorization": "Bearer unit-test-token"}
        for _ in range(3):
            ok = client.get("/api/v1/brokers/plugins", headers=headers)
            assert ok.status_code == 200

        throttled = client.get("/api/v1/brokers/plugins", headers=headers)
        assert throttled.status_code == 429
        assert "Retry-After" in throttled.headers

    sec_mod.broker_api_rate_limiter.reset()
    sec_mod.kill_switch_rate_limiter.reset()
