#!/usr/bin/env python3
"""Ask OpenRouter @preset/free-fast to read LuxAlgo/market-trackers and return its data model.

The model does the reading; every field it returns is spot-checked against the files
afterwards (see VERIFY notes in the paper). Output: repo_extract.json
"""
import json
import os
import time
from pathlib import Path

import requests

BASE = "https://openrouter.ai/api/v1"
PRESET = "@preset/free-fast"
REPO = Path("/home/ubuntu/work/pelosi/market-trackers")
FILES = [
    "README.md",
    "docs/sources/house-clerk.md",
    "docs/sources/senate-efd.md",
    "docs/analytics.md",
    "notebooks/congress-disclosure-returns.md",
]
HEADERS = {
    "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://manus.im",
    "X-Title": "pelosi repo extraction",
}
PROMPT = """Read these files from the LuxAlgo/market-trackers repository and return ONE JSON object,
no prose. Copy what the files say; do not infer features they do not describe.

{
  "what_it_is": "one sentence",
  "congress_sources": [{"source": "...", "primary_document": "..."}],
  "trade_record_fields": ["every field the trade record carries, as named"],
  "date_semantics": {"transactedAt": "...", "filedAt": "...", "which_one_price_joins_use": "..."},
  "amount_semantics": "what the disclosed amount is and is not",
  "price_data": "whether the repository ships prices, and what it expects instead",
  "stated_limitations": ["each caveat the notebook states, verbatim where possible"],
  "citable_provenance": "what every row carries so a claim can be traced",
  "license": "the data licence"
}

FILES:
"""


def build() -> str:
    parts = []
    for f in FILES:
        txt = (REPO / f).read_text()
        parts.append(f"\n\n===== {f} =====\n{txt[:12000]}")
    return PROMPT + "".join(parts)


def call(prompt: str, max_tokens: int = 2500, retries: int = 4) -> dict:
    body = {
        "model": PRESET,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "usage": {"include": True},
    }
    for attempt in range(1, retries + 1):
        r = requests.post(f"{BASE}/chat/completions", headers=HEADERS, json=body, timeout=240)
        if r.status_code == 429 and attempt < retries:
            time.sleep(5 * attempt)
            continue
        r.raise_for_status()
        j = r.json()
        return {"content": j["choices"][0]["message"]["content"], "usage": j.get("usage"), "model": j.get("model")}
    raise RuntimeError("no response")


def main() -> None:
    prompt = build()
    print(f"prompt chars {len(prompt)}")
    out = call(prompt)
    Path("/home/ubuntu/work/pelosi/repo_extract.json").write_text(json.dumps(out, indent=1))
    print(out["model"], out["usage"])
    print(out["content"][:3000])


if __name__ == "__main__":
    main()
