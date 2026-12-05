from __future__ import annotations

import asyncio
import contextlib
import time
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any, Literal

import httpx
import pyotp

from ..schemas import OrderBookLevel, OrderBookSnapshot
from .base import (
    BaseBroker,
    BrokerAuthError,
    BrokerBalance,
    BrokerError,
    BrokerHealth,
    BrokerOrderModifyRequest,
    BrokerOrderRequest,
    BrokerOrderResult,
    BrokerPosition,
    RateLimitExceededError,
    StaticIpMismatchError,
)

SUPPORTED_KOTAK_PRODUCTS = {"CNC", "MIS", "NRML"}
SUPPORTED_KOTAK_ORDER_TYPES = {"L", "MKT", "SL", "SL-M"}

_ORDER_TYPE_ALIAS = {
    "LIMIT": "L",
    "L": "L",
    "MARKET": "MKT",
    "MKT": "MKT",
    "STOP_LOSS": "SL",
    "SL": "SL",
    "SL-M": "SL-M",
    "STOP_LOSS_MARKET": "SL-M",
}


class TokenBucketRateLimiter:
    """Async token-bucket rate limiter keeping order traffic strictly below 10 orders/sec."""

    def __init__(self, rate_per_sec: float = 9.0, capacity: int = 9) -> None:
        if rate_per_sec >= 10.0:
            raise ValueError("SEBI/Kotak rate limiter must remain strictly below 10 orders/second.")
        self.rate_per_sec = float(rate_per_sec)
        self.capacity = float(capacity)
        self._tokens = float(capacity)
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self, *, fail_fast: bool = False) -> None:
        while True:
            async with self._lock:
                now = time.monotonic()
                elapsed = max(0.0, now - self._last_refill)
                self._tokens = min(self.capacity, self._tokens + elapsed * self.rate_per_sec)
                self._last_refill = now
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return
                wait_seconds = (1.0 - self._tokens) / self.rate_per_sec

            if fail_fast:
                raise RateLimitExceededError(
                    "Kotak Neo order rate limit exceeded (>= 9 orders/second cap)."
                )
            await asyncio.sleep(wait_seconds)


