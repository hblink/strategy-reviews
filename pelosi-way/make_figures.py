"""Three figures for the paper, all drawn from record.json and the price files."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BG, INK, MUTED, RUST, TEAL, GOLD = "#faf8f5", "#1c1a17", "#6b655c", "#a8402c", "#0d6b5c", "#8a6a1f"
plt.rcParams.update(
    {
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "axes.edgecolor": "#c9c2b6",
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def lag_figure(rec: dict) -> None:
    ev = pd.read_csv(HERE / "events.csv")
    lag = ev["lag_days"].dropna()
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=200)
    ax.hist(lag.clip(upper=90), bins=np.arange(0, 92, 3), color=TEAL, alpha=0.75, edgecolor=BG, linewidth=0.8)
    ax.axvline(45, color=RUST, lw=1.4, ls="--")
    ax.text(46.5, ax.get_ylim()[1] * 0.9, "STOCK Act limit: 45 days", color=RUST, fontsize=9)
    ax.axvline(lag.median(), color=INK, lw=1.2)
    ax.text(lag.median() + 1, ax.get_ylim()[1] * 0.72, f"median {lag.median():.0f} days", color=INK, fontsize=9)
    ax.set_xlabel("calendar days from transaction to disclosure (clipped at 90)")
    ax.set_ylabel("transactions")
    ax.set_title("The trade is public a month after it happens", loc="left", fontsize=12)
    fig.text(
        0.01,
        0.01,
        f"{rec['sample']['transactions']} transactions in {rec['sample']['filings']} filings, 2014-2026; "
        f"{rec['disclosure_lag_days']['share_over_45_days'] * 100:.1f}% filed late.",
        color=MUTED,
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(HERE / "pelosi-lag.png")
    plt.close(fig)


def excess_figure(rec: dict) -> None:
    rows = []

    def add(label, d, group):
        if d.get("n", 0):
            rows.append((label, d["mean"] * 100, d["ci95"][0] * 100, d["ci95"][1] * 100, d["n"], group))

    p = rec["private_period"]
    add("private period vs SPY", p["excess_vs_spy"], "private")
    add("private period vs QQQ", p["excess_vs_qqq"], "private")
    for h in (21, 63, 126):
        c = rec["copyable_period"][f"{h}_sessions"]
        add(f"after disclosure, {h} sessions vs SPY", c["excess_vs_spy"], "copy")
        add(f"after disclosure, {h} sessions vs QQQ", c["excess_vs_qqq"], "copy")
    add("buys, 126 sessions vs SPY", rec["by_side"]["P_126"]["excess_vs_spy"], "side")
    add("sells, 126 sessions vs SPY", rec["by_side"]["S_126"]["excess_vs_spy"], "side")

    colors = {"private": GOLD, "copy": TEAL, "side": RUST}
    fig, ax = plt.subplots(figsize=(9.4, 5.4), dpi=200)
    for i, (label, mean, lo, hi, n, group) in enumerate(rows):
        y = len(rows) - i
        ax.plot([lo, hi], [y, y], color=colors[group], lw=2, alpha=0.55, solid_capstyle="butt")
        ax.plot([mean], [y], "o", color=colors[group], ms=7)
        ax.text(hi + 0.6, y, f"{mean:+.1f}%  (n={n})", va="center", fontsize=8.5, color=MUTED)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(1, len(rows) + 1))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8.5)
    ax.set_xlabel("mean excess return over the benchmark, per trade (95% cluster-bootstrap interval)")
    ax.set_xlim(-6, 22)
    ax.set_title("What she earned before disclosure is not what a copier earned after it", loc="left", fontsize=12)
    fig.text(
        0.01,
        0.01,
        "Entry at the close of the filing date, exit N sessions later; intervals resample filings, not trades.",
        color=MUTED,
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(HERE / "pelosi-excess.png")
    plt.close(fig)


def etf_figure(rec: dict) -> None:
    series = {}
    for sym in ("NANC", "KRUZ", "SPY", "QQQ"):
        d = pd.read_csv(HERE / "prices" / f"{sym}.csv")
        d["date"] = pd.to_datetime(d["date"])
        s = d.set_index("date")["close"].astype(float).sort_index()
        s = s[s.index >= "2023-02-07"]
        series[sym] = s / s.iloc[0]
    fig, ax = plt.subplots(figsize=(9.4, 5), dpi=200)
    styles = {"NANC": (TEAL, 2.0), "KRUZ": (RUST, 1.6), "SPY": (MUTED, 1.4), "QQQ": (GOLD, 1.4)}
    for sym, s in series.items():
        c, lw = styles[sym]
        ax.plot(s.index, s.values, color=c, lw=lw, label=f"{sym}  {rec['copy_etfs'][sym]['cagr'] * 100:.1f}%/yr")
    ax.axhline(1, color="#c9c2b6", lw=0.8)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_ylabel("growth of $1")
    ax.set_title("The copy-Pelosi ETF delivered the market, with more risk", loc="left", fontsize=12)
    n, sp = rec["copy_etfs"]["NANC"], rec["copy_etfs"]["SPY"]
    fig.text(
        0.01,
        0.01,
        f"NANC: {n['ann_vol'] * 100:.0f}% volatility against SPY's {sp['ann_vol'] * 100:.0f}%, "
        f"Sharpe {n['sharpe_rf0']:.2f} against {sp['sharpe_rf0']:.2f}, beta {n['beta_to_spy']:.2f}. "
        "Since 2023-02-07.",
        color=MUTED,
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(HERE / "pelosi-etfs.png")
    plt.close(fig)


def main() -> None:
    rec = json.loads((HERE / "record.json").read_text())
    lag_figure(rec)
    excess_figure(rec)
    etf_figure(rec)
    print("wrote pelosi-lag.png, pelosi-excess.png, pelosi-etfs.png")


if __name__ == "__main__":
    main()
