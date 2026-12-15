"""Checks on the 3-1-2 detector, the barrier and the published record.

Run from the review folder:  python -m pytest tests -q
The module under test is code/strat.py, a verbatim copy of marketview-research.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "code"))

import strat  # noqa: E402


class Spec:
    """Minimal stand-in for the desk's StratStructureSpec."""

    def __init__(self, costs_bps: float = 2.0, stop_mode: str = "range",
                 max_hold: int = 20, anchor_bars: int = 20) -> None:
        self.costs_bps = costs_bps
        self.stop_mode = stop_mode
        self.max_hold = max_hold
        self.anchor_bars = anchor_bars


def walk(n: int = 420, seed: int = 11, vol: float = 0.011) -> pd.DataFrame:
    """A seeded random-walk OHLCV frame on business days."""
    rng = np.random.default_rng(seed)
    close = 400 * np.exp(np.cumsum(rng.normal(0, vol, n)))
    open_ = np.concatenate([[close[0]], close[:-1]])
    span = np.abs(rng.normal(0, vol * 0.6, n)) * close
    high = np.maximum(open_, close) + span * 0.6
    low = np.minimum(open_, close) - span * 0.6
    volume = rng.integers(2_000_000, 12_000_000, n).astype(float)
    index = pd.bdate_range("2019-01-01", periods=n)
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close,
                         "volume": volume}, index=index)


def test_rejects_degenerate_parameters():
    bars = walk()
    with pytest.raises(ValueError):
        strat.find_structure(bars, anchor_bars=2)
    with pytest.raises(ValueError):
        strat.find_structure(bars.iloc[:15], anchor_bars=20)


def test_no_look_ahead_entry():
    """A break is read on a close and filled at the next bar's open, never earlier."""
    bars = walk()
    found = strat.find_structure(bars, anchor_bars=20)
    assert found["events"], "the synthetic tape should produce breaks"
    o = bars["open"].to_numpy(float)
    for e in found["events"]:
        assert e["entry_bar"] == e["bar"] + 1
        assert e["entry"] == pytest.approx(o[e["entry_bar"]])


def test_first_one_sits_inside_the_three():
    """The 1's high is a local high under the range top; its low a local low above the bottom."""
    bars = walk()
    h, l = bars["high"].to_numpy(float), bars["low"].to_numpy(float)
    for e in strat.find_structure(bars, anchor_bars=20)["events"]:
        assert e["one_lo"] > e["b3_lo"] and e["one_hi"] < e["b3_hi"]
        jh, jl = e["one_hi_bar"], e["one_lo_bar"]
        assert h[jh] > h[jh - 1] and h[jh] > h[jh + 1]
        assert l[jl] < l[jl - 1] and l[jl] < l[jl + 1]


def test_break_side_and_target_agree():
    """A 2U targets the top of the range and stops at the bottom; a 2D the reverse."""
    bars = walk()
    for e in strat.find_structure(bars, anchor_bars=20)["events"]:
        if e["side"] == 1:
            assert e["target"] == e["b3_hi"] and e["stop"] == e["b3_lo"]
        else:
            assert e["target"] == e["b3_lo"] and e["stop"] == e["b3_hi"]


def test_two_sides_in_one_bar_resolved_by_close():
    """The ambiguous bar follows the script's rule: the close picks the standing break."""
    bars = walk()
    for e in strat.find_structure(bars, anchor_bars=20)["events"]:
        h, l, c = bars["high"].iat[e["bar"]], bars["low"].iat[e["bar"]], bars["close"].iat[e["bar"]]
        if h >= e["one_hi"] and l <= e["one_lo"]:
            if c > e["one_hi"]:
                assert e["side"] == 1
            elif c < e["one_lo"]:
                assert e["side"] == -1


def test_costs_are_charged_per_round_trip():
    bars = walk()
    events = strat.find_structure(bars, anchor_bars=20)["events"]
    free = strat.evaluate(bars, events, Spec(costs_bps=0.0))
    paid = strat.evaluate(bars, events, Spec(costs_bps=2.0))
    assert len(free) == len(paid)
    for f, p in zip(free.itertuples(), paid.itertuples()):
        expected = (f.r_gross - 2 * 0.0002 * f.entry / f.risk)
        assert p.r_net == pytest.approx(expected, abs=1e-12)
        assert p.r_net < f.r_gross


def test_stop_first_when_a_bar_touches_both():
    """OHLC cannot order the two touches, so the pessimistic reading is the one taken."""
    index = pd.bdate_range("2020-01-01", periods=6)
    bars = pd.DataFrame({"open": [100, 100, 100, 100, 100, 100],
                         "high": [100, 100, 100, 112, 100, 100],
                         "low": [100, 100, 100, 98, 100, 100],
                         "close": [100, 100, 100, 105, 105, 105]}, index=index)
    event = {"bar": 1, "date": str(index[1].date()), "side": 1, "entry": 100.0,
             "entry_bar": 2, "stop": 99.0, "target": 111.0, "one_hi": 101.0,
             "one_lo": 99.0, "b3hi": 111.0, "b3lo": 99.0, "rel_volume": 1.0}
    row = strat.evaluate(bars, [event], Spec(costs_bps=0.0)).iloc[0]
    assert row["outcome"] == "stop" and row["exit"] == 99.0
    assert row["r_gross"] == pytest.approx(-1.0)


def test_inverted_geometry_is_not_a_two_box():
    """A gap that puts the entry beyond its own target leaves no measurable risk."""
    bars = walk()
    event = {"bar": 1, "date": "2019-01-02", "side": 1, "entry": 200.0,
             "entry_bar": 2, "stop": 190.0, "target": 195.0, "one_hi": 195.0,
             "one_lo": 190.0, "b3hi": 195.0, "b3lo": 190.0, "rel_volume": 1.0}
    assert strat.evaluate(bars, [event], Spec()).empty


def test_book_holds_one_position_at_a_time():
    bars = walk()
    events = strat.find_structure(bars, anchor_bars=20)["events"]
    frame = strat.evaluate(bars, events, Spec(costs_bps=2.0))
    series, trades = strat.book(frame, bars, costs_bps=2.0)
    assert len(series) == len(bars)
    if len(trades) > 1:
        ordered = trades.sort_values("entry_bar")
        assert (ordered["entry_bar"].to_numpy()[1:]
                > ordered["exit_bar"].to_numpy()[:-1]).all()


def test_published_record_recomputes():
    """The headline in record.json must come back from the per-event R it publishes."""
    record = json.loads((HERE / "record.json").read_text())
    r = np.asarray(record["evidence"]["r_net"], dtype=float)
    head = record["results"]["headline"]
    assert len(r) == head["n"] == 121
    assert r.mean() == pytest.approx(head["value"], abs=5e-4)
    lo, hi = head["ci"]
    assert lo < r.mean() < hi
    assert lo < 0 <= hi or lo <= 0 < hi, "an interval covering zero cannot support a claim"
    assert record["verdict"] == "inconclusive"
    assert record["evidence"]["costs_bps"] == 2.0
    counts = pd.Series(record["evidence"]["outcomes"]).value_counts()
    target = counts.get("target", 0) / len(r)
    barriers = next(t for t in record["results"]["tables"] if t["name"] == "barriers")
    both = next(row for row in barriers["rows"] if row["side"] == "both")
    assert target == pytest.approx(both["target_share"], abs=5e-3)
    assert both["breakeven_p"] > both["target_share"]