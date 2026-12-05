from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app import main as main_mod
from app.market_data.base import LiveTick, OHLCVBar, ProviderStatus
from app.market_data.hub import MarketDataRegistry
from app.paper import (
    AlpacaPaperBroker,
    BinanceTestnetBroker,
    PaperBrokerError,
    PaperTradingEngine,
    create_paper_engine,
    create_paper_session_factory,
    init_paper_db,
)


async def _build_isolated_engine(tmp_path: Path) -> tuple[PaperTradingEngine, Any]:
    db_url = f"sqlite+aiosqlite:///{(tmp_path / 'paper_test.db').as_posix()}"
    db_engine = create_paper_engine(db_url)
    await init_paper_db(db_engine)
    session_factory = create_paper_session_factory(db_engine)
    registry = MarketDataRegistry()
    engine = PaperTradingEngine(
        session_factory=session_factory,
        market_registry=registry,
        binance_testnet=BinanceTestnetBroker(),
        alpaca_paper=AlpacaPaperBroker(),
    )
    return engine, db_engine


def test_local_paper_matching_limit_sl_and_bracket_oco(tmp_path: Path) -> None:
    async def scenario() -> None:
        engine, db_engine = await _build_isolated_engine(tmp_path)
        try:
            await engine.reset_portfolio(initial_cash=50_000.0, currency="USD", slippage_bps=10.0)
            await engine.market_registry._broadcast_tick(
                LiveTick(
                    symbol="AAPL",
                    price=100.0,
                    bid=99.9,
                    ask=100.1,
                    change_pct=0.0,
                    timestamp=1_700_000_000,
                    source="test",
                )
            )

            # 1. LIMIT BUY below market stays OPEN until tick crosses down
            limit_order = await engine.submit_order(
                symbol="AAPL",
                side="BUY",
                order_type="LIMIT",
                qty=10.0,
                limit_price=95.0,
            )
            assert limit_order["status"] == "OPEN"

            await engine.on_tick(
                LiveTick(
                    symbol="AAPL",
                    price=94.8,
                    bid=94.7,
                    ask=94.8,
                    change_pct=-5.2,
                    timestamp=1_700_000_005,
                    source="test",
                )
            )
            snap = await engine.get_snapshot()
            assert len(snap["open_orders"]) == 0  # type: ignore[arg-type]
            assert len(snap["positions"]) == 1  # type: ignore[arg-type]
            pos = snap["positions"][0]  # type: ignore[index]
            assert pos["qty"] == pytest.approx(10.0)
            assert pos["avg_entry_price"] == pytest.approx(94.8)

            # 2. STOP_LOSS SELL below market stays OPEN until tick falls to trigger
            sl_order = await engine.submit_order(
                symbol="AAPL",
                side="SELL",
                order_type="STOP_LOSS",
                qty=10.0,
                stop_price=90.0,
            )
            assert sl_order["status"] == "OPEN"

            await engine.on_tick(
                LiveTick(
                    symbol="AAPL",
                    price=89.5,
                    bid=89.4,
                    ask=89.6,
                    change_pct=-10.5,
                    timestamp=1_700_000_010,
                    source="test",
                )
            )
            snap_after_sl = await engine.get_snapshot()
            assert len(snap_after_sl["positions"]) == 0  # type: ignore[arg-type]
            assert snap_after_sl["realized_pnl"] < 0  # type: ignore[operator]
            # Slippage applied on stop-loss fill: bid 89.4 * (1 - 0.001) = 89.3106
            latest_fill = snap_after_sl["fills"][0]  # type: ignore[index]
            assert latest_fill["fill_price"] == pytest.approx(89.4 * 0.999, rel=1e-5)
            assert latest_fill["slippage_cost"] > 0

            # 3. BRACKET BUY spawns linked TP (LIMIT SELL) + SL (STOP_LOSS SELL) OCO legs
            await engine.market_registry._broadcast_tick(
                LiveTick(
                    symbol="AAPL",
                    price=100.0,
                    bid=99.9,
                    ask=100.1,
                    change_pct=0.0,
                    timestamp=1_700_000_020,
                    source="test",
                )
            )
            bracket_parent = await engine.submit_order(
                symbol="AAPL",
                side="BUY",
                order_type="BRACKET",
                qty=5.0,
                take_profit_price=110.0,
                stop_loss_price=95.0,
            )
            assert bracket_parent["status"] == "FILLED"
            snap_bracket = await engine.get_snapshot()
            open_legs = snap_bracket["open_orders"]  # type: ignore[assignment]
            assert len(open_legs) == 2
            types = {leg["order_type"] for leg in open_legs}
            assert types == {"LIMIT", "STOP_LOSS"}

            # Cross Take-Profit -> TP fills and sibling SL is cancelled (OCO)
            await engine.on_tick(
                LiveTick(
                    symbol="AAPL",
                    price=110.5,
                    bid=110.4,
                    ask=110.6,
                    change_pct=10.5,
                    timestamp=1_700_000_030,
                    source="test",
                )
            )
            snap_oco = await engine.get_snapshot()
            assert len(snap_oco["open_orders"]) == 0  # type: ignore[arg-type]
            assert len(snap_oco["positions"]) == 0  # type: ignore[arg-type]
        finally:
            await db_engine.dispose()

    asyncio.run(scenario())


