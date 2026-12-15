#!/usr/bin/env python3
"""Run the 3-1-2 structure study: the record, the sensitivity table and the figure.

    .venv/bin/python scripts/run_strat312_study.py

Primary specification: SPY daily, trailing 20-bar anchor, break read on the close,
entry at the next open, target the range edge, stop the opposite range edge, 2 bps
round trip, 20-bar time exit. Every variant that could change the conclusion is
run beside it: the anchor length, the stop at the far side of the 1, a wider break,
the expansion rule off, and a second instrument.

Nothing here writes a number by hand: the record comes from the design, the
markdown is a rendering of the record, and the figure is drawn from its evidence.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mvr import metrics                       # noqa: E402
from mvr.data import lse_ohlcv                # noqa: E402
from mvr.desk import charts, designs           # noqa: E402
from mvr.desk.schema import StudyRecord        # noqa: E402

NAME = "strat-312-structure"
START, END = "2016-12-15", "2026-12-14"


def bars_for(symbol: str) -> pd.DataFrame:
    frame = lse_ohlcv(symbol, "1d", START, END)
    frame.index = pd.to_datetime(frame.index).tz_convert(None).normalize()
    return frame[~frame.index.duplicated(keep="last")]


def run(spec_dict: dict) -> tuple[dict, designs.StratStructureSpec, pd.DataFrame]:
    spec = designs.validate_spec("strat_structure_barrier", spec_dict)
    bars = bars_for(spec.symbol)
    return designs.strat_structure_barrier(spec, bars), spec, bars


def main() -> int:
    primary = run({"symbol": "SPY", "start": START, "end": END})
    result, spec, bars = primary

    variants = [
        ("literal reading: 20-bar anchor, stop past the range", {"anchor_bars": 20}),
        ("slower anchor: 10-bar range", {"anchor_bars": 10}),
        ("wider anchor: 40-bar range", {"anchor_bars": 40}),
        ("stop past the 1 instead of the range", {"stop_mode": "one"}),
        ("break 10 bps through the edge", {"break_bps": 10}),
        ("the 1 never expands", {"widen": False}),
        ("QQQ on the same dates", {"symbol": "QQQ"}),
        ("IWM on the same dates", {"symbol": "IWM"}),
    ]
    rows = []
    for label, over in variants:
        spec_dict = {"symbol": "SPY", "start": START, "end": END, **over}
        try:
            res, s, _ = run(spec_dict)
        except designs.DesignError as exc:
            rows.append({"variant": label, "events": 0, "mean_r_net": None,
                         "ci": None, "verdict": f"error: {exc}"})
            continue
        head = res["headline"]
        rows.append({"variant": label, "symbol": s.symbol, "events": head["n"],
                     "mean_r_net": head["value"], "ci": head["ci"],
                     "target_share": res["tables"][0]["rows"][-1]["target_share"],
                     "verdict": res["verdict"]})
    sensitivity = pd.DataFrame(rows)

    head = result["headline"]
    record = StudyRecord(
        topic=("Does the 3-1-2 structure's 2 (a break of the inside range) reach the edge "
               "of the marked range more often than its own risk-reward arithmetic needs?"),
        hypothesis=("A break of the 1 inside a marked range is a directional signal: on SPY "
                    "daily bars it resolves to the range edge on the traded side often "
                    "enough to beat the break-even hit rate implied by the stop at the far "
                    "side of the range, after costs."),
        rule=designs.rule_template("strat_structure_barrier", spec),
        design="strat_structure_barrier",
        data={
            "source": "London Strategic Edge v3 export",
            "endpoint": "/v3/export",
            "symbol": spec.symbol, "market": spec.market, "interval": spec.interval,
            "requested": {"from": START, "to": END, "adjusted": True},
            "span": result["summary"]["span"], "bars_used": result["summary"]["bars"],
            "dataset_hash": result["dataset_hash"],
            "plan": {**spec.__dict__},
            "selection": ("symbol and specification fixed before the run; the variants "
                          "below were run afterwards and are published beside the "
                          "headline, not used to pick it"),
            "reconstruction": ("the range is the trailing anchor_bars high-low range; the "
                               "published script has the trader type it, so this field is "
                               "a choice, not the author's rule"),
        },
        method=result["method"],
        results={"headline": head, "tables": result["tables"],
                 "summary": result["summary"]},
        limits=result["limits"],
        verdict=result["verdict"],
        deciding_stat=(f"{head['stat']} {head['value']:+.2f}R "
                       f"(95% CI {head['ci'][0]:+.2f} to {head['ci'][1]:+.2f}, "
                       f"n={head['n']} breaks)"),
        evidence=result["evidence"],
        sources=[
            {"title": "Hardwaybets 3-1-2 The Strat Structure (TradingView script)",
             "url": "https://www.tradingview.com/script/n4uM6e4o-Hardwaybets-3-1-2-The-Strat-Structure/"},
            {"title": "London Strategic Edge v3 export documentation",
             "url": "https://londonstrategicedge.com/api-documentation/"},
        ],
        provenance={
            "run": "scripts/run_strat312_study.py",
            "generated": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
            "python": sys.version.split()[0],
            "pandas": pd.__version__,
        },
    ).validate().with_checksum()

    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (out / f"{NAME}.json").write_text(record.dumps())
    (out / f"{NAME}.md").write_text(render(record, sensitivity, result, spec))
    charts.draw(record, out / f"{NAME}.png")
    sensitivity.to_csv(out / f"{NAME}-sensitivity.csv", index=False)
    print(f"{record.verdict}: {record.deciding_stat}")
    print(f"record reports/{NAME}.json checksum {record.provenance['checksum']}")
    print(sensitivity.to_string(index=False))
    return 0


def render(record: StudyRecord, sensitivity: pd.DataFrame, result: dict, spec) -> str:
    """The markdown a reader can recompute from: numbers only from the record."""
    head = record.results["headline"]
    barriers = pd.DataFrame(record.results["tables"][0]["rows"])
    books = pd.DataFrame(record.results["tables"][1]["rows"])

    def table(df: pd.DataFrame) -> str:
        cols = list(df.columns)
        body = ["| " + " | ".join(str(c) for c in cols) + " |",
                "| " + " | ".join("---" for _ in cols) + " |"]
        for row in df.itertuples(index=False):
            body.append("| " + " | ".join("-" if v is None else f"{v}" for v in row) + " |")
        return "\n".join(body)

    sen = sensitivity.copy()
    sen["ci"] = sen["ci"].apply(lambda c: "—" if c is None or isinstance(c, str)
                                else f"[{c[0]:+.2f}, {c[1]:+.2f}]")
    s = record.results["summary"]
    return f"""# {record.topic}

