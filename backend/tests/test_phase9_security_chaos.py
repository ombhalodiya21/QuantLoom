"""Phase 9 Stage 1 Backend Security, Secret Redaction, Chaos & Decimal Precision Suite."""

from __future__ import annotations

import asyncio
import logging
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app import main as main_mod
from app.backtest.sandbox import (
    StrategyValidationError,
    run_sandboxed_backtest,
    validate_strategy_ast,
)
from app.brokers import (
    BinanceLiveBroker,
    BrokerOrderRequest,
    BrokerTimeoutError,
    KotakNeoBroker,
    StaticIpMismatchError,
)
from app.logging_security import JsonStructuredFormatter, SecretScrubberFilter, scrub_secrets
from app.market_data.base import LiveTick, OHLCVBar
from app.market_data.binance import BinanceProvider
from app.market_data.hub import MarketDataRegistry
from app.paper import (
    AlpacaPaperBroker,
    BinanceTestnetBroker,
    PaperTradingEngine,
    create_paper_engine,
    create_paper_session_factory,
    init_paper_db,
)
from app.paper.models import PaperFill
from app.risk import RiskManager, RiskViolationError


@pytest.mark.parametrize(
    "bad_code",
    [
        "import os\nclass S:\n def on_bar(self, c, b): pass\n",
        "import subprocess\nclass S:\n def on_bar(self, c, b): pass\n",
        "import socket\nclass S:\n def on_bar(self, c, b): pass\n",
        "from app.backtest.strategy import Strategy\n"
        "class S(Strategy):\n def on_bar(self, c, b): eval('1+1')\n",
        "from app.backtest.strategy import Strategy\n"
        "class S(Strategy):\n def on_bar(self, c, b): exec('x=1')\n",
        "from app.backtest.strategy import Strategy\n"
        "class S(Strategy):\n def on_bar(self, c, b): __import__('os')\n",
        "from app.backtest.strategy import Strategy\n"
        "class S(Strategy):\n def on_bar(self, c, b): open('x.txt','w')\n",
    ],
)
def test_ast_sandbox_rejects_forbidden_constructs_before_execution(bad_code: str) -> None:
    with pytest.raises(StrategyValidationError):
        validate_strategy_ast(bad_code)

    bars = [
        OHLCVBar(
            timestamp=1_700_000_000 + i * 3600, open=100, high=101, low=99, close=100, volume=10
        )
        for i in range(4)
    ]
    with pytest.raises(StrategyValidationError):
        run_sandboxed_backtest(bad_code, bars=bars, symbol="BTCUSDT")


