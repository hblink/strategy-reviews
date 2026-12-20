"""Turn agent targets into tagged orders, apply the fill tape, score the books."""

from __future__ import annotations

import json
import math
import os
from datetime import datetime, timedelta, timezone
from typing import Any

from . import strategies
from .broker import Broker
from .ledger import Ledger

ORDER_LOG = "state/orders.json"
UNMATCHED_LOG = "state/unmatched_fills.json"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_config(root: str) -> dict[str, Any]:
    with open(os.path.join(root, "config.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_orders(root: str) -> list[dict[str, Any]]:
    path = os.path.join(root, ORDER_LOG)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_orders(root: str, orders: list[dict[str, Any]]) -> None:
    path = os.path.join(root, ORDER_LOG)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(orders, fh, indent=1)
    os.replace(tmp, path)


def desired_qty(weight: float, notional: float, price: float) -> int:
    """Signed share count: long for a positive weight, short for a negative one.

    The magnitude is floored, never rounded up, so the position stays inside the
    weight rather than a share past it. A negative weight is how a study that
    says "avoid" gets expressed as a position.
    """
    if weight == 0 or price <= 0:
        return 0
    return int(math.copysign(math.floor(abs(weight) * notional / price), weight))


def record_error(root: str, agent: str, message: str) -> None:
    path = os.path.join(root, "state", "errors.json")
    rows: list[dict[str, Any]] = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            rows = json.load(fh)
    rows.append({"time": now(), "agent": agent, "error": message[:500]})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)


def plan_agent(
    agent: str,
    targets: dict[str, float],
    ledger: Ledger,
    marks: dict[str, float],
    cfg: dict[str, Any],
) -> list[dict[str, Any]]:
    notional = float(cfg["notional_per_agent"])
    orders: list[dict[str, Any]] = []
    symbols = set(targets) | set(ledger.positions(agent))
    for symbol in sorted(symbols):
        price = marks.get(symbol)
        if price is None:
            raise KeyError(f"no mark for {symbol}; cannot size {agent}'s order")
        current = ledger.position(agent, symbol)
        want = desired_qty(float(targets.get(symbol, 0.0)), notional, price)
        delta = want - current
        if delta == 0:
            continue
        if (current > 0 and want < 0) or (current < 0 and want > 0):
            # Alpaca refuses an order that crosses long to short ("insufficient
            # qty available for order"). Close to flat now; the next rebalance
            # opens the other side. Two orders in one plan would not work: a
            # queued opg order cannot be gated on the first one having filled.
            orders.append(
                {
                    "agent": agent,
                    "symbol": symbol,
                    "side": "sell" if current > 0 else "buy",
                    "qty": abs(current),
                    "price": price,
                }
            )
            continue
        orders.append(
            {
                "agent": agent,
                "symbol": symbol,
                "side": "buy" if delta > 0 else "sell",
                "qty": abs(delta),
                "price": price,
            }
        )
    return orders


def targets_for(
    agent: str,
    cfg: dict[str, Any],
    broker: Broker,
    ledger: Ledger,
    root: str,
    mode: str,
) -> dict[str, float] | None:
    kind = cfg["agents"][agent]["kind"]
    if kind == "delta_pulse":
        return strategies.delta_pulse_targets(broker, cfg, root)
    if kind == "buy_hold":
        # The benchmark buys once and is never rebalanced. Returning {} in
        # rebalance mode planned a full liquidation of the benchmark book, so
        # the rebalance path returns None: "no op", not "flat".
        return strategies.buy_hold_targets(cfg, ledger) if mode == "init" else None
    if kind == "study":
        return strategies.study_targets(cfg, agent, mode)
    if kind == "flat":
        return strategies.flat_targets()
    if kind == "llm":
        return strategies.llm_targets(broker, cfg, root, ledger)
    raise ValueError(f"unknown agent kind {kind!r}")


def cycle(
    root: str,
    mode: str,
    submit: bool,
    only: list[str] | None = None,
    tif_override: str | None = None,
) -> list[dict[str, Any]]:
    cfg = load_config(root)
    broker = Broker.from_env()
    agents = list(cfg["agents"])
    ledger = Ledger(os.path.join(root, "state", "ledger.json"), cfg["notional_per_agent"], agents)

    mark_symbols = list(cfg["universe"])
    for spec in cfg["agents"].values():
        if spec.get("kind") == "study":
            mark_symbols += [s for s in spec.get("weights", {}) if s not in mark_symbols]
    marks = broker.marks(mark_symbols)
    held = set()
    for a in agents:
        held |= set(ledger.positions(a))
    missing = [s for s in held if s not in marks]
    if missing:
        last = {}
        for snap in ledger.data["snapshots"]:
            last.update(snap.get("marks", {}))
        for s in missing:
            if s in last:
                marks[s] = last[s]
    if missing and not all(s in marks for s in missing):
        raise KeyError(f"no marks for held symbols {missing}")

    selected = [a for a in agents if not only or a in only]
    plan: list[dict[str, Any]] = []
    for agent in selected:
        try:
            targets = targets_for(agent, cfg, broker, ledger, root, mode)
        except Exception as exc:  # a broken agent must not stop the other books
            record_error(root, agent, str(exc))
            print(f"  {agent}: ERROR {exc}")
            continue
        if targets is None:
            print(f"  {agent}: hold (nothing to do this cycle)")
            continue
        plan.extend(plan_agent(agent, targets, ledger, marks, cfg))

    plan.sort(key=lambda o: (o["side"] != "sell", o["agent"], o["symbol"]))
    print(f"{mode}: {len(plan)} orders across {len(selected)} agents")
    for o in plan:
        print(
            f"  {o['side']:<4} {o['qty']:>5} {o['symbol']:<5} "
            f"@ {o['price']:.2f}  {o['agent']}"
        )

    if not submit:
        print("plan only (no orders sent); pass --submit to execute")
        return plan

    tif = tif_override or (cfg["order_tif_rth"] if broker.is_open() else cfg["order_tif_closed"])
    orders = load_orders(root)
    if not ledger.data.get("last_sync"):
        # No fills have been attributed yet; do not read the account's history
        # back as if it belonged to the arena.
        ledger.data["last_sync"] = now()
        ledger.save()
    for o in plan:
        cid = ledger.next_client_order_id(o["agent"])
        ledger.save()  # the id is committed before the order exists
        try:
            sent = broker.submit_order(o["symbol"], o["qty"], o["side"], cid, tif)
        except Exception as exc:  # record, keep going: one bad order must not hide the rest
            orders.append({**o, "client_order_id": cid, "tif": tif, "error": str(exc), "submitted_at": now()})
            save_orders(root, orders)
            print(f"  rejected {cid}: {exc}")
            continue
        orders.append(
            {
                **o,
                "client_order_id": cid,
                "order_id": sent.get("id"),
                "tif": tif,
                "status": sent.get("status"),
                "submitted_at": now(),
            }
        )
        save_orders(root, orders)
        # A market-on-open order sits queued until the next session; polling it
        # for a fill now only delays the other orders.
        if tif == cfg["order_tif_rth"] and broker.is_open():
            final = broker.wait_terminal(sent["id"], timeout=90)
        else:
            final = sent
        for rec in orders:
            if rec.get("order_id") == sent["id"]:
                rec["status"] = final.get("status")
                rec["filled_qty"] = final.get("filled_qty")
                rec["filled_avg_price"] = final.get("filled_avg_price")
        save_orders(root, orders)
        print(f"  sent {cid}: {final.get('status')}")

    sync(root)
    return plan


def sync(root: str) -> int:
    """Apply unseen FILL activities to the owning agent. Idempotent."""
    cfg = load_config(root)
    broker = Broker.from_env()
    ledger = Ledger(os.path.join(root, "state", "ledger.json"), cfg["notional_per_agent"], list(cfg["agents"]))
    orders = load_orders(root)
    by_order = {o["order_id"]: o for o in orders if o.get("order_id")}

    last = ledger.data.get("last_sync")
    after = None
    if last:
        after = (datetime.fromisoformat(last) - timedelta(minutes=5)).isoformat(timespec="seconds")
    fills = broker.fill_activities(after=after)

    applied = 0
    unmatched = []
    for fill in fills:
        order = by_order.get(fill.get("order_id"))
        if order is None:
            unmatched.append(fill.get("id"))
            continue
        if ledger.apply_fill(
            order["agent"],
            fill["symbol"],
            fill["side"],
            float(fill["qty"]),
            float(fill["price"]),
            str(fill["id"]),
        ):
            applied += 1

    ledger.data["last_sync"] = now()
    ledger.save()

    if unmatched:
        path = os.path.join(root, UNMATCHED_LOG)
        seen = set()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                seen = set(json.load(fh))
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(sorted(seen | set(unmatched)), fh)

    held = set()
    for agent in cfg["agents"]:
        held |= set(ledger.positions(agent))
    marks = broker.marks(held) if held else {}
    ledger.snapshot(marks)
    ledger.save()
    print(f"sync: applied {applied} fills, {len(unmatched)} unmatched, {len(held)} held symbols")
    return applied


# --- scoreboard ----------------------------------------------------------
def metrics(equities: list[float], traded_notional: float) -> dict[str, Any]:
    if len(equities) < 2:
        return {"days": len(equities), "total_return": 0.0}
    rets = [equities[i] / equities[i - 1] - 1.0 for i in range(1, len(equities))]
    n = len(rets)
    mean = sum(rets) / n
    var = sum((r - mean) ** 2 for r in rets) / max(1, n - 1)
    sd = var ** 0.5
    total = equities[-1] / equities[0] - 1.0
    peak = equities[0]
    max_dd = 0.0
    for eq in equities:
        peak = max(peak, eq)
        max_dd = min(max_dd, eq / peak - 1.0)
    tstat = mean / (sd / math.sqrt(n)) if sd > 0 and n > 1 else 0.0
    p_one = 0.5 * math.erfc(tstat / math.sqrt(2))
    return {
        "days": n,
        "total_return": total,
        "vol_annual": sd * math.sqrt(252),
        "max_drawdown": max_dd,
        "hit_rate": sum(1 for r in rets if r > 0) / n,
        "sharpe": (mean / sd * math.sqrt(252)) if sd > 0 else 0.0,
        "t_stat": tstat,
        "p_one_sided": p_one,
        "luck_bar": math.sqrt(2 * math.log(n)) if n > 1 else float("inf"),
        "turnover": traded_notional / (sum(equities) / len(equities)),
        "final_equity": equities[-1],
    }


def score(root: str) -> str:
    cfg = load_config(root)
    ledger = Ledger(os.path.join(root, "state", "ledger.json"), cfg["notional_per_agent"], list(cfg["agents"]))
    series = ledger.series()
    rows = []
    for agent in cfg["agents"]:
        eqs = [p["equity"] for p in series.get(agent, [])]
        m = metrics(eqs, float(ledger.data["agents"][agent]["traded_notional"]))
        rows.append((agent, m))

    reports = os.path.join(root, "reports")
    os.makedirs(reports, exist_ok=True)
    csv_path = os.path.join(reports, "scoreboard.csv")
    with open(csv_path, "w", encoding="utf-8") as fh:
        fh.write("date," + ",".join(cfg["agents"]) + "\n")
        by_date: dict[str, dict[str, float]] = {}
        for snap in ledger.data["snapshots"]:
            by_date[snap["date"]] = snap["equity"]
        for day in sorted(by_date):
            fh.write(day + "," + ",".join(f"{by_date[day].get(a, 0):.2f}" for a in cfg["agents"]) + "\n")

    lines = [
        "# Alpaca arena scoreboard",
        "",
        f"Generated {now()} from {len(ledger.data['snapshots'])} daily snapshot(s).",
        "",
        "| Agent | Days | Total return | Vol (ann.) | Max DD | Hit rate | Sharpe | t | p (one-sided) | Luck bar | Turnover | Equity |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for agent, m in rows:
        if m.get("days", 0) < 2:
            lines.append(f"| {agent} | 0 | — | — | — | — | — | — | — | — | — | {m.get('final_equity', cfg['notional_per_agent']):,.2f} |")
            continue
        lines.append(
            f"| {agent} | {m['days']} | {m['total_return']*100:+.2f}% | {m['vol_annual']*100:.2f}% | "
            f"{m['max_drawdown']*100:.2f}% | {m['hit_rate']*100:.0f}% | {m['sharpe']:.2f} | "
            f"{m['t_stat']:.2f} | {m['p_one_sided']:.3f} | {m['luck_bar']:.2f} | {m['turnover']:.2f} | "
            f"{m['final_equity']:,.2f} |"
        )
    lines += [
        "",
        "The luck bar is sqrt(2 ln n), the t a single series must clear before it is",
        "distinguishable from the best of n daily coin flips; it is a floor, not a result.",
        "Turnover is traded notional divided by mean equity.",
        "",
    ]
    md = os.path.join(reports, "scoreboard.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("\n".join(lines))
    return md
