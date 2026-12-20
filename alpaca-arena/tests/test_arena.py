"""Offline tests: attribution, sizing and scoring. No broker calls."""

from __future__ import annotations

import os
import tempfile
import unittest

from arena import engine, strategies
from arena.ledger import Ledger


class LedgerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "ledger.json")
        self.ledger = Ledger(self.path, 25000.0, ["a", "b"])

    def test_buy_and_sell_keep_equity_consistent(self) -> None:
        self.assertTrue(self.ledger.apply_fill("a", "SPY", "buy", 10, 100.0, "f1"))
        self.assertEqual(self.ledger.cash("a"), 24000.0)
        self.assertEqual(self.ledger.position("a", "SPY"), 10)
        self.assertEqual(self.ledger.equity("a", {"SPY": 100.0}), 25000.0)

        self.assertFalse(self.ledger.apply_fill("a", "SPY", "buy", 10, 100.0, "f1"))
        self.assertEqual(self.ledger.position("a", "SPY"), 10)

        self.assertTrue(self.ledger.apply_fill("a", "SPY", "sell", 5, 110.0, "f2"))
        self.assertEqual(self.ledger.position("a", "SPY"), 5)
        self.assertEqual(self.ledger.cash("a"), 24550.0)
        self.assertEqual(self.ledger.equity("a", {"SPY": 110.0}), 25100.0)

    def test_positions_drop_when_flat(self) -> None:
        self.ledger.apply_fill("a", "GLD", "buy", 5, 300.0, "f3")
        self.ledger.apply_fill("a", "GLD", "sell", 5, 301.0, "f4")
        self.assertEqual(self.ledger.positions("a"), {})

    def test_client_order_ids_are_sequential_and_unique(self) -> None:
        ids = [self.ledger.next_client_order_id("a") for _ in range(3)]
        self.assertEqual(ids, ["arena:a:000001", "arena:a:000002", "arena:a:000003"])
        self.assertEqual(self.ledger.next_client_order_id("b"), "arena:b:000001")
        self.assertLessEqual(max(len(i) for i in ids), 48)


class SizingTests(unittest.TestCase):
    def test_desired_qty_is_floor_not_round(self) -> None:
        self.assertEqual(engine.desired_qty(1.0, 25000, 727.18), 34)
        self.assertEqual(engine.desired_qty(0.5, 25000, 100.0), 125)
        self.assertEqual(engine.desired_qty(0.0, 25000, 100.0), 0)

    def test_plan_moves_current_to_target(self) -> None:
        tmp = tempfile.mkdtemp()
        ledger = Ledger(os.path.join(tmp, "ledger.json"), 25000.0, ["a"])
        ledger.apply_fill("a", "SPY", "buy", 20, 500.0, "f1")
        cfg = {"notional_per_agent": 25000}
        plan = engine.plan_agent("a", {"SPY": 1.0}, ledger, {"SPY": 500.0}, cfg)
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["side"], "buy")
        self.assertEqual(plan[0]["qty"], 30)

    def test_plan_sells_when_target_is_flat(self) -> None:
        tmp = tempfile.mkdtemp()
        ledger = Ledger(os.path.join(tmp, "ledger.json"), 25000.0, ["a"])
        ledger.apply_fill("a", "GLD", "buy", 10, 300.0, "f1")
        plan = engine.plan_agent("a", {}, ledger, {"GLD": 300.0}, {"notional_per_agent": 25000})
        self.assertEqual(plan[0]["side"], "sell")
        self.assertEqual(plan[0]["qty"], 10)

    def test_negative_weight_sizes_a_short(self) -> None:
        # an "avoid" verdict has to become a position: -0.5 of 25k at 130.38 = 95 shares
        self.assertEqual(engine.desired_qty(-0.5, 25000, 130.38), -95)
        self.assertEqual(engine.desired_qty(-1.0, 25000, 100.0), -250)
        tmp = tempfile.mkdtemp()
        ledger = Ledger(os.path.join(tmp, "ledger.json"), 25000.0, ["a"])
        plan = engine.plan_agent("a", {"TWST": -0.5}, ledger, {"TWST": 130.38}, {"notional_per_agent": 25000})
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["side"], "sell")
        self.assertEqual(plan[0]["qty"], 95)
        # and the ledger books it as a negative position with the proceeds in cash
        ledger.apply_fill("a", "TWST", "sell", 95, 130.38, "f1")
        self.assertEqual(ledger.position("a", "TWST"), -95)
        self.assertAlmostEqual(ledger.equity("a", {"TWST": 130.38}), 25000.0, places=2)

    def test_plan_does_not_cross_long_to_short_in_one_order(self) -> None:
        tmp = tempfile.mkdtemp()
        ledger = Ledger(os.path.join(tmp, "ledger.json"), 25000.0, ["a"])
        ledger.apply_fill("a", "TWST", "buy", 10, 100.0, "f1")
        plan = engine.plan_agent("a", {"TWST": -0.2}, ledger, {"TWST": 100.0}, {"notional_per_agent": 25000})
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["side"], "sell")
        self.assertEqual(plan[0]["qty"], 10)  # flat only; the next cycle opens the short