def test_binance_testnet_and_alpaca_paper_adapters(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, Any]] = []

    class FakeAsyncClient:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

        async def __aenter__(self) -> FakeAsyncClient:
            return self

        async def __aexit__(self, *args: Any) -> None:
            return None

        async def post(
            self,
            url: str,
            *,
            headers: dict[str, str] | None = None,
            json: dict[str, Any] | None = None,
        ) -> httpx.Response:
            calls.append({"url": url, "headers": headers or {}, "json": json})
            if "testnet.binance.vision" in url:
                return httpx.Response(
                    200,
                    json={
                        "orderId": 99812,
                        "status": "FILLED",
                        "executedQty": "0.1",
                        "cummulativeQuoteQty": "9500.0",
                    },
                )
            return httpx.Response(
                200,
                json={
                    "id": "alpaca-ord-42",
                    "status": "accepted",
                    "filled_qty": "0",
                    "filled_avg_price": None,
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", FakeAsyncClient)

    async def scenario() -> None:
        unconfigured = BinanceTestnetBroker()
        with pytest.raises(PaperBrokerError):
            await unconfigured.place_order(
                symbol="BTCUSDT",
                side="BUY",
                order_type="MARKET",
                qty=0.1,
            )

        binance = BinanceTestnetBroker(api_key="test-key", api_secret="test-secret")
        b_receipt = await binance.place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            qty=0.1,
        )
        assert b_receipt.status == "FILLED"
        assert b_receipt.external_order_id == "99812"
        assert b_receipt.avg_fill_price == pytest.approx(95_000.0)
        assert "signature=" in calls[0]["url"]
        assert calls[0]["headers"]["X-MBX-APIKEY"] == "test-key"

        alpaca = AlpacaPaperBroker(api_key="alp-key", api_secret="alp-secret")
        a_receipt = await alpaca.place_order(
            symbol="NVDA",
            side="BUY",
            order_type="BRACKET",
            qty=5.0,
            take_profit_price=160.0,
            stop_loss_price=130.0,
        )
        assert a_receipt.status == "OPEN"
        assert a_receipt.external_order_id == "alpaca-ord-42"
        assert calls[1]["url"] == "https://paper-api.alpaca.markets/v2/orders"
        assert calls[1]["json"]["order_class"] == "bracket"

    asyncio.run(scenario())


def test_paper_endpoints_strategy_ws_logs_and_kill_switch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    isolated_db = create_paper_engine(
        f"sqlite+aiosqlite:///{(tmp_path / 'api_paper.db').as_posix()}"
    )
    isolated_factory = create_paper_session_factory(isolated_db)
    monkeypatch.setattr(main_mod, "paper_db_engine", isolated_db)
    monkeypatch.setattr(main_mod, "paper_session_factory", isolated_factory)
    monkeypatch.setattr(main_mod.paper_engine, "session_factory", isolated_factory)
    monkeypatch.setattr(main_mod.paper_strategy_manager, "session_factory", isolated_factory)
    monkeypatch.setattr(main_mod, "_paper_db_initialized", False)

    bars = [
        OHLCVBar(
            timestamp=1_700_000_000 + idx * 60,
            open=100.0 + idx,
            high=101.0 + idx,
            low=99.5 + idx,
            close=100.5 + idx,
            volume=500.0,
        )
        for idx in range(10)
    ]

    async def fake_get_candles(
        symbol: str,
        *,
        timeframe: str = "1h",
        provider_name: str = "auto",
        limit: int = 120,
    ) -> tuple[str, list[OHLCVBar], ProviderStatus, bool]:
        status = ProviderStatus(
            provider="binance",
            label="Binance Public",
            configured=True,
            badge="Mock",
        )
        return "binance", bars[:limit], status, False

    monkeypatch.setattr(main_mod.market_registry, "get_candles", fake_get_candles)

    with TestClient(main_mod.app) as client:
        # Reset Kill Switch first in case prior test toggled PAPER
        client.post("/api/v1/kill-switch/reset/paper")

        reset_res = client.post(
            "/api/v1/paper/reset",
            json={
                "initial_cash": 250000.0,
                "currency": "INR",
                "broker_mode": "quantloom_local",
                "slippage_bps": 5.0,
            },
        )
        assert reset_res.status_code == 200
        assert reset_res.json()["currency"] == "INR"
        assert reset_res.json()["cash_balance"] == pytest.approx(250000.0)

        # Open a Limit order and cancel it
        open_res = client.post(
            "/api/v1/paper/orders",
            json={
                "symbol": "BTCUSDT",
                "side": "BUY",
                "order_type": "LIMIT",
                "qty": 0.25,
                "limit_price": 1000.0,
            },
        )
        assert open_res.status_code == 200
        order_id = open_res.json()["id"]
        assert open_res.json()["status"] == "OPEN"

        cancel_res = client.delete(f"/api/v1/paper/orders/{order_id}")
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "CANCELLED"

        # Deploy Paper-Live strategy & stream logs over WS /ws/logs/{run_id}
        strat_code = """from app.backtest.strategy import Strategy

class LivePulseStrategy(Strategy):
    def initialize(self, context):
        self.count = 0
        context.log("LivePulse initialized")

    def on_bar(self, context, bar):
        self.count += 1
        if len(context.history) > 10:
            context.log(f"Tick bar #{self.count} @ {bar.close:.2f}")
            if self.count == 11 and context.positions.get(context.symbol, 0.0) == 0:
                self.buy(context.symbol, 0.01)
"""
        deploy_res = client.post(
            "/api/v1/paper/strategies",
            json={
                "symbol": "BTCUSDT",
                "timeframe": "1m",
                "broker_mode": "quantloom_local",
                "code": strat_code,
                "tick_interval_seconds": 0.25,
            },
        )
        assert deploy_res.status_code == 200
        run_id = deploy_res.json()["run_id"]
        assert deploy_res.json()["status"] == "RUNNING"

        with client.websocket_connect(f"/ws/logs/{run_id}") as ws:
            first_msg = ws.receive_json()
            assert first_msg["run_id"] == run_id
            assert "Deployed Paper-Live strategy" in first_msg["message"]

        pause_res = client.post(f"/api/v1/paper/strategies/{run_id}/pause")
        assert pause_res.status_code == 200
        assert pause_res.json()["status"] == "PAUSED"

        resume_res = client.post(f"/api/v1/paper/strategies/{run_id}/resume")
        assert resume_res.status_code == 200
        assert resume_res.json()["status"] == "RUNNING"

        stop_res = client.post(f"/api/v1/paper/strategies/{run_id}/stop")
        assert stop_res.status_code == 200
        assert stop_res.json()["status"] == "STOPPED"

        # Kill Switch halts Paper orders
        ks_res = client.post(
            "/api/v1/kill-switch",
            json={"environment": "paper", "reason": "Test halt"},
        )
        assert ks_res.status_code == 200
        blocked_res = client.post(
            "/api/v1/paper/orders",
            json={
                "symbol": "BTCUSDT",
                "side": "BUY",
                "order_type": "MARKET",
                "qty": 0.1,
            },
        )
        assert blocked_res.status_code == 400
        client.post("/api/v1/kill-switch/reset/paper")
