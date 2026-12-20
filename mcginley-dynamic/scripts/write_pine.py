#!/usr/bin/env python3
"""Ask @preset/free-models for a Pine v6 indicator from the page-2 card text.

    python3 write_pine.py --out pine/mcginley_dynamic.pine

The card's pseudo-code is the specification; the preset writes the script. The
result is then compiled and run by MarketView Terminal's own engine, so a
script that only looks plausible is caught before it is used.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
PRESET = "@preset/free-models"

SPEC = """Write a TradingView Pine Script v6 INDICATOR (not a strategy) for the McGinley Dynamic, from this specification card:

- Role: BASELINE. TREND. Setting: length 14.
- Definition: a moving average that speeds up when price moves fast and slows down when it doesn't; fewer whipsaws than an EMA of the same length.
- Rule the bot uses: two conditions, nothing else: price is above the line AND the line is rising -> long bias allowed. Price below the line AND the line falling -> short bias allowed. Mixed -> no bias, the bot does nothing.
- Published pseudo-code:
    md = md[1] + (close - md[1]) / (0.6 * 14 * math.pow(close / md[1], 4))
    longOK = close > md and md > md[1]
    shortOK = close < md and md < md[1]

Hard requirements, because this must compile and run in a Pine v6 engine:
- `//@version=6` header, `indicator("McGinley Dynamic", overlay = true)`.
- Inputs: `src = input.source(close, "Source")`, `len = input.int(14, "Length", minval = 1, maxval = 200)`.
- The recursive average must be written for Pine: `var float md = na`, then `md := na(md[1]) or md[1] == 0 ? src : md[1] + (src - md[1]) / (0.6 * len * math.pow(src / md[1], 4))`. Guard against division by zero and against `na`.
- Plot `md` as a line. Colour it by bias: green when `src > md and md > md[1]`, red when `src < md and md < md[1]`, grey otherwise.
- `bgcolor` a faint green/red/none behind the bars for the same three states.
- `plotshape` a small triangle below the bar when the long bias turns on and above the bar when the short bias turns on, using `biasLong and not biasLong[1]`.
- Two `alertcondition` calls, one for each bias turning on.
- Do NOT use request.security, arrays, tables, labels, lines, boxes, or any library import. Do not write a strategy(). No `strategy.*` calls.
- Keep it under 60 lines and readable.

Return only the Pine Script inside one ```pine fenced block, with no commentary before or after."""


def call(retries=4):
    body = {
        "model": PRESET,
        "messages": [{"role": "user", "content": SPEC}],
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
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode()), time.time() - started
        except urllib.error.HTTPError as e:
            print(f"HTTP {e.code}: {e.read().decode()[:300]}", file=sys.stderr)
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
    ap.add_argument("--out", default="pine/mcginley_dynamic.pine")
    args = ap.parse_args()
    data, elapsed = call()
    text = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    code = extract(text)
    with open(args.out, "w") as fh:
        fh.write(code)
    print(f"served by {data.get('model')} in {elapsed:.1f}s "
          f"prompt={usage.get('prompt_tokens')} completion={usage.get('completion_tokens')} "
          f"cost=${usage.get('cost', 0):.5f} -> {args.out} ({len(code.splitlines())} lines)",
          file=sys.stderr)


if __name__ == "__main__":
    main()
