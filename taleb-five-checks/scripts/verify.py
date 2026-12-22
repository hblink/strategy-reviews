#!/usr/bin/env python3
"""Check the article's numbers against the record files.

Nothing here trusts the prose: each claim is re-read from records/record.json,
records/sim.json or records/rotation.json and compared. A failure prints the
claim, the value in the article and the value in the record.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rec = json.loads((ROOT / "records/record.json").read_text())
sim = json.loads((ROOT / "records/sim.json").read_text())
rot = json.loads((ROOT / "records/rotation.json").read_text())
text = (ROOT / "article.md").read_text()

fails = []


def claim(label, needle, expected, fmt="{:.2f}"):
    """The needle must appear in the article and match the record."""
    want = fmt.format(expected)
    ok_text = needle in text
    ok_num = want in needle
    if not (ok_text and ok_num):
        fails.append(f"{label}: article has {needle!r}, record has {want}")


def present(label, needle):
    if needle not in text:
        fails.append(f"{label}: {needle!r} missing from article")


# --- section 1: the sizing ladder
curve = {c["frac_pct"]: c for c in sim["svxy_curve"]}
claim("lives closed at 100%", "119 of 10,000 lives", curve[100.0]["ruined"], "{:.0f}")
present("ladder 100% row", "| 100% | 119 |")
present("ladder 50% row", "| 50% | 0 |")
present("ladder 25% row", "| 25% | 0 |")
present("ladder 10% row", "| 10% | 0 |")
claim("median at 100%", "1.08×", curve[100.0]["median"])
claim("median at 50%", "1.06×", curve[50.0]["median"])
claim("median at 25%", "1.04×", curve[25.0]["median"])
claim("median at 10%", "1.02×", curve[10.0]["median"])
claim("p5 at 100%", "0.19×", curve[100.0]["p05"])
claim("p5 at 50%", "0.62×", curve[50.0]["p05"])
claim("p5 at 25%", "0.81×", curve[25.0]["p05"])
claim("p5 at 10%", "0.93×", curve[10.0]["p05"])
claim("worst at 50%", "0.21×", curve[50.0]["worst"])
claim("worst at 25%", "0.48×", curve[25.0]["worst"])
claim("worst at 10%", "0.77×", curve[10.0]["worst"])
claim("mean at 100%", "1.12×", curve[100.0]["mean"])
claim("mean at 10%", "1.01×", curve[10.0]["mean"])

# --- section 1: the product before the accident
b = rec["svxy"]["before"]
claim("days before crash", "281 trading days", b["days_live"], "{:.0f}")
claim("gain before crash", "up 49.5%", b["gain_before_pct"], "{:.1f}")
present("up-day share", "six days out of ten")
assert 55 <= b["positive_day_share_pct"] <= 65, b["positive_day_share_pct"]
claim("average up day", "1.96%", b["avg_up_day_pct"])
claim("average down day", "2.36%", abs(b["avg_down_day_pct"]))

# --- section 2: the index
s = rec["spy"]
claim("bars", "2,512 daily bars", rec["window"]["bars"], "{:,}")
claim("average day", "+0.054%", s["avg_day_pct"], "{:.3f}")
claim("worst day", "10.94%", abs(s["worst_day_pct"]))
present("worst day date", "16 March 2020")
claim("three times worse", "32.8%", abs(s["worst_day_x3_pct"]), "{:.1f}")
claim("days under -3%", "34", s["days_worse_than_minus3_pct"], "{:.0f}")
claim("max drawdown", "34.1%", abs(s["max_drawdown_pct"]), "{:.1f}")
claim("total return", "+224.6%", s["total_return_pct"], "{:.1f}")

# --- section 3: the crash
w = rec["svxy"]["worst_day"]
claim("crash day move", "82.96%", abs(w["return_pct"]))
present("crash day date", "5 February 2018")
claim("peak to now", "79.9%", abs(rec["svxy"]["since"]["peak_to_now_pct"]), "{:.1f}")
claim("skew", "9.2", abs(rec["svxy"]["since"]["skew"]), "{:.1f}")
claim("kurtosis", "221", rec["svxy"]["since"]["kurtosis"], "{:.0f}")

# --- section 4: rotation
p = rot["periods"]
claim("2017-2020 best", "0.97", p["2017-2020"]["best_sharpe"])
claim("2021-2023 best", "0.82", p["2021-2023"]["best_sharpe"])
claim("2024-2026 best", "1.24", p["2024-2026"]["best_sharpe"])
claim("winner rank later", "2nd percentile", p["2017-2020"]["percentile_elsewhere"]["2021-2023"], "{:.0f}")
claim("then top decile", "90th", p["2017-2020"]["percentile_elsewhere"]["2024-2026"], "{:.0f}")
present("pair 15/75", "15/75")
present("pair 21/190", "21/190")
present("pair 3/85", "3/85")

# --- section 4: the plain rule against holding
age = {a["period"]: a for a in rec["age_of_edge"]}
for per, tr, spy in (("2017-2020", 0.25, 0.73), ("2021-2023", 0.26, 0.57), ("2024-2026", 0.29, 0.99)):
    claim(f"trend sharpe {per}", f"{tr:.2f}", age[per]["trend_sharpe"])
    claim(f"buy-hold sharpe {per}", f"{spy:.2f}", age[per]["spy_sharpe"])
present("time in market", "65%, 44% and 66%")

# --- section 5: the search
sr = rec["search"]
claim("pairs tested", "1,102", sr["rules_tested"], "{:,}")
claim("rank correlation", "0.22", sr["corr_is_oos"])
claim("best in sample", "0.76", sr["best_is"]["is_sharpe"])
claim("best out of sample", "0.69", sr["best_is"]["oos_sharpe"])
claim("best percentile", "81st percentile", sr["best_is_oos_rank_pct"], "{:.0f}")
present("every rule profitable in sample", "Every single rule was profitable")
assert sr["is_positive_share_pct"] == 100.0, sr["is_positive_share_pct"]

rep = {r["n_per_group"]: r for r in sim["replication"]["sweep"]}
claim("share below 0.05", "34.6%", rep[60]["share_below_005_pct"], "{:.1f}")
claim("share below 0.01", "16%", rep[60]["share_below_001_pct"], "{:.0f}")
claim("taleb's figure", "53%", 53.0, "{:.0f}")

# --- figures referenced must exist
for m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", text):
    path = ROOT / m.group(1)
    if not path.exists():
        fails.append(f"figure missing: {path}")

if fails:
    print(f"{len(fails)} FAILED")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("all claims match the records")
