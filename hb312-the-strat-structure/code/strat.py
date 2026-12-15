"""The 3-1-2 structure of The Strat, automated, and the barrier that decides it.

The published script this module models ("Hardwaybets 3-1-2 The Strat Structure")
draws a range the trader types by hand, finds the first swing high and first swing
low inside it (the 1), marks each break of that inside range (the 2), and prints the
risk-reward arithmetic from the break to the range edge. It states, correctly, that
those numbers are distances and not probabilities, and it does not pick the range.

To measure the thing the script declines to claim, two things have to be fixed that
the script leaves to the trader:

* **The range.** The anchor here is the trailing ``anchor_bars`` high-low range that
  ends one bar before the swing search starts. It is a reconstruction of "the range
  you marked", not the author's choice, and the record prices two other lengths.
* **The clock.** A break is read on a close and the position is opened at the next
  open. Nothing is filled at a price the bar had not already printed.

Everything else follows the source file: the swing test uses one candle on each side,
a swing taken out before both are found is dropped, the first break of the 1 stands,
the far edge of the 2 box is the range edge, and a break of the range retires the
structure and re-anchors it.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _arrays(bars: pd.DataFrame) -> tuple[np.ndarray, ...]:
    return (bars["open"].to_numpy(dtype=float), bars["high"].to_numpy(dtype=float),
            bars["low"].to_numpy(dtype=float), bars["close"].to_numpy(dtype=float))


def _rel_volume(vol, i: int, window: int = 20) -> float:
    """Volume on the signal bar against the median of the twenty bars before it."""
    if vol is None or i < window:
        return float("nan")
    base = np.median(vol[i - window:i])
    return float(vol[i] / base) if base > 0 else float("nan")


def _event(events: list[dict[str, Any]], dates, o, i: int, side: int, one_hi: float,
           one_lo: float, one_hi_bar: int, one_lo_bar: int, b3hi: float, b3lo: float,
           anchor_start: int | None, anchor_end: int | None,
           vol=None) -> dict[str, Any]:
    """One break of the 1, priced at the next bar's open (no same-bar fill)."""
    return {
        "bar": i, "date": dates[i], "entry_bar": i + 1, "entry_date": dates[i + 1],
        "entry": float(o[i + 1]), "side": side,
        "one_hi": float(one_hi), "one_lo": float(one_lo),
        "one_hi_bar": one_hi_bar, "one_lo_bar": one_lo_bar,
        "b3_hi": float(b3hi), "b3_lo": float(b3lo),
        "anchor_start": anchor_start, "anchor_end": anchor_end,
        "target": float(b3hi if side == 1 else b3lo),
        "stop": float(b3lo if side == 1 else b3hi),
        "rel_volume": _rel_volume(vol, i),
    }


