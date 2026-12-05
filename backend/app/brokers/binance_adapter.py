from __future__ import annotations

import asyncio
import hashlib
import hmac
import time
import uuid
from datetime import UTC, datetime
from decimal import ROUND_DOWN, Decimal
from typing import Any
from urllib.parse import urlencode

import httpx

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
    BrokerTimeoutError,
)


def round_to_step(value: float, step_size: str | float) -> float:
    """Round value down strictly to the exchange stepSize / tickSize using Decimal."""
    step_dec = Decimal(str(step_size))
    val_dec = Decimal(str(value))
    if step_dec <= 0:
        return float(val_dec)
    quantized = (val_dec / step_dec).to_integral_value(rounding=ROUND_DOWN) * step_dec
    return float(quantized.normalize())


def format_decimal_str(value: float) -> str:
    txt = f"{Decimal(str(value)):.10f}".rstrip("0").rstrip(".")
    return txt or "0"


class BinanceLiveBroker(BaseBroker):
    """Binance Spot Live & Testnet adapter with time-sync, lot rounding, and -1007 recovery."""

    broker_id = "binance"
    display_name = "Binance Spot Live / Testnet"
    supported_asset_classes = ("CRYPTO",)

    LIVE_BASE_URL = "https://api.binance.com"
    TESTNET_BASE_URL = "https://testnet.binance.vision"

    def __init__(
        self,
        *,
        api_key: str = "",
        api_secret: str = "",
        testnet: bool = True,
        recv_window: int = 5000,
    ) -> None:
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.testnet = testnet
        self.recv_window = recv_window
        self.base_url = self.TESTNET_BASE_URL if testnet else self.LIVE_BASE_URL
        self.time_offset_ms = 0
        self._connected = False
        self._symbol_filters: dict[str, dict[str, str]] = {}

    def _require_credentials(self) -> None:
        if not self.api_key or not self.api_secret:
            raise BrokerAuthError(
                "Binance API key and secret are required for authenticated calls."
            )

    def sign_sorted_params(self, params: dict[str, Any]) -> str:
        """Sort query parameters alphabetically and sign using HMAC-SHA256."""
        items = sorted((str(k), str(v)) for k, v in params.items() if v is not None)
        query = urlencode(items)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"{query}&signature={signature}"

    def _signed_timestamp(self) -> int:
        return int(time.time() * 1000) + self.time_offset_ms

    async def sync_time(self) -> int:
        """Measure and store Binance server clock offset in milliseconds."""
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(f"{self.base_url}/api/v3/time")
        if resp.status_code >= 400:
            raise BrokerError(f"Binance time sync failed ({resp.status_code}): {resp.text}")
        server_time = int(resp.json()["serverTime"])
        local_time = int(time.time() * 1000)
        self.time_offset_ms = server_time - local_time
        return self.time_offset_ms

    async def get_symbol_filters(self, symbol: str) -> dict[str, str]:
        clean = symbol.strip().upper().replace("/", "").replace("-", "")
        if clean in self._symbol_filters:
            return self._symbol_filters[clean]

        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                f"{self.base_url}/api/v3/exchangeInfo",
                params={"symbol": clean},
            )
        if resp.status_code >= 400:
            raise BrokerError(f"Binance exchangeInfo failed ({resp.status_code}): {resp.text}")

        data = resp.json()
        symbols = data.get("symbols", [])
        if not symbols:
            raise BrokerError(f"Symbol '{clean}' not found in Binance exchangeInfo.")

        filters: dict[str, str] = {"stepSize": "0.000001", "minQty": "0.0", "tickSize": "0.01"}
        for flt in symbols[0].get("filters", []):
            ftype = flt.get("filterType")
            if ftype == "LOT_SIZE":
                filters["stepSize"] = str(flt.get("stepSize", "0.000001"))
                filters["minQty"] = str(flt.get("minQty", "0.0"))
                filters["maxQty"] = str(flt.get("maxQty", "0.0"))
            elif ftype == "PRICE_FILTER":
                filters["tickSize"] = str(flt.get("tickSize", "0.01"))

        self._symbol_filters[clean] = filters
        return filters

    async def connect(self) -> BrokerHealth:
        self._require_credentials()
        start = time.perf_counter()
        await self.sync_time()
        await self.get_balances()
        self._connected = True
        latency = round((time.perf_counter() - start) * 1000.0, 2)
        return BrokerHealth(
            broker=self.broker_id,
            connected=True,
            environment="testnet" if self.testnet else "live",
            latency_ms=latency,
            message=f"Connected cleanly (clock drift {self.time_offset_ms:+d} ms).",
            checked_at=datetime.now(UTC),
        )

    async def disconnect(self) -> None:
        self._connected = False

    async def _signed_request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:
        self._require_credentials()
        payload: dict[str, Any] = dict(params or {})
        payload["recvWindow"] = self.recv_window
        payload["timestamp"] = self._signed_timestamp()
        signed_qs = self.sign_sorted_params(payload)
        headers = {"X-MBX-APIKEY": self.api_key}
        url = f"{self.base_url}{path}?{signed_qs}"
        async with httpx.AsyncClient(timeout=10.0) as client:
            return await client.request(method.upper(), url, headers=headers)

    async def get_balances(self) -> list[BrokerBalance]:
        resp = await self._signed_request("GET", "/api/v3/account")
        if resp.status_code >= 400:
            raise BrokerError(f"Binance account error ({resp.status_code}): {resp.text}")
        balances: list[BrokerBalance] = []
        for item in resp.json().get("balances", []):
            free = float(item.get("free", 0.0) or 0.0)
            locked = float(item.get("locked", 0.0) or 0.0)
            total = free + locked
            if total > 0:
                balances.append(
                    BrokerBalance(
                        asset=str(item["asset"]),
                        free=free,
                        locked=locked,
                        total=total,
                    )
                )
        return balances

    async def get_positions(self) -> list[BrokerPosition]:
        balances = await self.get_balances()
        positions: list[BrokerPosition] = []
        for bal in balances:
            if bal.asset in {"USDT", "USDC", "BUSD", "FDUSD"}:
                continue
            positions.append(
                BrokerPosition(
                    symbol=f"{bal.asset}USDT",
                    side="LONG",
                    qty=bal.total,
                    avg_entry_price=0.0,
                    product="SPOT",
                    exchange_segment="CRYPTO",
                )
            )
        return positions

    async def _reconcile_timeout_order(
        self,
        *,
        symbol: str,
        client_order_id: str,
        requested_qty: float,
        side: str,
        order_type: str,
    ) -> BrokerOrderResult:
        """Query order state after a -1007 TIMEOUT to prevent duplicate submission."""
        for attempt in range(3):
            resp = await self._signed_request(
                "GET",
                "/api/v3/order",
                {"symbol": symbol, "origClientOrderId": client_order_id},
            )
            if resp.status_code == 200:
                return self._parse_order_response(resp.json(), fallback_qty=requested_qty)
            if attempt < 2:
                await asyncio.sleep(0.35 * (attempt + 1))

        raise BrokerTimeoutError(
            f"Binance -1007 TIMEOUT on {side} {order_type} {symbol} "
            f"(clientOrderId={client_order_id}) and order could not be reconciled."
        )

    def _parse_order_response(
        self, data: dict[str, Any], *, fallback_qty: float = 0.0
    ) -> BrokerOrderResult:
        raw_status = str(data.get("status", "NEW")).upper()
        status_map = {
            "NEW": "OPEN",
            "PARTIALLY_FILLED": "PARTIALLY_FILLED",
            "FILLED": "FILLED",
            "CANCELED": "CANCELLED",
            "CANCELLED": "CANCELLED",
            "REJECTED": "REJECTED",
            "EXPIRED": "CANCELLED",
        }
        executed_qty = float(data.get("executedQty", 0.0) or 0.0)
        cum_quote = float(data.get("cummulativeQuoteQty", 0.0) or 0.0)
        avg_px = (cum_quote / executed_qty) if executed_qty > 0 and cum_quote > 0 else None
        if avg_px is None and data.get("price") and float(data["price"]) > 0:
            avg_px = float(data["price"])

        return BrokerOrderResult(
            broker=self.broker_id,
            order_id=str(data.get("orderId", "")),
            client_order_id=data.get("clientOrderId"),
            symbol=str(data.get("symbol", "")),
            side=str(data.get("side", "BUY")).upper(),  # type: ignore[arg-type]
            order_type=str(data.get("type", "MARKET")).upper(),
            status=status_map.get(raw_status, raw_status),
            qty=float(data.get("origQty", fallback_qty) or fallback_qty),
            filled_qty=executed_qty,
            avg_fill_price=avg_px,
            message=f"Binance status={raw_status}",
            raw=data,
        )

    async def place_order(self, order: BrokerOrderRequest) -> BrokerOrderResult:
        clean_symbol = order.symbol.strip().upper().replace("/", "").replace("-", "")
        filters = await self.get_symbol_filters(clean_symbol)
        rounded_qty = round_to_step(order.qty, filters["stepSize"])
        min_qty = float(filters.get("minQty", "0.0") or 0.0)
        if rounded_qty <= 0 or rounded_qty < min_qty:
            raise BrokerError(
                f"Rounded quantity {rounded_qty} for {clean_symbol} is below minQty {min_qty}."
            )

        client_order_id = order.client_order_id or f"ql-{uuid.uuid4().hex[:20]}"
        params: dict[str, Any] = {
            "symbol": clean_symbol,
            "side": order.side.upper(),
            "quantity": format_decimal_str(rounded_qty),
            "newClientOrderId": client_order_id,
        }

        norm_type = order.order_type.upper()
        if norm_type in {"L", "LIMIT"}:
            if order.price is None:
                raise BrokerError("LIMIT order requires price.")
            rounded_px = round_to_step(order.price, filters["tickSize"])
            params["type"] = "LIMIT"
            params["timeInForce"] = "GTC"
            params["price"] = format_decimal_str(rounded_px)
        elif norm_type in {"SL", "STOP_LOSS"}:
            if order.trigger_price is None:
                raise BrokerError("STOP_LOSS order requires trigger_price.")
            rounded_stop = round_to_step(order.trigger_price, filters["tickSize"])
            params["type"] = "STOP_LOSS"
            params["stopPrice"] = format_decimal_str(rounded_stop)
        else:
            params["type"] = "MARKET"

        try:
            resp = await self._signed_request("POST", "/api/v3/order", params)
        except httpx.TimeoutException:
            return await self._reconcile_timeout_order(
                symbol=clean_symbol,
                client_order_id=client_order_id,
                requested_qty=rounded_qty,
                side=order.side,
                order_type=params["type"],
            )

        if resp.status_code >= 400:
            err_body: dict[str, Any] = {}
            try:
                err_body = resp.json()
            except Exception:
                err_body = {}
            if err_body.get("code") == -1007 or "-1007" in resp.text:
                return await self._reconcile_timeout_order(
                    symbol=clean_symbol,
                    client_order_id=client_order_id,
                    requested_qty=rounded_qty,
                    side=order.side,
                    order_type=params["type"],
                )
            raise BrokerError(f"Binance order rejected ({resp.status_code}): {resp.text}")

        return self._parse_order_response(resp.json(), fallback_qty=rounded_qty)

    async def modify_order(
        self,
        order_id: str,
        changes: BrokerOrderModifyRequest,
    ) -> BrokerOrderResult:
        if not changes.symbol:
            raise BrokerError("Binance cancel-replace requires symbol.")
        clean_symbol = changes.symbol.strip().upper().replace("/", "").replace("-", "")
        filters = await self.get_symbol_filters(clean_symbol)

        qty_val = round_to_step(changes.qty or 0.0, filters["stepSize"])
        if qty_val <= 0:
            raise BrokerError("modify_order requires a valid positive qty.")

        params: dict[str, Any] = {
            "symbol": clean_symbol,
            "cancelOrderId": order_id,
            "cancelReplaceMode": "STOP_ON_FAILURE",
            "side": "BUY",
            "type": (changes.order_type or "LIMIT").upper(),
            "quantity": format_decimal_str(qty_val),
        }
        if changes.price is not None:
            params["timeInForce"] = "GTC"
            params["price"] = format_decimal_str(round_to_step(changes.price, filters["tickSize"]))

        resp = await self._signed_request("POST", "/api/v3/order/cancelReplace", params)
        if resp.status_code >= 400:
            raise BrokerError(f"Binance modify_order failed ({resp.status_code}): {resp.text}")
        new_resp = resp.json().get("newOrderResponse") or resp.json()
        return self._parse_order_response(new_resp, fallback_qty=qty_val)

    async def cancel_order(
        self,
        order_id: str,
        symbol: str | None = None,
    ) -> BrokerOrderResult:
        if not symbol:
            raise BrokerError("Binance cancel_order requires symbol.")
        clean_symbol = symbol.strip().upper().replace("/", "").replace("-", "")
        resp = await self._signed_request(
            "DELETE",
            "/api/v3/order",
            {"symbol": clean_symbol, "orderId": order_id},
        )
        if resp.status_code >= 400:
            raise BrokerError(f"Binance cancel_order failed ({resp.status_code}): {resp.text}")
        return self._parse_order_response(resp.json())

    async def get_order_book(self, symbol: str, depth: int = 10) -> OrderBookSnapshot:
        clean_symbol = symbol.strip().upper().replace("/", "").replace("-", "")
        limit = max(5, min(depth, 100))
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                f"{self.base_url}/api/v3/depth",
                params={"symbol": clean_symbol, "limit": limit},
            )
        if resp.status_code >= 400:
            raise BrokerError(f"Binance depth failed ({resp.status_code}): {resp.text}")

        data = resp.json()
        bids: list[OrderBookLevel] = []
        asks: list[OrderBookLevel] = []
        bid_cum = 0.0
        ask_cum = 0.0
        for px_str, qty_str in data.get("bids", [])[:depth]:
            px, qty = float(px_str), float(qty_str)
            bid_cum += qty
            bids.append(OrderBookLevel(price=px, size=qty, total=round(bid_cum, 6)))
        for px_str, qty_str in data.get("asks", [])[:depth]:
            px, qty = float(px_str), float(qty_str)
            ask_cum += qty
            asks.append(OrderBookLevel(price=px, size=qty, total=round(ask_cum, 6)))

        spread = round(asks[0].price - bids[0].price, 6) if bids and asks else 0.0
        return OrderBookSnapshot(symbol=clean_symbol, spread=spread, bids=bids, asks=asks)

    async def health_check(self) -> BrokerHealth:
        start = time.perf_counter()
        try:
            offset = await self.sync_time()
            latency = round((time.perf_counter() - start) * 1000.0, 2)
            return BrokerHealth(
                broker=self.broker_id,
                connected=True,
                environment="testnet" if self.testnet else "live",
                latency_ms=latency,
                message=f"Binance reachable (clock offset {offset:+d} ms).",
                checked_at=datetime.now(UTC),
            )
        except Exception as exc:
            return BrokerHealth(
                broker=self.broker_id,
                connected=False,
                environment="testnet" if self.testnet else "live",
                message=str(exc),
                checked_at=datetime.now(UTC),
            )
