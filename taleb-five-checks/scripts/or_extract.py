#!/usr/bin/env python3
"""Segment the Taleb x Wolfram transcript and process each segment through
OpenRouter's @preset/free-models chain.

Every call records which upstream model actually served it, so the provenance of
each extracted concept is auditable. Output: records/segments.json
"""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

API = "https://openrouter.ai/api/v1/chat/completions"
KEY = os.environ["OPENROUTER_API_KEY"]
PRESET = "@preset/free-models"
WORDS_PER_SEC = 166.1 / 60.0
SEG_WORDS = 2200

PROMPT = """You are extracting structured notes from a verbatim transcript of a 3.5-hour conversation between Nassim Nicholas Taleb (options trader, author of the Incerto) and Stephen Wolfram (computer scientist, Wolfram Physics Project), recorded at the Wolfram Summer School 2021.

Transcript segment {idx} of {total}, covering roughly minute {t0} to {t1} of the talk.

Read it and return ONLY a JSON object with these keys:
{{
  "segment_summary": "2-3 sentences on what is actually discussed here",
  "concepts": [{{"name": "short label", "plain": "one or two sentences explaining it as the speaker does", "who": "Taleb|Wolfram|both"}}],
  "risk_claims": [{{"claim": "what is asserted about risk, betting, survival, tails or statistics", "quote": "a short near-verbatim phrase from the text that supports it"}}],
  "numbers": ["concrete figures, dates, names or studies mentioned"],
  "quotable": ["at most 3 lines worth quoting, near-verbatim"]
}}

Rules: use only what the segment says. If a key has nothing, return an empty list. No markdown fences, no commentary outside the JSON.

TRANSCRIPT:
{text}
"""


def seg_text(body: str, i: int, n: int) -> str:
    words = body.split()
    per = max(1, len(words) // n + 1)
    return " ".join(words[i * per : (i + 1) * per])


def call(prompt: str, attempts: int = 4):
    last = None
    for a in range(attempts):
        try:
            r = requests.post(
                API,
                headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
                json={
                    "model": PRESET,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 2600,
                    "temperature": 0.2,
                    # The free chain spends its whole budget on hidden reasoning
                    # and returns content=None with finish_reason=length unless
                    # this is off. Measured: 600 reasoning tokens, no answer.
                    "reasoning": {"enabled": False},
                },
                timeout=180,
            )
            if r.status_code != 200:
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                time.sleep(3 * (a + 1))
                continue
            d = r.json()
            txt = d["choices"][0]["message"].get("content") or ""
            served = d.get("model")
            txt = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip()
            m = re.search(r"\{.*\}", txt, re.S)
            if not m:
                last = "no json in answer"
                time.sleep(2)
                continue
            return json.loads(m.group(0)), served, d.get("usage", {})
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            time.sleep(2 * (a + 1))
    return {"error": last}, None, {}


def main():
    body = open("records/lecture.md").read().split("## Transcript", 1)[1]
    words = body.split()
    n = max(1, len(words) // SEG_WORDS + 1)

    def work(i):
        text = seg_text(body, i, n)
        t0 = round(i * SEG_WORDS / WORDS_PER_SEC / 60)
        t1 = round((i + 1) * SEG_WORDS / WORDS_PER_SEC / 60)
        out, served, usage = call(PROMPT.format(idx=i + 1, total=n, t0=t0, t1=t1, text=text))
        out.update({"segment": i + 1, "minute_from": t0, "minute_to": t1, "served_by": served,
                    "tokens": usage.get("total_tokens")})
        print(f"seg {i+1}/{n} [{t0}-{t1}m] served={served} keys={list(out)[:3]}", flush=True)
        return out

    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(work, range(n)))

    json.dump({"segments": n, "models": sorted({r.get("served_by") for r in results if r.get("served_by")}),
               "results": results}, open("records/segments.json", "w"), indent=1)
    ok = sum(1 for r in results if "error" not in r)
    print(f"done: {ok}/{n} segments parsed")


if __name__ == "__main__":
    sys.exit(main())