def test_secret_scrubber_filter_and_http_500_redaction(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_fernet = Fernet.generate_key().decode()
    fake_bearer = "ql_live_secret_token_987654321"
    fake_api_secret = "super_secret_binance_key_xyz"
    fake_mpin = "482910"

    monkeypatch.setattr(main_mod.settings, "master_encryption_key", fake_fernet)
    monkeypatch.setattr(main_mod.settings, "binance_api_secret", fake_api_secret)

    # 1. Filter scrubs structured log messages & exceptions
    logger = logging.getLogger("quantloom.test.scrubber")
    logger.handlers.clear()
    logger.propagate = False
    records: list[str] = []

    class _ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(self.format(record))

    handler = _ListHandler()
    handler.setFormatter(JsonStructuredFormatter())
    handler.addFilter(SecretScrubberFilter())
    logger.addFilter(SecretScrubberFilter())
    logger.addHandler(handler)

    try:
        raise RuntimeError(
            f"Authorization: Bearer {fake_bearer} api_secret={fake_api_secret} "
            f"mpin={fake_mpin} master_encryption_key={fake_fernet}"
        )
    except RuntimeError:
        logger.exception("Broker connect crashed with totp=654321")

    assert len(records) == 1
    rendered = records[0]
    assert "[REDACTED]" in rendered
    for raw in (fake_fernet, fake_bearer, fake_api_secret, fake_mpin, "654321"):
        assert raw not in rendered

    # 2. Global HTTP 500 handler scrubs secrets from error output & response
    client = TestClient(main_mod.app, raise_server_exceptions=False)
    with patch.object(
        main_mod.credential_vault,
        "list_summaries",
        side_effect=RuntimeError(
            f"DB failure with Bearer {fake_bearer} and api_secret={fake_api_secret}"
        ),
    ):
        resp = client.get("/api/v1/brokers/credentials")
        assert resp.status_code == 500
        body_text = resp.text
        assert fake_bearer not in body_text
        assert fake_api_secret not in body_text

    # 3. Direct scrubber verifies TOTP / Fernet blobs
    synthetic_fernet_blob = "gAAAA" + "ABnTestFernetTokenBlobValue12345"
    synthetic_totp_secret = "JBSWY3DPEHPK" + "3PXP"
    scrubbed = scrub_secrets(f"token={synthetic_fernet_blob} totp_secret={synthetic_totp_secret}")
    assert synthetic_totp_secret not in scrubbed
    assert synthetic_fernet_blob not in scrubbed


def test_chaos_risk_25_orders_binance_timeout_kotak_ip_and_ws_reconnect(tmp_path: Path) -> None:
    async def scenario() -> None:
        db_engine = create_paper_engine(
            f"sqlite+aiosqlite:///{(tmp_path / 'chaos_phase9.db').as_posix()}"
        )
        await init_paper_db(db_engine)
        session_factory = create_paper_session_factory(db_engine)
        risk = RiskManager(session_factory=session_factory)
        await risk.update_limits(
            max_order_qty=100.0,
            max_order_notional=500000.0,
            max_orders_per_sec=10,
            max_orders_per_day=500,
            duplicate_debounce_seconds=0.0,
        )
        try:
            # 1. Runaway strategy: 25 orders in 1 second -> 11+ blocked
            accepted = 0
            blocked = 0
            for idx in range(25):
                order = BrokerOrderRequest(
                    symbol=f"SYM{idx}",
                    side="BUY",
                    order_type="MARKET",
                    qty=1.0,
                )
                try:
                    await risk.validate_live_order(
                        broker_id="binance",
                        order=order,
                        reference_price=100.0,
                    )
                    accepted += 1
                except RiskViolationError:
                    blocked += 1
            assert accepted <= 10
            assert blocked >= 15

            # 2. Binance -1007 TIMEOUT reconciliation probe
            binance = BinanceLiveBroker(api_key="test_k", api_secret="test_s", testnet=True)
            binance.time_offset_ms = 0
            binance._symbol_filters["BTCUSDT"] = {
                "stepSize": "0.0001",
                "minQty": "0.0",
                "tickSize": "0.01",
            }
            timeout_resp = httpx.Response(504, json={"code": -1007, "msg": "Timeout waiting"})
            order_req = BrokerOrderRequest(
                symbol="BTCUSDT", side="BUY", order_type="LIMIT", qty=0.01, price=50000.0
            )
            with (
                patch.object(binance, "_signed_request", new=AsyncMock(return_value=timeout_resp)),
                patch.object(
                    binance,
                    "_reconcile_timeout_order",
                    new=AsyncMock(side_effect=BrokerTimeoutError("Reconciliation timeout -1007")),
                ),
                pytest.raises(BrokerTimeoutError),
            ):
                await binance.place_order(order_req)
            await binance.disconnect()

            # 3. Kotak Neo SEBI static-IP mismatch
            kotak = KotakNeoBroker(
                consumer_key="ck",
                access_token="at",
                whitelisted_static_ip="1.2.3.4",
            )
            with (
                patch.object(
                    kotak, "fetch_outbound_public_ip", new=AsyncMock(return_value="9.9.9.9")
                ),
                pytest.raises(StaticIpMismatchError),
            ):
                await kotak.verify_static_ip()

            # 4. Sudden WebSocket drop -> exponential backoff reconnect (1s -> 2s -> 4s)
            provider = BinanceProvider()
            stop_evt = asyncio.Event()
            sleep_delays: list[float] = []

            async def fake_sleep(delay: float) -> None:
                sleep_delays.append(delay)
                if len(sleep_delays) >= 3:
                    stop_evt.set()

            async def noop_tick(_tick: LiveTick) -> None:
                return None

            with (
                patch(
                    "app.market_data.binance.websockets.connect",
                    side_effect=ConnectionResetError("Sudden socket EOF"),
                ),
                patch("app.market_data.binance.asyncio.sleep", side_effect=fake_sleep),
            ):
                await provider.stream_quotes(["BTCUSDT"], noop_tick, stop_evt)

            assert sleep_delays == [1.0, 2.0, 4.0]
        finally:
            await db_engine.dispose()

    asyncio.run(scenario())


def test_decimal_accounting_precision_across_1000_fills(tmp_path: Path) -> None:
    async def scenario() -> None:
        db_engine = create_paper_engine(
            f"sqlite+aiosqlite:///{(tmp_path / 'decimal_1000.db').as_posix()}"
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
            await engine.reset_portfolio(initial_cash=100000.0, currency="USD", slippage_bps=0.0)
            await registry._broadcast_tick(
                LiveTick(
                    symbol="ETHUSDT",
                    price=100.0,
                    bid=100.0,
                    ask=100.0,
                    change_pct=0.0,
                    timestamp=1_700_000_000,
                    source="test",
                )
            )

            # Execute 500 buys + 500 sells (1,000 fills total) with tricky decimal qty 0.03
            qty_step = Decimal("0.03")
            price_dec = Decimal("100")
            fee_rate = Decimal("0.0005")  # quantloom_local 5 bps fee quantized to _Q6
            expected_cash = Decimal("100000")

            for i in range(1000):
                side = "BUY" if i % 2 == 0 else "SELL"
                await engine.submit_order(
                    symbol="ETHUSDT",
                    side=side,
                    order_type="MARKET",
                    qty=float(qty_step),
                )
                notional = qty_step * price_dec
                fee = (notional * fee_rate).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
                if side == "BUY":
                    expected_cash -= notional + fee
                else:
                    expected_cash += notional - fee

            snap = await engine.get_snapshot()
            async with session_factory() as session:
                total_fills = (
                    await session.execute(select(func.count()).select_from(PaperFill))
                ).scalar_one()
            assert total_fills == 1000
            assert len(snap["positions"]) == 0  # type: ignore[arg-type]
            observed_cash = Decimal(str(snap["cash_balance"]))
            assert observed_cash == expected_cash.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        finally:
            await db_engine.dispose()

    asyncio.run(scenario())