def find_structure(bars: pd.DataFrame, anchor_bars: int = 20, break_bps: float = 0.0,
                   widen: bool = True) -> dict[str, Any]:
    """Walk the cycle and return every break of the 1, with its levels.

    Bars are daily or finer, indexed by timestamp, one row per bar. The result holds
    the event list (each event is a 2U or 2D), the anchor and the 1 that were in
    force when it printed, and counters for the structures that formed and retired.
    """
    if anchor_bars < 3:
        raise ValueError("anchor_bars must leave a range to measure")
    if len(bars) < anchor_bars + 10:
        raise ValueError(f"need at least {anchor_bars + 10} bars, got {len(bars)}")
    o, h, l, c = _arrays(bars)
    vol = bars["volume"].to_numpy(dtype=float) if "volume" in bars.columns else None
    n = len(bars)
    dates = bars.index

    events: list[dict[str, Any]] = []
    anchor_start: int | None = None
    anchor_end: int | None = None
    b3hi = b3lo = float("nan")
    phase = 0                     # 0 = looking for the 1, 1 = the 1 is boxed
    swings_found = 0
    one_hi = one_lo = float("nan")
    one_hi_bar = one_lo_bar = -1
    ev_dir = 0
    s_hi = s_lo = float("nan")
    s_hi_bar = s_lo_bar = -1
    run_hi = run_lo = float("nan")
    run_hi_bar = run_lo_bar = -1
    structures = 0
    retired = 0
    expansions = 0

    start = anchor_bars + 1
    i = start
    while i < n - 1:
        # A structure is anchored on the range that ends one bar before the swing
        # search begins, so the 1 can only print to the right of the 3 (v3.0 rule).
        if anchor_start is None:
            anchor_end = i - 2
            anchor_start = anchor_end - anchor_bars + 1
            if anchor_start < 0:
                i += 1
                continue
            b3hi = float(np.max(h[anchor_start:anchor_end + 1]))
            b3lo = float(np.min(l[anchor_start:anchor_end + 1]))
            phase = 0
            ev_dir = 0
            s_hi = s_lo = float("nan")
            run_hi = run_lo = float("nan")
            structures += 1
            phase_prev = 0
        else:
            phase_prev = phase

        # 1. A side of the range is taken out on this bar. While the 1 is boxed that
        #    break is also a break of the 1 (the source file's `or upRes` / `or dnRes`),
        #    so it is recorded before the structure retires.
        up_res = h[i] > b3hi
        dn_res = l[i] < b3lo
        if up_res or dn_res:
            if phase == 1:
                retired += 1
            anchor_start = None
            phase = 0
            if phase_prev == 1 and (up_res or dn_res):
                e_dir = 1 if up_res and not dn_res else (-1 if dn_res and not up_res
                                                        else (1 if c[i] > one_hi else -1))
                if e_dir != 0:
                    events.append(_event(events, dates, o, i, e_dir, one_hi, one_lo,
                                         one_hi_bar, one_lo_bar, b3hi, b3lo,
                                         anchor_start, anchor_end, vol))
                    ev_dir = e_dir
            i += 1
            continue

        # 2. A break of the 1 that already existed (a 1 boxed on this bar is read
        #    from the next bar on, as in the source file's processing order).
        if phase_prev == 1:
            edge = break_bps / 1e4
            brk_up = h[i] >= one_hi * (1 + edge)
            brk_dn = l[i] <= one_lo * (1 - edge)
            new_dir = 0
            if ev_dir == 0:
                if brk_up and brk_dn:
                    # One bar broke both sides: its close decides, as in the script.
                    new_dir = 1 if c[i] > one_hi else (-1 if c[i] < one_lo else 0)
                elif brk_up:
                    new_dir = 1
                elif brk_dn:
                    new_dir = -1
            else:
                # Turned back: the other side of the 1 broke first, that one stands.
                if ev_dir == 1 and not brk_up and brk_dn:
                    new_dir = -1
                elif ev_dir == -1 and not brk_dn and brk_up:
                    new_dir = 1
            if new_dir != 0:
                ev_dir = new_dir
                events.append(_event(events, dates, o, i, new_dir, one_hi, one_lo,
                                     one_hi_bar, one_lo_bar, b3hi, b3lo,
                                     anchor_start, anchor_end, vol))


        # 3. The 1 expands: both sides taken out past the break, each one turned.
        if phase == 1 and widen and ev_dir != 0:
            edge = break_bps / 1e4
            if h[i] >= one_hi * (1 + edge) and (np.isnan(run_hi) or h[i] > run_hi):
                run_hi, run_hi_bar = float(h[i]), i
            if l[i] <= one_lo * (1 - edge) and (np.isnan(run_lo) or l[i] < run_lo):
                run_lo, run_lo_bar = float(l[i]), i
            if (not np.isnan(run_hi) and not np.isnan(run_lo)
                    and run_hi_bar < i and run_lo_bar < i):
                one_hi, one_hi_bar = run_hi, run_hi_bar
                one_lo, one_lo_bar = run_lo, run_lo_bar
                run_hi = run_lo = float("nan")
                ev_dir = 0
                expansions += 1

        # 4. Look for the 1: first swing high and first swing low inside the range.
        if phase == 0:
            if not np.isnan(s_hi) and h[i] > s_hi:
                s_hi = float("nan")
            if not np.isnan(s_lo) and l[i] < s_lo:
                s_lo = float("nan")
            j = i - 1
            # The 1 is only searched to the right of the 3 (the source file's v3.0
            # rule): the swing candle has to sit after the last bar of the range.
            if j >= anchor_end + 1:
                if (np.isnan(s_hi) and h[j] > h[j - 1] and h[j] > h[i] and h[j] < b3hi):
                    s_hi, s_hi_bar = float(h[j]), j
                if (np.isnan(s_lo) and l[j] < l[j - 1] and l[j] < l[i] and l[j] > b3lo):
                    s_lo, s_lo_bar = float(l[j]), j
            if not np.isnan(s_hi) and not np.isnan(s_lo):
                one_hi, one_lo = s_hi, s_lo
                one_hi_bar, one_lo_bar = s_hi_bar, s_lo_bar
                phase = 1
                swings_found += 1
                run_hi = run_lo = float("nan")

        i += 1

    return {"events": events, "structures": structures, "retired": retired,
            "expansions": expansions, "ones": swings_found,
            "anchor_bars": anchor_bars, "break_bps": break_bps,
            "first_anchor": int(start)}


