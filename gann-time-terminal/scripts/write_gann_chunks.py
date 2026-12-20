#!/usr/bin/env python3
"""Build "Gann Time Terminal Pro" in three @preset/code passes.

The one-shot request returns reasoning only and truncates before the code, so the
script is generated in three stages that share the code produced so far:

    1  header, inputs, pivot anchors, the four engines and the cycle dates
    2  the fan, the cycle lines and the degree labels
    3  confluence, RVOL, the 1R-4R ladder, the stats and the dashboard table

    python3 write_gann_chunks.py --out pine/gann_time_terminal.pine

Each stage is asked for a bounded number of lines so a single response cannot run
out of budget mid-script.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
PRESET = "@preset/code"

COMMON = """You are writing one Pine Script v6 indicator, "Gann Time Terminal Pro", overlay, for NSE 1D charts.
Hard engine rules: `//@version=6`; indicator(..., max_lines_count=500, max_labels_count=500, max_bars_back=5000);
no request.security, no libraries, no strategy.*; guard every pivot read with not na(); never index a series
with a negative offset; cap lines and labels; use nz() before dividing. Do not describe a plan, do not restate
these rules: write code only, and reason inside Pine comments if you must.

The specification, for reference only:

1. Anchors: auto Anchor High / Low from configurable ta.pivothigh / ta.pivotlow (left=15, right=15), optional
   manual override (timestamp + price), red vertical line + "ANCHOR High" label at the high, teal "ANCHOR Low".
2. Four engines: C-Sol (deg * 365.2422 / 360 calendar days), C-Geo (1 deg = 1 calendar day), T-Sol
   (deg * 252 / 360 trading bars), T-Geo (1 deg = 1 trading bar); degrees 45, 60, 90, 120, 144, 180, 216,
   240, 270, 288, 315, 360; historical T1 win-rate per engine, best engine starred.
3. Visuals: Gann fan from the Anchor High (1x1 solid red, 2x1 / 1x2 / 4x1 / 1x4 dashed grey) with an
   ATR-scaled 1x1 slope; vertical dashed cycle lines with degree tags (red above for High cycles, green
   below for Low cycles) showing degree, source H/L and the +Xd offset.
4. Confluence: price within +/-3 days of a cycle date; candle direction + RVOL >= 1.5x its 20-bar SMA to
   trigger; stop at entry +/- 1.2 ATR; entry/SL/T1..T4 lines at 1R-4R with a check mark when hit; track
   T1 win rate, wins/total, profit factor, net R.
5. Dashboard: table.new top-right, dark, six columns: ALL CYCLES | SRC | TARGET DATE | WHEN; header row with
   the best engine and stats, a fit-score row, a status row, an anchor row, a 1x1-levels row and a footer.
6. Alerts: cycle window hit, High+Low confluence >= 2, long breakout, short breakdown.
"""

STAGES = [
    (
        "STAGE 1 of 3. Write the first part only, 90-130 lines: header and indicator(), all inputs (pivots, "
        "manual override with timestamp and price, engine selector, confluence window, RVOL threshold and "
        "length, ATR length and stop multiple, table position), the pivot detection and the anchor high/low "
        "resolution (manual override beats auto), and the four engines with the degree set and the functions "
        "that turn a degree plus an anchor into a future bar offset and a calendar date. Include the arrays "
        "that hold each engine's cycle dates and a stub function `t1WinRate(int engine)` returning 0.0 for now. "
        "End with the comment `// STAGE 1 END`. No table, no fan, no alerts yet."
    ),
    (
        "STAGE 2 of 3. Continue the script below. Write only the next 80-120 lines: the Gann fan from the Anchor "
        "High (1x1 solid red, 2x1 / 1x2 / 4x1 / 1x4 dashed grey) using an ATR-scaled 1x1 slope, the vertical "
        "dashed cycle lines and the degree labels (red above for High cycles, green below for Low cycles, "
        "showing degree, source and the +Xd offset), and the win-rate computation that replaces the stub: for "
        "each engine, walk its historical cycle dates, take the first target after each date, and count a win "
        "when price at that target exceeds the price at the cycle date. Keep every loop bounded by "
        "math.min(size, 200). End with `// STAGE 2 END`. Do not repeat stage 1."
    ),
    (
        "STAGE 3 of 3. Continue the script below. Write only the final 100-140 lines: confluence detection "
        "(price within +/-3 days of a cycle date), candle-direction plus RVOL >= threshold confirmation, the "
        "long/short trigger, the 1.2 ATR stop, entry/SL/T1-T4 lines with a check mark when a target is hit, "
        "the running stats (T1 win rate, wins/total, profit factor, net R), the dark dashboard table with the "
        "six rows and the six columns described, and the four alertcondition calls. End with `// STAGE 3 END`. "
        "Do not repeat earlier stages, and do not leave placeholder comments."
    ),
]


def call(prompt, max_tokens=12000, retries=4):
    body = {
        "model": PRESET,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "usage": {"include": True},
    }
    headers = {
        "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
        "Content-Type": "application/json",
    }
    for attempt in range(1, retries + 1):
        started = time.time()
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                data = json.loads(r.read().decode())
            choice = data["choices"][0]
            text = choice["message"].get("content")
            usage = data.get("usage", {})
            print(f"  {data.get('model')} {time.time()-started:.0f}s "
                  f"completion={usage.get('completion_tokens')} cost=${usage.get('cost', 0):.5f} "
                  f"finish={choice.get('finish_reason')} content={'yes' if text else 'NO'}", file=sys.stderr)
            if text:
                return text
            if attempt < retries:
                print("  empty content, retrying with a smaller budget", file=sys.stderr)
                max_tokens = int(max_tokens * 0.75)
                continue
            raise SystemExit("preset returned no content")
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code}: {e.read().decode()[:200]}", file=sys.stderr)
            if e.code in (429, 502, 503) and attempt < retries:
                time.sleep(8 * attempt)
                continue
            raise
    raise SystemExit("preset call failed")


def extract(text):
    m = re.search(r"```(?:pine|pinescript)?\s*\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="pine/gann_time_terminal.pine")
    args = ap.parse_args()

    code = ""
    for i, instruction in enumerate(STAGES, 1):
        prompt = COMMON + "\n\n" + instruction
        if code:
            prompt += "\n\n--- SCRIPT SO FAR (continue it, do not repeat it) ---\n" + code
        text = call(prompt)
        part = extract(text)
        if i > 1:
            part = re.sub(r"^//@version=6\s*\n", "", part)
        code = (code + "\n" + part).strip() + "\n"
        with open(args.out, "w") as fh:
            fh.write(code)
        print(f"stage {i}: {len(part.splitlines())} lines, total {len(code.splitlines())}", file=sys.stderr)


if __name__ == "__main__":
    main()
