from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .base import BaseBroker, BrokerError


@dataclass(frozen=True, slots=True)
class BrokerPluginSpec:
    """Declarative plugin metadata for a broker implementing BaseBroker."""

    broker_id: str
    display_name: str
    asset_classes: tuple[str, ...]
    supports_testnet: bool
    requires_static_ip: bool
    factory: Callable[..., BaseBroker]


class BrokerPluginRegistry:
    """Extensible plugin registry for Zerodha Kite, IBKR, Upstox, Dhan, Binance, and Kotak Neo."""

    def __init__(self) -> None:
        self._plugins: dict[str, BrokerPluginSpec] = {}

    def register(self, spec: BrokerPluginSpec) -> None:
        key = spec.broker_id.strip().lower()
        self._plugins[key] = spec

    def list_plugins(self) -> list[dict[str, Any]]:
        return [
            {
                "broker_id": spec.broker_id,
                "display_name": spec.display_name,
                "asset_classes": list(spec.asset_classes),
                "supports_testnet": spec.supports_testnet,
                "requires_static_ip": spec.requires_static_ip,
            }
            for spec in self._plugins.values()
        ]

    def create(self, broker_id: str, **kwargs: Any) -> BaseBroker:
        spec = self._plugins.get(broker_id.strip().lower())
        if spec is None:
            available = ", ".join(sorted(self._plugins.keys())) or "none"
            raise BrokerError(
                f"Unknown broker plugin '{broker_id}'. Registered plugins: {available}."
            )
        return spec.factory(**kwargs)
