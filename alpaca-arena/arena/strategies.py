"""The four agents.

Each returns target weights over the arena universe, which the engine turns into
share orders against a fixed 25k notional. Weights are long-only and sum to at
most 1.0; anything else is rejected rather than clipped, so a broken strategy
shows up as no position instead of a plausible-looking one.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from datetime import date
from typing import Any

import requests

from . import data
from .broker import Broker
from .ledger import Ledger

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class StrategyError(RuntimeError):
    pass


# --- Delta Pulse ---------------------------------------------------------
SIGNAL_TITLES = {
    "Bull divergence": 1.0,
    "Thrust up": 1.0,
    "Bear divergence": 0.0,
    "Thrust down": 0.0,
}


def delta_pulse_targets(
    broker: Broker,
    cfg: dict[str, Any],
    root: str,
) -> dict[str, float]:
    symbol = cfg["agents"]["delta-pulse"]["symbol"]
    bars = data.lse_hourly_bars(symbol, cfg["data"]["hourly_days"], os.path.join(root, "state", "cache"))
    if len(bars) < 250:
        raise StrategyError(f"Delta Pulse needs 250+ hourly bars, got {len(bars)}")

    dataset = data.write_pine_dataset(
        os.path.join(root, "state", "datasets", f"{symbol}_1h.json"),
        symbol,
        "1h",
        bars,
    )
    plan_path = os.path.join(root, "state", "datasets", f"{symbol}_1h_plan.json")
    with open(plan_path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "datasets": [{"file": dataset, "symbol": symbol, "timeframe": "1h"}],
                "variants": [{"name": "estimate", "inputs": {}}],
            },
            fh,
        )
    out_path = os.path.join(root, "state", "runs", f"delta_pulse_{date.today().isoformat()}.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "node",
        cfg["pine_runner"],
        "--plan",
        plan_path,
        "--pine",
        os.path.join(root, "pine", "delta-pulse.pine"),
        "--out",
        out_path,
    ]
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise StrategyError(f"pine runner failed ({proc.returncode}): {proc.stderr[-400:]}")

    with open(out_path, encoding="utf-8") as fh:
        run = json.load(fh)["runs"][0]
    latest: dict[str, Any] | None = None
    for plot in run["plots"]:
        title = plot.get("title")
        if title not in SIGNAL_TITLES:
            continue
        for point in plot.get("points") or []:
            if point.get("value"):
                if latest is None or point["time"] > latest["time"]:
                    latest = {
                        "time": point["time"],
                        "signal": title,
                        "weight": SIGNAL_TITLES[title],
                    }
    state = {
        "computed_at": date.today().isoformat(),
        "bars": len(bars),
        "last_bar": bars[-1]["time"],
        "signal": latest,
        "weight": (latest or {}).get("weight", 0.0),
    }
    os.makedirs(os.path.join(root, "state"), exist_ok=True)
    with open(os.path.join(root, "state", "signals.json"), "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
    return {symbol: float(state["weight"])} if state["weight"] else {}


# --- Buy and hold --------------------------------------------------------
def buy_hold_targets(cfg: dict[str, Any], ledger: Ledger) -> dict[str, float] | None:
    symbol = cfg["agents"]["buy-hold"]["symbol"]
    if ledger.position("buy-hold", symbol) > 0 or ledger.cash("buy-hold") < 1000:
        return None
    return {symbol: 1.0}


# --- Flat ----------------------------------------------------------------
def flat_targets() -> dict[str, float]:
    return {}


# --- Study books ----------------------------------------------------------
# A book that implements a written study rather than a live signal: the signed
# weights in config are opened once and held, so the outcome is a clean test of
# the study's call against the same account as the other books. Negative
# weights are shorts.
def study_targets(cfg: dict[str, Any], agent: str, mode: str) -> dict[str, float] | None:
    spec = cfg["agents"][agent]
    weights = spec.get("weights") or {}
    gross = sum(abs(float(w)) for w in weights.values())
    if not weights:
        raise StrategyError(f"{agent}: study book has no weights")
    if gross > 1.0 + 1e-6:
        raise StrategyError(f"{agent}: gross weights {gross:.4f} > 1.0")
    if any(s not in cfg["universe"] + list(spec.get("symbols") or []) for s in weights):
        extra = [s for s in weights if s not in cfg["universe"] + list(spec.get("symbols") or [])]
        raise StrategyError(f"{agent}: {extra} not in the study symbol list")
    if mode != "init":
        return None  # opened once and held; a daily rebalance would compound the short
    return {s: float(w) for s, w in weights.items() if float(w) != 0}


# --- LLM discretion ------------------------------------------------------
PROMPT = """You are one competitor in a paper-trading arena. Allocate the $__NOTIONAL__ book across the listed US tickers for the next session.

