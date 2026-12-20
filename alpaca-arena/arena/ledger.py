"""Per-agent books.

The paper account is shared, so the broker's positions are a net exposure across
all four agents. Attribution therefore lives on our side: every submitted order
gets ``arena:<agent>:<seq>`` as its client_order_id, the order id is recorded
against that string, and every FILL activity is applied to the agent that owns
the order. An activity with no matching order is ignored, never guessed.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Ledger:
    def __init__(self, path: str, notional: float, agent_names: list[str]):
        self.path = path
        self.data: dict[str, Any] = {
            "created_at": _now(),
            "notional": notional,
            "agents": {},
            "order_seq": {},
            "last_sync": None,
            "snapshots": [],
        }
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                self.data = json.load(fh)
        for name in agent_names:
            self._ensure(name)

    def _ensure(self, agent: str) -> dict[str, Any]:
        agents = self.data["agents"]
        if agent not in agents:
            agents[agent] = {
                "cash": float(self.data["notional"]),
                "positions": {},
                "fills": [],
                "traded_notional": 0.0,
            }
            self.data["order_seq"].setdefault(agent, 0)
        return agents[agent]

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=1)
        os.replace(tmp, self.path)

    # --- attribution ------------------------------------------------------
    def next_client_order_id(self, agent: str) -> str:
        seq = int(self.data["order_seq"].get(agent, 0)) + 1
        self.data["order_seq"][agent] = seq
        return f"arena:{agent}:{seq:06d}"

    def cash(self, agent: str) -> float:
        return float(self._ensure(agent)["cash"])

    def position(self, agent: str, symbol: str) -> int:
        return int(self._ensure(agent)["positions"].get(symbol, 0))

    def positions(self, agent: str) -> dict[str, int]:
        return {k: int(v) for k, v in self._ensure(agent)["positions"].items() if v}

    # --- fills ------------------------------------------------------------
    def apply_fill(
        self,
        agent: str,
        symbol: str,
        side: str,
        qty: float,
        price: float,
        activity_id: str,
    ) -> bool:
        book = self._ensure(agent)
        if activity_id in book["fills"]:
            return False
        notional = float(qty) * float(price)
        if side == "buy":
            book["cash"] -= notional
            book["positions"][symbol] = int(book["positions"].get(symbol, 0)) + int(qty)
        elif side == "sell":
            book["cash"] += notional
            book["positions"][symbol] = int(book["positions"].get(symbol, 0)) - int(qty)
        else:
            raise ValueError(f"unknown fill side {side!r}")
        if book["positions"].get(symbol) == 0:
            book["positions"].pop(symbol, None)
        book["fills"].append(activity_id)
        book["traded_notional"] += notional
        return True

    # --- valuation --------------------------------------------------------
    def equity(self, agent: str, marks: dict[str, float], fallback: dict[str, float] | None = None) -> float:
        book = self._ensure(agent)
        value = 0.0
        for sym, qty in book["positions"].items():
            px = marks.get(sym) or (fallback or {}).get(sym)
            if px is None:
                raise KeyError(f"no mark for {sym} held by {agent}")
            value += int(qty) * float(px)
        return float(book["cash"]) + value

    def snapshot(self, marks: dict[str, float], when: str | None = None) -> dict[str, Any]:
        last_marks: dict[str, float] = {}
        for snap in self.data["snapshots"]:
            last_marks.update(snap.get("marks", {}))
        merged = {**last_marks, **marks}
        day = (when or _now())[:10]
        row: dict[str, Any] = {
            "date": day,
            "time": when or _now(),
            "marks": {s: float(p) for s, p in merged.items()},
            "equity": {},
            "cash": {},
            "positions": {},
        }
        for agent in self.data["agents"]:
            row["equity"][agent] = round(self.equity(agent, merged), 2)
            row["cash"][agent] = round(self.cash(agent), 2)
            row["positions"][agent] = self.positions(agent)
        # One row per calendar day: a later run the same day replaces it, so the
        # scoreboard is a daily series rather than an intraday one.
        self.data["snapshots"] = [s for s in self.data["snapshots"] if s["date"] != day]
        self.data["snapshots"].append(row)
        self.data["snapshots"].sort(key=lambda s: s["date"])
        return row

    def series(self) -> dict[str, list[dict[str, Any]]]:
        out: dict[str, list[dict[str, Any]]] = {a: [] for a in self.data["agents"]}
        for snap in self.data["snapshots"]:
            for agent, eq in snap["equity"].items():
                out.setdefault(agent, []).append({"date": snap["date"], "equity": float(eq)})
        return out
