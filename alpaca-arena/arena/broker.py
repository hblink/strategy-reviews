"""Thin Alpaca client: paper trading plus the market-data endpoints the arena needs.

Every order carries a client_order_id of the form ``arena:<agent>:<seq>``. That
string is the only join key between the broker's books and the per-agent ledger,
so it is written before the order is sent and never derived afterwards.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Iterable

import requests

TRADING_BASE = "https://paper-api.alpaca.markets"
DATA_BASE = "https://data.alpaca.markets"


class BrokerError(RuntimeError):
    pass


@dataclass
class Broker:
    key: str
    secret: str
    trading_base: str = TRADING_BASE
    data_base: str = DATA_BASE
    timeout: int = 30

    @classmethod
    def from_env(cls) -> "Broker":
        key = os.environ.get("ALPACA_API_KEY", "")
        secret = os.environ.get("ALPACA_SECRET_API_KEY", "")
        if not key or not secret:
            raise BrokerError("ALPACA_API_KEY / ALPACA_SECRET_API_KEY are not set")
        return cls(key=key, secret=secret)

    # --- plumbing ---------------------------------------------------------
    def _headers(self) -> dict[str, str]:
        return {"APCA-API-KEY-ID": self.key, "APCA-API-SECRET-KEY": self.secret}

    def _get(self, url: str, params: dict[str, Any] | None = None) -> Any:
        r = requests.get(url, params=params, headers=self._headers(), timeout=self.timeout)
        if r.status_code >= 400:
            raise BrokerError(f"GET {url} -> {r.status_code}: {r.text[:300]}")
        return r.json()

    def _post(self, url: str, payload: dict[str, Any]) -> Any:
        r = requests.post(url, json=payload, headers=self._headers(), timeout=self.timeout)
        if r.status_code >= 400:
            raise BrokerError(f"POST {url} -> {r.status_code}: {r.text[:300]}")
        return r.json()

    # --- account ----------------------------------------------------------
    def account(self) -> dict[str, Any]:
        return self._get(f"{self.trading_base}/v2/account")

    def positions(self) -> list[dict[str, Any]]:
        return self._get(f"{self.trading_base}/v2/positions")

    def clock(self) -> dict[str, Any]:
        return self._get(f"{self.trading_base}/v2/clock")

    def is_open(self) -> bool:
        return bool(self.clock().get("is_open"))

    # --- orders -----------------------------------------------------------
    def submit_order(
        self,
        symbol: str,
        qty: int,
        side: str,
        client_order_id: str,
        time_in_force: str,
    ) -> dict[str, Any]:
        payload = {
            "symbol": symbol,
            "qty": str(int(qty)),
            "side": side,
            "type": "market",
            "time_in_force": time_in_force,
            "client_order_id": client_order_id,
        }
        return self._post(f"{self.trading_base}/v2/orders", payload)

    def order(self, order_id: str) -> dict[str, Any]:
        return self._get(f"{self.trading_base}/v2/orders/{order_id}")

    def orders(self, status: str = "all", after: str | None = None, limit: int = 500) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"status": status, "limit": limit, "direction": "asc"}
        if after:
            params["after"] = after
        return self._get(f"{self.trading_base}/v2/orders", params)

    def wait_terminal(self, order_id: str, timeout: float = 60.0) -> dict[str, Any]:
        """Poll until the order reaches a state that will not fill further."""
        terminal = {"filled", "canceled", "expired", "rejected", "done_for_day"}
        deadline = time.time() + timeout
        last = self.order(order_id)
        while last.get("status") not in terminal and time.time() < deadline:
            time.sleep(1.0)
            last = self.order(order_id)
        return last

    # --- activities (the fill tape) ---------------------------------------
    def fill_activities(self, after: str | None = None, page_size: int = 100) -> list[dict[str, Any]]:
        params: dict[str, Any] = {
            "activity_types": "FILL",
            "direction": "asc",
            "page_size": page_size,
        }
        if after:
            params["after"] = after
        return self._get(f"{self.trading_base}/v2/account/activities", params)

    # --- market data ------------------------------------------------------
    def latest_trade(self, symbol: str) -> float | None:
        try:
            d = self._get(
                f"{self.data_base}/v2/stocks/{symbol}/trades/latest",
                {"feed": "iex"},
            )
            return float(d["trade"]["p"])
        except (BrokerError, KeyError, TypeError):
            return None

    def daily_bars(self, symbol: str, start: str, limit: int = 10000) -> list[dict[str, Any]]:
        d = self._get(
            f"{self.data_base}/v2/stocks/{symbol}/bars",
            {
                "timeframe": "1Day",
                "start": start,
                "limit": limit,
                "feed": "iex",
                "adjustment": "all",
            },
        )
        return d.get("bars") or []

    def marks(self, symbols: Iterable[str]) -> dict[str, float]:
        out: dict[str, float] = {}
        for s in symbols:
            px = self.latest_trade(s)
            if px is not None:
                out[s] = px
        return out