class HoldSemanticsTests(unittest.TestCase):
    def test_buy_hold_returns_none_on_rebalance(self) -> None:
        tmp = tempfile.mkdtemp()
        ledger = Ledger(os.path.join(tmp, "ledger.json"), 25000.0, ["buy-hold"])
        ledger.apply_fill("buy-hold", "SPY", "buy", 34, 727.18, "f1")
        cfg = {"agents": {"buy-hold": {"kind": "buy_hold", "symbol": "SPY"}}, "notional_per_agent": 25000}
        self.assertIsNone(engine.targets_for("buy-hold", cfg, None, ledger, tmp, "rebalance"))

    def test_study_book_opens_once_and_holds(self) -> None:
        cfg = {
            "universe": ["SPY"],
            "notional_per_agent": 25000,
            "agents": {"s": {"kind": "study", "weights": {"TWST": -0.5, "AAA": 0.5}, "symbols": ["TWST", "AAA"]}},
        }
        self.assertEqual(strategies.study_targets(cfg, "s", "init"), {"TWST": -0.5, "AAA": 0.5})
        self.assertIsNone(strategies.study_targets(cfg, "s", "rebalance"))

    def test_study_book_rejects_gross_over_one_and_foreign_symbols(self) -> None:
        base = {"universe": ["SPY"], "notional_per_agent": 25000}
        heavy = {"agents": {"s": {"kind": "study", "weights": {"TWST": -0.7, "AAA": 0.7}, "symbols": ["TWST", "AAA"]}}}
        with self.assertRaises(strategies.StrategyError):
            strategies.study_targets({**base, **heavy}, "s", "init")
        foreign = {"agents": {"s": {"kind": "study", "weights": {"TWST": -0.5}, "symbols": ["AAA"]}}}
        with self.assertRaises(strategies.StrategyError):
            strategies.study_targets({**base, **foreign}, "s", "init")


class ValidationTests(unittest.TestCase):
    def test_rejects_weights_outside_rules(self) -> None:
        universe = ["SPY", "GLD"]
        for bad in (
            {"weights": {"TSLA": 0.1}},
            {"weights": {"SPY": 0.6}},
            {"weights": {"SPY": -0.1}},
            {"weights": {"SPY": 0.7, "GLD": 0.7}},
            {"weights": {}},
        ):
            with self.assertRaises(strategies.StrategyError):
                strategies.validate_weights(bad, universe, 0.35)

    def test_accepts_and_drops_zero_weights(self) -> None:
        out = strategies.validate_weights({"weights": {"SPY": 0.2, "GLD": 0.0}}, ["SPY", "GLD"], 0.35)
        self.assertEqual(out, {"SPY": 0.2})


class ScoreTests(unittest.TestCase):
    def test_metrics_on_a_known_path(self) -> None:
        m = engine.metrics([25000.0, 25250.0, 24750.0], traded_notional=5000.0)
        self.assertAlmostEqual(m["total_return"], -0.01, places=6)
        self.assertAlmostEqual(m["max_drawdown"], 24750.0 / 25250.0 - 1.0, places=6)
        self.assertEqual(m["days"], 2)
        self.assertAlmostEqual(m["hit_rate"], 0.5)

    def test_short_series_has_no_statistics(self) -> None:
        m = engine.metrics([25000.0], 0.0)
        self.assertEqual(m["days"], 1)
        self.assertEqual(m["total_return"], 0.0)


if __name__ == "__main__":
    unittest.main()