def evaluate(bars: pd.DataFrame, events: list[dict[str, Any]], spec: Any) -> pd.DataFrame:
    """Resolve each break against its own barriers, then charge the round trip.

    The barrier is the 2 box: the range edge as the target, the other side of the
    range (or of the 1) as the stop. A bar that touches both is read as the stop,
    because the intrabar order is not observable from OHLC and the optimistic reading
    is the one that flatters the rule.
    """
    o, h, l, c = _arrays(bars)
    n = len(bars)
    cost = float(getattr(spec, "costs_bps", 0.0)) / 1e4
    max_hold = int(getattr(spec, "max_hold", 20))
    stop_mode = getattr(spec, "stop_mode", "range")
    rows = []
    for e in events:
        entry = e["entry"]
        side = e["side"]
        stop = e["stop"] if stop_mode == "range" else (
            e["one_lo"] if side == 1 else e["one_hi"])
        target = e["target"]
        risk = (entry - stop) * side
        reward = (target - entry) * side
        if risk <= 0 or reward <= 0:
            continue                      # geometry inverted by a gap: not a 2 box
        exit_bar, exit_price, outcome = None, None, "open"
        last = min(e["entry_bar"] + max_hold - 1, n - 1)
        for k in range(e["entry_bar"], last + 1):
            if k == e["entry_bar"]:
                # A gap through the stop fills at the open; through the target at the open.
                gap_up = (o[k] - target) * side
                gap_dn = (o[k] - stop) * side
                if gap_dn <= 0:
                    exit_bar, exit_price, outcome = k, float(o[k]), "stop"
                    break
                if gap_up >= 0:
                    exit_bar, exit_price, outcome = k, float(o[k]), "target"
                    break
            hit_stop = (l[k] <= stop) if side == 1 else (h[k] >= stop)
            hit_target = (h[k] >= target) if side == 1 else (l[k] <= target)
            if hit_stop:
                exit_bar, exit_price, outcome = k, float(stop), "stop"
                break
            if hit_target:
                exit_bar, exit_price, outcome = k, float(target), "target"
                break
        if exit_bar is None:
            exit_bar = last
            exit_price = float(c[last])
            outcome = "timeout"
        gross = (exit_price - entry) * side / entry
        net = gross - 2 * cost
        rows.append({
            "bar": e["bar"], "date": e["date"], "side": side, "entry": entry,
            "entry_bar": e["entry_bar"], "stop": stop, "target": target,
            "risk": risk, "reward": reward, "outcome": outcome,
            "exit_bar": exit_bar, "exit": exit_price, "bars_held": exit_bar - e["entry_bar"] + 1,
            "gross": gross, "net": net,
            "r_gross": float((exit_price - entry) * side / risk),
            "r_net": float(((exit_price - entry) * side - 2 * cost * entry) / risk),
            "rel_volume": e.get("rel_volume", float("nan")),
            "breakeven_p": float(risk / (risk + reward)),
            "breakeven_p_net": float((risk + cost * entry) / ((risk + cost * entry) + (reward - cost * entry))),
        })
    return pd.DataFrame(rows)


def book(frame: pd.DataFrame, bars: pd.DataFrame,
         costs_bps: float = 0.0) -> tuple[pd.Series, pd.DataFrame]:
    """One position at a time, marked to market daily: the path a trader could hold.

    Overlapping breaks inside one range are real signals, but a single book cannot
    hold two of them with the same capital, so an event whose entry bar falls inside
    an open trade is skipped. The series returned is daily, on the bars' own index,
    so its Sharpe is comparable with buy-and-hold on the identical days rather than
    being annualised over a per-trade series that only covers a fraction of the tape.
    """
    o, h, l, c = _arrays(bars)
    n = len(bars)
    daily = np.zeros(n, dtype=float)
    cost = float(costs_bps) / 1e4
    taken: list[dict[str, Any]] = []
    last_exit = -1
    for row in frame.sort_values("entry_bar").itertuples():
        if row.entry_bar <= last_exit:
            continue
        e, x, side = int(row.entry_bar), int(row.exit_bar), int(row.side)
        if e < 1 or x >= n:
            continue
        if x == e:
            daily[e] += side * (row.exit / o[e] - 1)
        else:
            daily[e] += side * (c[e] / o[e] - 1)
            for t in range(e + 1, x):
                daily[t] += side * (c[t] / c[t - 1] - 1)
            daily[x] += side * (row.exit / c[x - 1] - 1)
        daily[x] -= 2 * cost
        taken.append({"entry_bar": e, "exit_bar": x, "net": row.net, "side": side,
                      "outcome": row.outcome, "date": row.date})
        last_exit = x
    series = pd.Series(daily, index=bars.index, dtype=float)
    return series, pd.DataFrame(taken)