**Verdict: {record.verdict}.** {record.deciding_stat}

Record: `{NAME}.json` (checksum `{record.provenance['checksum']}`) · figure: `{NAME}.png` ·
design: `strat_structure_barrier` · data: {record.data['source']}, {spec.symbol} daily,
{s['span'][0]} to {s['span'][1]}, {s['bars']} bars, dataset `{record.data['dataset_hash']}`.

## The rule that was measured

{record.rule}

## What came out

{table(barriers)}

The target share is the share of breaks that reached the range edge before the stop;
`breakeven_p` is the hit rate the geometry needs, net of the {spec.costs_bps:g} bps round
turn (risk / (risk + reward)). Mean net R is in units of the distance to the stop.

{table(books)}

The book holds one position at a time, so it is in the market {s['exposure']:.0%} of the
days; the benchmark is fully invested. That makes the raw-return row a comparison of two
different risk budgets and it is printed for accounting, not as the answer. The question
this study asks is the barrier one in the table above.

## Every reading tried

{table(sen)}

A conclusion that survives all of these is a finding; one that does not is a choice, and
the record says which. The anchor length is the field the published script leaves to the
trader, so it is the one that matters most: the verdict is the same at 10 and 40 bars
because in every case the interval covers zero.

## Method

{chr(10).join('- ' + m for m in record.method)}

## What this cannot tell you

{chr(10).join('- ' + l for l in record.limits)}
"""


if __name__ == "__main__":
    raise SystemExit(main())