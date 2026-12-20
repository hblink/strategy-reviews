#!/usr/bin/env python3
"""Count what the port actually flagged, from the runner's own plot dump.

No reimplementation here: every number comes from runs.json, which the engine
wrote. The trade-plan replay is a separate script because it is a different
claim (the page's profit factors belong to the plan, not to the signals).
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent


def series(plot: dict) -> list[float]:
    return [float(p["value"]) for p in plot["points"]]


def main(runs_path: str = None) -> None:
    runs_path = Path(runs_path or STUDY / "runs.json")
    if runs_path.exists():
        d = json.loads(runs_path.read_text())
    else:  # the archive ships runs.json.gz; same content, one ninth the size
        import gzip
        d = json.loads(gzip.decompress(Path(str(runs_path) + ".gz").read_bytes()))
    rows = []
    for run in d["runs"]:
        plots = {p["title"]: p for p in run["plots"]}
        bars = json.loads((STUDY / run["dataset"]["file"]).read_text())["bars"]
        vol = [b.get("volume") or 0 for b in bars]
        n = len(bars)

        def count(title):
            s = series(plots[title]) if title in plots else []
            return sum(1 for v in s if v > 0)

        div_buy = count("Bull divergence")
        div_sell = count("Bear divergence")
        th_up = count("Thrust up")
        th_dn = count("Thrust down")
        scores_div = [v for v in series(plots.get("scoreDiv", {"points": []})) if v > 0]
        scores_th = [v for v in series(plots.get("scoreTh", {"points": []})) if v > 0]
        deltas = series(plots["delta"]) if "delta" in plots else []
        zs = series(plots["z"]) if "z" in plots else []

        rows.append({
            "symbol": run["dataset"]["symbol"],
            "timeframe": run["dataset"]["timeframe"],
            "bars": n,
            "first": run.get("firstBar"), "last": run.get("lastBar"),
            "zero_volume_bars": sum(1 for v in vol if v == 0),
            "zero_volume_share_pct": round(100 * sum(1 for v in vol if v == 0) / n, 1),
            "nonzero_delta_bars": sum(1 for v in deltas if v != 0),
            "div_buy": div_buy, "div_sell": div_sell,
            "thrust_up": th_up, "thrust_down": th_dn,
            "signals": div_buy + div_sell + th_up + th_dn,
            "score_div_mean": round(statistics.mean(scores_div), 1) if scores_div else None,
            "score_th_mean": round(statistics.mean(scores_th), 1) if scores_th else None,
            "abs_z_ge_2_5_bars": sum(1 for v in zs if abs(v) >= 2.5),
            "abs_z_ge_2_5_share_pct": round(100 * sum(1 for v in zs if abs(v) >= 2.5) / n, 1),
        })

    out = STUDY / "record-signals.json"
    out.write_text(json.dumps({"generatedAt": d.get("generatedAt"), "rows": rows}, indent=1))

    print(f"{'symbol':8s} {'bars':>6s} {'vol0%':>6s} {'d!=0':>6s} "
          f"{'divB':>5s} {'divS':>5s} {'thU':>4s} {'thD':>4s} {'scores':>12s} {'|z|>=2.5':>9s}")
    for r in rows:
        sc = f"{r['score_div_mean']}/{r['score_th_mean']}"
        print(f"{r['symbol']:8s} {r['bars']:6d} {r['zero_volume_share_pct']:6.1f} "
              f"{r['nonzero_delta_bars']:6d} {r['div_buy']:5d} {r['div_sell']:5d} "
              f"{r['thrust_up']:4d} {r['thrust_down']:4d} {sc:>12s} "
              f"{r['abs_z_ge_2_5_share_pct']:8.1f}%")
    print(f"wrote {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
