#!/usr/bin/env python3
"""Which numbers in an analysis are not in the pack?

Asking a small model "does this analysis state any unsupported figure?" over a
3,000-word read is a scan task it does badly: on NTRS it scored a fully sourced
read 0.78 for fabrication, because the read's arithmetic (14.3x, 15.1%, 32%)
is not literally present in the pack even though every input is. So the scan is
done here, deterministically, and Jev is asked only about the residue - the few
numbers that survive matching - where a narrow judgement is what it is good at.

A number matches if it appears in the pack, or equals a simple combination of
two pack values (ratio, percentage change, product), within tolerance. What
survives is either a threshold the analysis set for itself ("invalidate below
$2.72"), a figure from another source (the 8-K prose, the tape), or an
invention. Only Jev can tell those apart, and only for a handful at a time.
"""
from __future__ import annotations

import json
import re

# Case-sensitive on purpose: "9M26" is a period and "1. B" is a heading, while
# "$11,480m" is millions. Case-insensitive matching read both as 9,000,000 and
# 1,000,000,000, which put noise in the residue and hid real figures behind it.
NUM = re.compile(r"(?<![\w.])[\$]?\s?(-?\d[\d,]*\.?\d*)\s?(%|x|bn|m|k|trn)?(?![A-Za-z0-9])")
SCALE = {"bn": 1e9, "m": 1e6, "k": 1e3, "trn": 1e12}


def pack_values(pack: dict) -> set[float]:
    """Every number in the pack, plus pairwise derivations, rounded for matching."""
    vals: list[float] = []

    def walk(x):
        if isinstance(x, bool) or x is None:
            return
        if isinstance(x, (int, float)):
            vals.append(float(x))
        elif isinstance(x, str):
            for m in NUM.finditer(x):
                v = _scaled(m)
                if v is not None:
                    vals.append(v)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(pack)
    out: set[float] = set()
    out.update(round(v, 4) for v in vals if abs(v) > 1e-9)

    # Nine-month totals are sums of quarters the analysis is allowed to add up.
    for key in ("revenue", "net_income", "cfo", "capex", "operating_income"):
        f = (pack.get("facts") or {}).get(key) or {}
        for series in ("quarterly", "annual"):
            vals_q = [x.get("val") for x in (f.get(series) or []) if isinstance(x, dict)]
            vals_q = [v for v in vals_q if isinstance(v, (int, float))]
            for n in (2, 3, 4):
                if len(vals_q) >= n:
                    out.add(round(sum(vals_q[-n:]), 4))
            for i in range(1, len(vals_q)):
                if vals_q[i - 1]:
                    out.add(round((vals_q[i] - vals_q[i - 1]) / vals_q[i - 1] * 100, 4))

    return out


def _scaled(m: re.Match) -> float | None:
    raw = m.group(1).replace(",", "")
    try:
        v = float(raw)
    except ValueError:
        return None
    unit = (m.group(2) or "").lower()
    if unit in SCALE:
        v *= SCALE[unit]
    return v


def read_numbers(text: str) -> list[tuple[str, float]]:
    seen, out = set(), []
    for m in NUM.finditer(text):
        v = _scaled(m)
        if v is None:
            continue
        key = round(v, 4)
        if key in seen:
            continue
        seen.add(key)
        out.append((m.group(0).strip(), v))
    return out


def _hit(v: float, pool: set[float], rel=0.015) -> bool:
    # Magnitude, not sign: a cash outflow of -$486m supports "CFO was -$486m"
    # and "CFO was $486m" equally, and a reader is not misled by the sign alone.
    for c in (abs(v), abs(v) / 100, abs(v) * 100):
        tol = max(abs(c) * rel, 0.011)
        if any(abs(abs(p) - c) <= tol for p in pool):
            return True
    return False


def residue(read: str, pack: dict) -> dict:
    pool = pack_values(pack)
    nums = read_numbers(read)
    unmatched = [(tok, v) for tok, v in nums if not _hit(v, pool)]
    # Years, dates and tiny integers are noise, not claims.
    unmatched = [(t, v) for t, v in unmatched
                 if not (1900 <= v <= 2100 and float(v).is_integer()) and abs(v) >= 0.1]
    # Bare small integers are dates, counts and headings, not claims about money.
    unmatched = [(t, v) for t, v in unmatched
                 if not (float(v).is_integer() and abs(v) <= 100 and not any(c in t for c in "$%x"))]
    return {"checked": len(nums), "unmatched": unmatched[:24],
            "matched": len(nums) - len(unmatched)}


def residue_questions(res: dict) -> dict:
    """Two Nouls per surviving number: asserted as fact, and derivable from the facts.

    The pack stores filed rows, not the analysis's arithmetic: NTRS has no `ltm`
    field at all, because LTM = FY + 9M - prior 9M and the read computed it. A
    figure is only fabrication when it is both asserted and not derivable.
    """
    qs = {}
    for i, (tok, v) in enumerate(res["unmatched"]):
        qs[f"asserted_{i}"] = {
            "type": "noul",
            "instructions": {
                "figure": tok,
                "question": "The analysis asserts this figure as a fact about the issuer, "
                            "rather than setting a threshold, stating a scenario, or citing "
                            "a datum it explicitly says it lacks.",
            },
            "criteria": {
                "true": "Presented as something that is or was the case",
                "false": "A trigger level, a hypothetical, a valuation band, or an admitted gap",
            },
        }
        qs[f"derivable_{i}"] = {
            "type": "noul",
            "instructions": {
                "figure": tok,
                "question": "This figure can be obtained from the supplied facts by adding, "
                            "subtracting, multiplying or dividing them.",
            },
            "criteria": {
                "true": "A sum, difference, growth rate, margin, multiple or average of supplied figures",
                "false": "No combination of the supplied figures produces it",
            },
        }
    return qs


if __name__ == "__main__":
    import sys
    read = open(sys.argv[1]).read()
    pack = json.load(open(sys.argv[2]))
    r = residue(read, pack)
    print(f"numbers in read: {r['checked']}, matched in pack: {r['matched']}, "
          f"residue: {len(r['unmatched'])}")
    for tok, v in r["unmatched"]:
        print(f"  {tok:>14s}  {v:,.4f}")