class KotakNeoBroker(BaseBroker):
    """Kotak Neo Trade API v3+ adapter (kotakneoapi / neo_api_client)."""

    broker_id = "kotak_neo"
    display_name = "Kotak Neo (India NSE / BSE / NFO)"
    supported_asset_classes = ("IN_EQUITY", "IN_FNO")

    def __init__(
        self,
        *,
        consumer_key: str = "",
        access_token: str = "",
        mobile_number: str = "",
        ucc: str = "",
        totp_secret: str = "",
        totp_code: str = "",
        mpin: str = "",
        whitelisted_static_ip: str = "",
        public_ip_lookup_url: str = "https://api.ipify.org?format=json",
        environment: str = "prod",
        rate_limit_per_sec: float = 9.0,
        fail_fast_rate_limit: bool = False,
        sdk_client: Any | None = None,
    ) -> None:
        self.consumer_key = consumer_key.strip()
        self.access_token = access_token.strip()
        self.mobile_number = mobile_number.strip()
        self.ucc = ucc.strip()
        self.totp_secret = totp_secret.strip()
        self.totp_code = totp_code.strip()
        self.mpin = mpin.strip()
        self.whitelisted_static_ip = whitelisted_static_ip.strip()
        self.public_ip_lookup_url = public_ip_lookup_url
        self.environment = environment
        self.fail_fast_rate_limit = fail_fast_rate_limit
        self._rate_limiter = TokenBucketRateLimiter(
            rate_per_sec=rate_limit_per_sec,
            capacity=max(1, int(rate_limit_per_sec)),
        )
        self._client = sdk_client
        self._connected = False
        self._verified_public_ip: str | None = None
        self._sfeed_stop: asyncio.Event | None = None
        self._sfeed_task: asyncio.Task[None] | None = None

    def _build_sdk_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            from neo_api_client import NeoAPI
        except ImportError as exc:
            raise BrokerError(
                "kotakneoapi (neo_api_client) is not installed in this environment."
            ) from exc

        if not self.consumer_key:
            raise BrokerAuthError("Kotak Neo consumer_key is required.")
        self._client = NeoAPI(
            consumer_key=self.consumer_key,
            environment=self.environment,
            access_token=self.access_token or None,
        )
        return self._client

    async def fetch_outbound_public_ip(self) -> str:
        """Detect the server's outbound public IPv4 address for SEBI static IP compliance."""
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(self.public_ip_lookup_url)
        if resp.status_code >= 400:
            raise BrokerError(
                f"Unable to verify outbound static IP ({resp.status_code}): {resp.text}"
            )
        ip_addr = str(resp.json().get("ip", "")).strip()
        if not ip_addr:
            raise BrokerError("Public IP lookup returned an empty IPv4 address.")
        return ip_addr

    async def verify_static_ip(self) -> str:
        """Enforce SEBI 2026 retail algo static IP whitelisting before live execution."""
        if not self.whitelisted_static_ip:
            raise StaticIpMismatchError(
                "SEBI 2026 static IP pre-flight check failed: whitelisted_static_ip is not set."
            )
        outbound_ip = await self.fetch_outbound_public_ip()
        if outbound_ip != self.whitelisted_static_ip:
            raise StaticIpMismatchError(
                f"Static IP mismatch: server outbound IP {outbound_ip} "
                f"does not match whitelisted IP {self.whitelisted_static_ip}."
            )
        self._verified_public_ip = outbound_ip
        return outbound_ip

    def resolve_totp_code(self, override_totp: str = "") -> str:
        code = (override_totp or self.totp_code).strip()
        if code:
            return code
        if self.totp_secret:
            return pyotp.TOTP(self.totp_secret).now()
        raise BrokerAuthError("Provide either totp_secret or a 6-digit totp_code.")

    async def connect(self, *, totp_code: str = "") -> BrokerHealth:
        start = time.perf_counter()
        outbound_ip = await self.verify_static_ip()
        client = self._build_sdk_client()

        if not self.mpin:
            raise BrokerAuthError("Kotak Neo MPIN is required for daily session activation.")
        if not self.mobile_number and not self.ucc:
            raise BrokerAuthError("Kotak Neo mobile_number or ucc is required for TOTP login.")

        resolved_totp = self.resolve_totp_code(totp_code)

        login_resp = await asyncio.to_thread(
            client.totp_login,
            mobile_number=self.mobile_number or None,
            ucc=self.ucc or None,
            totp=resolved_totp,
        )
        if isinstance(login_resp, dict) and login_resp.get("error"):
            raise BrokerAuthError(f"Kotak Neo TOTP login failed: {login_resp['error']}")

        validate_resp = await asyncio.to_thread(client.totp_validate, mpin=self.mpin)
        if isinstance(validate_resp, dict) and validate_resp.get("error"):
            raise BrokerAuthError(f"Kotak Neo MPIN validation failed: {validate_resp['error']}")

        self._connected = True
        latency = round((time.perf_counter() - start) * 1000.0, 2)
        return BrokerHealth(
            broker=self.broker_id,
            connected=True,
            environment=self.environment,
            latency_ms=latency,
            static_ip_verified=True,
            public_ip=outbound_ip,
            message=f"Kotak Neo authenticated (Static IP {outbound_ip} verified).",
            checked_at=datetime.now(UTC),
        )

    async def disconnect(self) -> None:
        if self._sfeed_stop is not None:
            self._sfeed_stop.set()
        if self._sfeed_task is not None and not self._sfeed_task.done():
            self._sfeed_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._sfeed_task
        self._sfeed_task = None
        if self._client is not None:
            logout_fn = getattr(self._client, "logout", None)
            if callable(logout_fn):
                await asyncio.to_thread(logout_fn)
        self._connected = False

    async def get_balances(self) -> list[BrokerBalance]:
        client = self._build_sdk_client()
        raw = await asyncio.to_thread(client.limits)
        data = raw.get("data", raw) if isinstance(raw, dict) else {}
        net_cash = float(
            data.get("Net", data.get("cash", data.get("AvailableMargin", 0.0))) or 0.0
        )
        utilized = float(data.get("MarginUsed", data.get("collateral", 0.0)) or 0.0)
        return [
            BrokerBalance(
                asset="INR",
                free=net_cash,
                locked=utilized,
                total=net_cash + utilized,
            )
        ]

    async def get_positions(self) -> list[BrokerPosition]:
        client = self._build_sdk_client()
        raw = await asyncio.to_thread(client.positions)
        rows = raw.get("data", []) if isinstance(raw, dict) else []
        positions: list[BrokerPosition] = []
        for row in rows:
            buy_qty = float(row.get("flBuyQty", row.get("buyQty", 0.0)) or 0.0)
            sell_qty = float(row.get("flSellQty", row.get("sellQty", 0.0)) or 0.0)
            net_qty = buy_qty - sell_qty
            if abs(net_qty) <= 1e-8:
                continue
            side: Literal["LONG", "SHORT"] = "LONG" if net_qty > 0 else "SHORT"
            if net_qty > 0 and buy_qty > 0:
                avg_px = float(row.get("buyAmt", 0.0) or 0.0) / buy_qty
            elif sell_qty > 0:
                avg_px = float(row.get("sellAmt", 0.0) or 0.0) / sell_qty
            else:
                avg_px = 0.0
            positions.append(
                BrokerPosition(
                    symbol=str(row.get("trdSym", row.get("sym", ""))),
                    side=side,
                    qty=abs(net_qty),
                    avg_entry_price=round(avg_px, 4),
                    unrealized_pnl=float(row.get("urPnl", 0.0) or 0.0),
                    product=str(row.get("prod", "MIS")),
                    exchange_segment=str(row.get("exSeg", "nse_cm")),
                )
            )
        return positions

    def _normalize_order_type(self, order_type: str) -> str:
        mapped = _ORDER_TYPE_ALIAS.get(order_type.strip().upper())
        if mapped is None or mapped not in SUPPORTED_KOTAK_ORDER_TYPES:
            raise BrokerError(
                f"Unsupported Kotak Neo order_type '{order_type}'. "
                f"Allowed: {sorted(SUPPORTED_KOTAK_ORDER_TYPES)}"
            )
        return mapped

    def _normalize_product(self, product: str) -> str:
        clean = product.strip().upper()
        if clean not in SUPPORTED_KOTAK_PRODUCTS:
            raise BrokerError(
                f"Unsupported Kotak Neo product '{product}'. "
                f"Allowed: {sorted(SUPPORTED_KOTAK_PRODUCTS)}"
            )
        return clean

    async def place_order(self, order: BrokerOrderRequest) -> BrokerOrderResult:
        await self.verify_static_ip()
        await self._rate_limiter.acquire(fail_fast=self.fail_fast_rate_limit)
        client = self._build_sdk_client()

        kotak_type = self._normalize_order_type(order.order_type)
        kotak_product = self._normalize_product(order.product)
        tx_type = "B" if order.side == "BUY" else "S"

        if kotak_type in {"L", "SL"} and order.price is None:
            raise BrokerError(f"Kotak Neo '{kotak_type}' order requires price.")
        if kotak_type in {"SL", "SL-M"} and order.trigger_price is None:
            raise BrokerError(f"Kotak Neo '{kotak_type}' order requires trigger_price.")

        price_str = "0" if kotak_type in {"MKT", "SL-M"} else str(order.price or 0)
        trigger_str = str(order.trigger_price or 0)

        resp = await asyncio.to_thread(
            client.place_order,
            exchange_segment=order.exchange_segment,
            product=kotak_product,
            price=price_str,
            order_type=kotak_type,
            quantity=str(int(order.qty) if order.qty.is_integer() else order.qty),
            validity=order.validity,
            trading_symbol=order.symbol.strip().upper(),
            transaction_type=tx_type,
            amo=order.amo,
            disclosed_quantity=str(int(order.disclosed_qty)),
            trigger_price=trigger_str,
            tag=order.client_order_id,
        )

        if isinstance(resp, dict) and str(resp.get("stat", "")).lower() == "not_ok":
            raise BrokerError(f"Kotak Neo order rejected: {resp.get('errMsg', resp)}")

        order_id = str(resp.get("nOrdNo", resp.get("orderId", "")))
        return BrokerOrderResult(
            broker=self.broker_id,
            order_id=order_id,
            client_order_id=order.client_order_id,
            symbol=order.symbol.strip().upper(),
            side=order.side,
            order_type=kotak_type,
            status="OPEN",
            qty=order.qty,
            message="Kotak Neo order accepted.",
            raw=resp if isinstance(resp, dict) else {"raw": resp},
        )

    async def modify_order(
        self,
        order_id: str,
        changes: BrokerOrderModifyRequest,
    ) -> BrokerOrderResult:
        await self._rate_limiter.acquire(fail_fast=self.fail_fast_rate_limit)
        client = self._build_sdk_client()
        kotak_type = self._normalize_order_type(changes.order_type or "L")
        qty_str = str(int(changes.qty or 1))
        price_str = str(changes.price or 0)
        trigger_str = str(changes.trigger_price or 0)

        resp = await asyncio.to_thread(
            client.modify_order,
            order_id=order_id,
            price=price_str,
            order_type=kotak_type,
            quantity=qty_str,
            validity=changes.validity,
            trigger_price=trigger_str,
        )
        return BrokerOrderResult(
            broker=self.broker_id,
            order_id=str(resp.get("nOrdNo", order_id)) if isinstance(resp, dict) else order_id,
            symbol=(changes.symbol or "").upper(),
            side="BUY",
            order_type=kotak_type,
            status="OPEN",
            qty=float(changes.qty or 0.0),
            message="Kotak Neo order modified.",
            raw=resp if isinstance(resp, dict) else {},
        )

    async def cancel_order(
        self,
        order_id: str,
        symbol: str | None = None,
    ) -> BrokerOrderResult:
        await self._rate_limiter.acquire(fail_fast=self.fail_fast_rate_limit)
        client = self._build_sdk_client()
        resp = await asyncio.to_thread(client.cancel_order, order_id=order_id)
        return BrokerOrderResult(
            broker=self.broker_id,
            order_id=order_id,
            symbol=(symbol or "").upper(),
            side="SELL",
            order_type="MKT",
            status="CANCELLED",
            qty=0.0,
            message="Kotak Neo order cancelled.",
            raw=resp if isinstance(resp, dict) else {},
        )

    async def get_order_book(self, symbol: str, depth: int = 10) -> OrderBookSnapshot:
        client = self._build_sdk_client()
        raw = await asyncio.to_thread(
            client.quotes,
            instrument_tokens=[{"instrument_token": symbol, "exchange_segment": "nse_cm"}],
            quote_type="depth",
        )
        data = raw[0] if isinstance(raw, list) and raw else (raw if isinstance(raw, dict) else {})
        depth_block = data.get("depth", {})
        bids: list[OrderBookLevel] = []
        asks: list[OrderBookLevel] = []
        bid_cum = 0.0
        ask_cum = 0.0

        for item in depth_block.get("buy", [])[:depth]:
            px = float(item.get("price", 0.0) or 0.0)
            sz = float(item.get("quantity", 0.0) or 0.0)
            bid_cum += sz
            bids.append(OrderBookLevel(price=px, size=sz, total=bid_cum))
        for item in depth_block.get("sell", [])[:depth]:
            px = float(item.get("price", 0.0) or 0.0)
            sz = float(item.get("quantity", 0.0) or 0.0)
            ask_cum += sz
            asks.append(OrderBookLevel(price=px, size=sz, total=ask_cum))

        spread = round(asks[0].price - bids[0].price, 4) if bids and asks else 0.0
        return OrderBookSnapshot(symbol=symbol.upper(), spread=spread, bids=bids, asks=asks)

    async def start_sfeed_stream(
        self,
        *,
        instrument_tokens: list[dict[str, str]],
        on_message: Callable[[dict[str, Any]], Awaitable[None]],
        include_order_feed: bool = True,
        stop_event: asyncio.Event | None = None,
        heartbeat_timeout: float = 30.0,
    ) -> asyncio.Task[None]:
        """Bridge Kotak Neo SFeed/OrderFeed callbacks with backoff reconnect and clean teardown."""
        client = self._build_sdk_client()
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=500)
        stop_signal = stop_event or asyncio.Event()
        self._sfeed_stop = stop_signal

        def _sync_on_message(msg: Any) -> None:
            payload = msg if isinstance(msg, dict) else {"data": msg}

            def _enqueue() -> None:
                if queue.full():
                    with contextlib.suppress(asyncio.QueueEmpty):
                        queue.get_nowait()
                with contextlib.suppress(asyncio.QueueFull):
                    queue.put_nowait(payload)

            if not loop.is_closed():
                loop.call_soon_threadsafe(_enqueue)

        async def _subscribe_all() -> None:
            client.on_message = _sync_on_message
            await asyncio.to_thread(client.subscribe, instrument_tokens=instrument_tokens)
            if include_order_feed:
                await asyncio.to_thread(client.subscribe_to_orderfeed)

        async def _pump() -> None:
            backoff = 1.0
            await _subscribe_all()
            while not stop_signal.is_set():
                try:
                    item = await asyncio.wait_for(queue.get(), timeout=heartbeat_timeout)
                    backoff = 1.0
                    await on_message(item)
                except TimeoutError:
                    # Stale heartbeat -> trigger clean re-subscription with exponential backoff
                    if stop_signal.is_set():
                        break
                    await _subscribe_all()
                    await asyncio.sleep(backoff)
                    backoff = min(backoff * 2.0, 30.0)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    if stop_signal.is_set():
                        break
                    await asyncio.sleep(backoff)
                    backoff = min(backoff * 2.0, 30.0)
                    await _subscribe_all()

        self._sfeed_task = asyncio.create_task(_pump())
        return self._sfeed_task

    async def health_check(self) -> BrokerHealth:
        start = time.perf_counter()
        try:
            ip = await self.verify_static_ip()
            latency = round((time.perf_counter() - start) * 1000.0, 2)
            return BrokerHealth(
                broker=self.broker_id,
                connected=self._connected,
                environment=self.environment,
                latency_ms=latency,
                static_ip_verified=True,
                public_ip=ip,
                message=f"Static IP {ip} matches SEBI whitelist.",
                checked_at=datetime.now(UTC),
            )
        except Exception as exc:
            return BrokerHealth(
                broker=self.broker_id,
                connected=False,
                environment=self.environment,
                static_ip_verified=False,
                message=str(exc),
                checked_at=datetime.now(UTC),
            )