Rules:
- Weights are long-only, between 0 and __MAX_WEIGHT__ per name, and must sum to at most 1.0.
- Leave the remainder in cash. Do not add leverage.
- Use only the data below; do not assume knowledge after __TODAY__.

Data (daily, IEX prices, returns are fractions):
__ROWS__

Current book: __BOOK__

Reply with exactly one JSON object and no other text:
{"weights": {"TICKER": 0.0}, "rationale": "one sentence"}"""


def _parse_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise StrategyError("no JSON object in the model reply")
    return json.loads(match.group(0))


def _response_text(body: dict[str, Any]) -> str:
    """Responses API: concatenate output_text from message items."""
    parts: list[str] = []
    for item in body.get("output") or []:
        if item.get("type") != "message":
            continue
        for chunk in item.get("content") or []:
            if chunk.get("type") in {"output_text", "text"}:
                parts.append(str(chunk.get("text", "")))
    return "\n".join(p for p in parts if p).strip()


def validate_weights(
    payload: dict[str, Any], universe: list[str], max_weight: float
) -> dict[str, float]:
    weights = payload.get("weights")
    if not isinstance(weights, dict) or not weights:
        raise StrategyError("weights missing or empty")
    clean: dict[str, float] = {}
    for symbol, weight in weights.items():
        if symbol not in universe:
            raise StrategyError(f"weight for {symbol} is outside the universe")
        if not isinstance(weight, (int, float)):
            raise StrategyError(f"weight for {symbol} is not a number")
        w = float(weight)
        if w < 0 or w > max_weight:
            raise StrategyError(f"weight for {symbol} outside [0, {max_weight}]")
        if w > 0:
            clean[symbol] = round(w, 4)
    total = sum(clean.values())
    if total > 1.0 + 1e-6:
        raise StrategyError(f"weights sum to {total:.4f} > 1.0")
    if not clean:
        raise StrategyError("all weights are zero")
    return clean


def llm_targets(
    broker: Broker,
    cfg: dict[str, Any],
    root: str,
    ledger: Ledger,
) -> dict[str, float]:
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise StrategyError("OPENROUTER_API_KEY is not set")
    decision_path = os.path.join(root, "state", "decisions", f"{date.today().isoformat()}.json")
    if os.path.exists(decision_path) and os.environ.get("ARENA_LLM_REFRESH") != "1":
        with open(decision_path, encoding="utf-8") as fh:
            cached = json.load(fh)
        if cached.get("weights"):
            return {k: float(v) for k, v in cached["weights"].items()}
    universe = [s for s in cfg["universe"] if s not in cfg["excluded_symbols"]]
    rows = []
    for symbol in universe:
        rows.append(data.features(broker, symbol, cfg["data"]["daily_days"]))
    book = ledger.positions("llm-discretion")
    book_value = ledger.cash("llm-discretion")
    if book:
        marks = broker.marks(list(book))
        if all(s in marks for s in book):
            book_value = ledger.equity("llm-discretion", marks)
    prompt = (
        PROMPT.replace("__NOTIONAL__", f"{int(cfg['notional_per_agent']):,}")
        .replace("__MAX_WEIGHT__", f"{float(cfg['agents']['llm-discretion']['max_weight']):.2f}")
        .replace("__TODAY__", date.today().isoformat())
        .replace("__ROWS__", json.dumps(rows, indent=0))
        .replace("__BOOK__", json.dumps({"equity": round(book_value, 2), "positions": book}))
    )
    r = requests.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": cfg["agents"]["llm-discretion"]["preset"],
            "input": prompt,
            "tools": [],
            "max_output_tokens": 1200,
        },
        timeout=180,
    )
    if r.status_code >= 400:
        raise StrategyError(f"OpenRouter -> {r.status_code}: {r.text[:300]}")
    body = r.json()
    text = _response_text(body)
    record = {
        "date": date.today().isoformat(),
        "model": body.get("model"),
        "prompt": prompt,
        "reply": text,
        "usage": body.get("usage"),
    }
    decisions_dir = os.path.join(root, "state", "decisions")
    os.makedirs(decisions_dir, exist_ok=True)
    with open(os.path.join(decisions_dir, f"{date.today().isoformat()}.json"), "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=1)
    payload = _parse_json_object(text)
    record["weights"] = validate_weights(payload, universe, float(cfg["agents"]["llm-discretion"]["max_weight"]))
    record["rationale"] = str(payload.get("rationale", ""))[:300]
    with open(os.path.join(decisions_dir, f"{date.today().isoformat()}.json"), "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=1)
    return record["weights"]
OPENROUTER_URL = "https://openrouter.ai/api/v1/responses"
