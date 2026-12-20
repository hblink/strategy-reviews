"""Market data: consolidated hourly bars from LSE, daily bars from Alpaca.

The hourly feed matters for Delta Pulse: Alpaca's free IEX feed carries only a
few hundred shares per hour for GLD, and the indicator's bar delta is built from
volume, so IEX-only volume would change the statistic rather than sample it.
LSE exports consolidated hourly candles.
"""

from __future__ import annotations

import csv
import io
import os
from datetime import date, datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

import requests

LSE_BASE = "https://download.londonstrategicedge.com/v3"
ET = ZoneInfo("America/New_York")


class DataError(RuntimeError):
    pass


def _cache_path(cache_dir: str, name: str) -> str:
    os.makedirs(cache_dir, exist_ok=True)
    return os.path.join(cache_dir, name)


def lse_hourly_bars(symbol: str, days: int, cache_dir: str) -> list[dict[str, Any]]:
    """Consolidated 1h candles, oldest first, timestamps in epoch seconds UTC."""
    today = date.today()
    start = today - timedelta(days=days)
    name = f"lse_{symbol}_1h_{start.isoformat()}_{today.isoformat()}.csv"
    path = _cache_path(cache_dir, name)
    if not os.path.exists(path):
        key = os.environ.get("LSE_API_KEY", "")
        if not key:
            raise DataError("LSE_API_KEY is not set")
        url = (
            f"{LSE_BASE}/export?market=us_stocks&symbol={symbol}"
            f"&timeframe=1h&from={start.isoformat()}&to={today.isoformat()}&format=csv"
        )
        r = requests.get(url, headers={"X-API-Key": key}, timeout=120)
        if r.status_code >= 400:
            raise DataError(f"LSE export {symbol} -> {r.status_code}: {r.text[:300]}")
        body = r.text.strip()
        if not body.startswith('"time"'):
            raise DataError(f"LSE export {symbol} returned no candles: {body[:200]}")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body + "\n")

    bars: list[dict[str, Any]] = []
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            stamp = datetime.strptime(row["time"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=ET)
            bars.append(
                {
                    "time": int(stamp.timestamp()),
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": float(row["volume"]),
                }
            )
    bars.sort(key=lambda b: b["time"])
    return bars


def alpaca_daily_bars(broker, symbol: str, days: int) -> list[dict[str, Any]]:
    start = (date.today() - timedelta(days=days)).isoformat() + "T00:00:00Z"
    raw = broker.daily_bars(symbol, start=start)
    out = []
    for b in raw:
        stamp = datetime.fromisoformat(b["t"].replace("Z", "+00:00"))
        out.append(
            {
                "time": int(stamp.timestamp()),
                "open": float(b["o"]),
                "high": float(b["h"]),
                "low": float(b["l"]),
                "close": float(b["c"]),
                "volume": float(b["v"]),
            }
        )
    out.sort(key=lambda x: x["time"])
    return out


def write_pine_dataset(path: str, symbol: str, timeframe: str, bars: list[dict[str, Any]]) -> str:
    import json

    os.makedirs(os.path.dirname(path), exist_ok=True)
    payload = {
        "symbol": symbol,
        "timeframe": timeframe,
        "range": f"{len(bars)} bars",
        "bars": bars,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    return path


def features(broker, symbol: str, days: int = 400) -> dict[str, Any]:
    """Compact daily snapshot used by the LLM agent: level, returns, vol."""
    bars = alpaca_daily_bars(broker, symbol, days)
    closes = [b["close"] for b in bars]
    if len(closes) < 25:
        return {"symbol": symbol, "close": closes[-1] if closes else None, "bars": len(closes)}

    def ret(n: int) -> float | None:
        if len(closes) <= n:
            return None
        return round(closes[-1] / closes[-1 - n] - 1.0, 4)

    rets = [closes[i] / closes[i - 1] - 1.0 for i in range(max(1, len(closes) - 20), len(closes))]
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / max(1, len(rets) - 1)
    return {
        "symbol": symbol,
        "close": round(closes[-1], 2),
        "bars": len(closes),
        "r_1w": ret(5),
        "r_1m": ret(21),
        "r_3m": ret(63),
        "vol_20d": round((var ** 0.5) * (252 ** 0.5), 4),
    }
