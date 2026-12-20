#!/usr/bin/env python3
"""Two-pass audit of the Delta Pulse study through OpenRouter.

Pass 1 (fidelity) gets the original MQL5 source, the Pine port and the record.
Pass 2 (claim level) gets the draft and the record.
Both prompts and both answers are written to audits/.
"""
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "audits")
MODEL = os.environ.get("AUDIT_MODEL", "@preset/free-fast")
KEY = os.environ["OPENROUTER_API_KEY"]

PASS1 = """You are auditing a port of an MQL5 indicator to Pine v6 for a public review.

The original source (delta_pulse.mq5) and the port (delta-pulse.pine) follow, then the study record.
Judge only port fidelity:
1. Does the Pine implement the mechanism, or a lookalike that produces similar plots?
2. Is any measured result true by construction (e.g. a count that follows from a formula rather than
   from the data)?
3. Is the control on the same code path as the treatment?
4. Which engine behaviour is assumed rather than measured?
Answer in at most 500 words. Quote the line that carries each defect. If there is no defect, say so
plainly; do not invent one.

=== delta_pulse.mq5 (excerpt: the delta, swing, divergence and thrust logic) ===
{source}

=== delta-pulse.pine ===
{pine}

=== record.json ===
{record}
"""

PASS2 = """You are fact-checking a draft article against the study record it was written from.

For each numbered claim in the draft, answer supported / unsupported / overstated, cite the record
field that decides it, and if it is not supported give the one sentence that would fix it. Then list
any sentence that asserts something the record does not contain. Answer in at most 600 words.

=== draft-article.md ===
{draft}

=== record.json ===
{record}

=== record-table.md ===
{table}
"""


def call(prompt, name):
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
        json={"model": MODEL, "messages": [{"role": "user", "content": prompt}],
              "max_tokens": 3000},
        timeout=300,
    )
    r.raise_for_status()
    data = r.json()
    text = data["choices"][0]["message"]["content"]
    with open(os.path.join(AUD, f"{name}.md"), "w") as fh:
        fh.write(text + "\n")
    with open(os.path.join(AUD, f"{name}-prompt.txt"), "w") as fh:
        fh.write(prompt)
    usage = data.get("usage", {})
    print(name, "->", len(text), "chars, usage", usage.get("total_tokens"), "model", data.get("model"))
    return text


def main():
    os.makedirs(AUD, exist_ok=True)
    src = open(os.path.join(ROOT, "src/delta_pulse.mq5")).read()
    pine = open(os.path.join(ROOT, "pine/delta-pulse.pine")).read()
    record = open(os.path.join(ROOT, "record.json")).read()
    draft = open(os.path.join(ROOT, "draft-article.md")).read()
    table = open(os.path.join(ROOT, "record-table.md")).read()

    # the source is 76 KB; keep the logic sections and drop the drawing and UI blocks
    keep = [ln for ln in src.splitlines()
            if not ln.strip().startswith("//---") or True]
    excerpt = "\n".join(keep)

    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which in ("both", "1"):
        call(PASS1.format(source=excerpt, pine=pine, record=record), "audit1-fidelity")
    if which in ("both", "2"):
        call(PASS2.format(draft=draft, record=record, table=table), "audit2-claims")


if __name__ == "__main__":
    main()
