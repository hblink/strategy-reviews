"""Command line: init, rebalance, sync, score, status."""

from __future__ import annotations

import argparse
import os
from typing import Any

from . import engine
from .broker import Broker
from .ledger import Ledger

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ledger(root: str) -> tuple[Ledger, dict[str, Any]]:
    cfg = engine.load_config(root)
    return Ledger(os.path.join(root, "state", "ledger.json"), cfg["notional_per_agent"], list(cfg["agents"])), cfg


def cmd_status(root: str) -> None:
    broker = Broker.from_env()
    ledger, cfg = _ledger(root)
    account = broker.account()
    print(f"account {account['account_number']} equity {account['equity']} cash {account['cash']} open={broker.is_open()}")
    held = set()
    for agent in cfg["agents"]:
        held |= set(ledger.positions(agent))
    marks = broker.marks(held) if held else {}
    for agent in cfg["agents"]:
        eq = ledger.equity(agent, marks) if any(ledger.positions(agent)) else ledger.cash(agent)
        print(f"  {agent:<15} equity {eq:,.2f} cash {ledger.cash(agent):,.2f} {ledger.positions(agent) or '{}'}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="arena")
    parser.add_argument("--root", default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="open the books")
    p_init.add_argument("--submit", action="store_true")
    p_init.add_argument("--agents", default=None, help="comma separated subset")
    p_init.add_argument("--tif", default=None)

    p_reb = sub.add_parser("rebalance", help="daily rebalance")
    p_reb.add_argument("--submit", action="store_true")
    p_reb.add_argument("--agents", default=None, help="comma separated subset")
    p_reb.add_argument("--tif", default=None)

    sub.add_parser("sync", help="apply unseen fills")
    sub.add_parser("score", help="write reports/scoreboard.md")
    sub.add_parser("status", help="account and per-agent books")

    args = parser.parse_args()
    root = os.path.abspath(args.root)

    if args.command == "init":
        only = [a.strip() for a in args.agents.split(",")] if args.agents else None
        engine.cycle(root, "init", args.submit, only=only, tif_override=args.tif)
    elif args.command == "rebalance":
        only = [a.strip() for a in args.agents.split(",")] if args.agents else None
        engine.cycle(root, "rebalance", args.submit, only=only, tif_override=args.tif)
    elif args.command == "sync":
        engine.sync(root)
    elif args.command == "score":
        engine.score(root)
    elif args.command == "status":
        cmd_status(root)


if __name__ == "__main__":
    main()
