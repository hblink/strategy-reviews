#!/usr/bin/env python3
"""Ask a second model whether each attribution in the article is in the transcript.

The extractor already read the lecture, but an extractor that summarises can also
invent. This pass gives the free chain the exact sentence from the article and the
passage around the relevant keyword, and asks for a verdict plus the phrase that
supports it. A claim with no supporting phrase gets flagged for the writer.

Writes records/attribution.json
"""
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

API = "https://openrouter.ai/api/v1/chat/completions"
KEY = os.environ["OPENROUTER_API_KEY"]
ROOT = Path(__file__).resolve().parents[1]
transcript = " ".join((ROOT / "records/lecture.md").read_text().split("## Transcript", 1)[1].split())

CLAIMS = [
    ("52 of 53", "Of the 53 finance and economics PhDs Taleb tracked who went to Wall Street, one was not short volatility.",
     ["out of the 53", "53 financial"]),
    ("kelly", "Taleb names the Kelly rule as one way to size a bet so a loss cannot take you to zero.",
     ["kelly"]),
    ("casino", "Send 100 gamblers to a casino for one day and you learn the casino's average; send one gambler for 100 days and you get a different picture.",
     ["hundred gamblers", "100 days"]),
    ("river", "You should not cross a river that is four feet deep on average, because the average says nothing about the deepest spot.",
     ["four feet deep on average"]),
    ("survival-first", "Risk management supersedes science, because you have to survive in order to do science.",
     ["supersede science", "supersedes science", "survive"]),
    ("renaissance", "Renaissance's edge is market making and order flow, a small structural edge repeated many times, not a forecast.",
     ["renaissance", "market mak"]),
    ("p-value", "A p-value is a random variable: when the true p-value is 0.12, 53% of replications land below 0.05.",
     ["0.12", "p-value"]),
    ("irreducibility", "Computational irreducibility means you cannot jump ahead to the outcome; you have to run each step.",
     ["computationally irreducible where you can", "jump ahead"]),
    ("edge-age", "Simple mispricings close in seconds; the dumb ones can last a year or two, but not decades.",
     ["may last a year two years"]),
    ("cholesterol", "If you have enough securities you will find one that correlates perfectly with your cholesterol.",
     ["cholesterol"]),
]

PROMPT = """You are checking a writer's attribution against a verbatim transcript excerpt of a talk by Nassim Taleb and Stephen Wolfram.

CLAIM AS THE ARTICLE PUTS IT:
"{claim}"

TRANSCRIPT EXCERPT:
"{excerpt}"

Is the claim supported by this excerpt? Answer ONLY with JSON:
{{"supported": true or false, "evidence": "the exact phrase from the excerpt that supports it, or an empty string", "note": "one short sentence, only if something is off"}}
"""


def excerpt_for(keys, width=2200):
    low = transcript.lower()
    for k in keys:
        i = low.find(k.lower())
        if i >= 0:
            start = max(0, i - width // 2)
            return transcript[start:start + width]
    return transcript[:width]


def check(item):
    name, claim, keys = item
    body = {
        "model": "@preset/free-models",
        "reasoning": {"enabled": False},
        "temperature": 0,
        "max_tokens": 500,
        "messages": [{"role": "user", "content": PROMPT.format(claim=claim, excerpt=excerpt_for(keys))}],
    }
    for _ in range(3):
        try:
            r = requests.post(API, headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
                              json=body, timeout=150)
            if r.status_code != 200:
                continue
            d = r.json()
            txt = re.sub(r"^```(?:json)?|```$", "", (d["choices"][0]["message"].get("content") or "").strip(), flags=re.M)
            m = re.search(r"\{.*\}", txt, re.S)
            if not m:
                continue
            out = json.loads(m.group(0))
            out.update({"claim_id": name, "claim": claim, "served_by": d.get("model")})
            return out
        except Exception:  # noqa: BLE001
            continue
    return {"claim_id": name, "claim": claim, "supported": None, "evidence": "", "note": "no answer"}


with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(check, CLAIMS))

(ROOT / "records/attribution.json").write_text(json.dumps(results, indent=1))
bad = [r for r in results if not r.get("supported")]
for r in results:
    mark = "ok " if r.get("supported") else "?? "
    print(f"{mark}{r['claim_id']:<16} {str(r.get('evidence'))[:90]}")
print(f"\n{len(results) - len(bad)}/{len(results)} supported")
