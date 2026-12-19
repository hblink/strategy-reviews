#!/usr/bin/env python3
"""Calibrated gates for ticker-deep-dive, answered by TypeSafe Jev.

Jev is not a better analyst than the preset. It is a decision device: it returns
probabilities that a proposition is true, and those probabilities are calibrated,
so a threshold in code means something. This script asks the three questions the
deep dive otherwise settles with prose:

  admission   before spending anything - is there enough filed evidence to price?
  conformance after the read         - did the preset obey stage 1, or is it
                                       anchored on the wrong period / inventing
                                       figures?
  verdict     after the panel        - is the stance actionable, or does it need a
                                       datum the pack lacks?

Each gate prints its answers and the decision the thresholds imply. Decisions are
conservative by design: a middle probability is escalated, never rounded to yes.

Usage:
  jev_gates.py admission --pack P.json --out gates.json
  jev_gates.py conformance --pack P.json --read R.txt --out gates.json
  jev_gates.py verdict --pack P.json --read R.txt --panel PANEL.json --out gates.json
  jev_gates.py ask --state-file S.txt --questions Q.json --out A.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.typesafe.ai/v1/systemone"
CACHE = Path(os.environ.get("JEV_CACHE", ".jev-cache"))

YES, NO = 0.70, 0.30   # documented starting thresholds
FLOOR = 0.70           # a choice must beat this to be acted on


# ---------------------------------------------------------------- transport

def _key() -> str:
    k = os.environ.get("TYPESAFE_API_KEY", "")
    if not k:
        sys.exit("TYPESAFE_API_KEY is not set")
    return k


def system_one(state, questions, model="jev-latest", retries=2, timeout=90):
    body = json.dumps({"state": state, "model": model, "questions": questions}).encode()
    digest = hashlib.sha256(body).hexdigest()[:32]
    CACHE.mkdir(parents=True, exist_ok=True)
    hit = CACHE / f"{digest}.json"
    if hit.exists():
        out = json.loads(hit.read_text())
        out["cached"] = True
        return out
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                API, data=body, method="POST",
                headers={"Authorization": f"Bearer {_key()}",
                         "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.loads(r.read())
            out["cached"] = False
            hit.write_text(json.dumps(out, indent=1))
            return out
        except urllib.error.HTTPError as e:
            detail = e.read().decode()[:400]
            last = f"HTTP {e.code}: {detail}"
            if e.code in (400, 401, 403):
                break                      # schema or key problem: retrying is waste
            time.sleep(1.5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
            time.sleep(1.5 * (attempt + 1))
    sys.exit(f"jev call failed: {last}")


# ---------------------------------------------------------------- states

def _num(v):
    return v if isinstance(v, (int, float)) else None


def pack_state(pack: dict) -> str:
    """The complete pack, not a summary of it.

    A summary here makes honest arithmetic look like fabrication: the read was
    written from the whole pack, so any gate shown less than the whole pack will
    call a legitimately computed figure unsupported. NTRS proved it - the compact
    state scored a clean read 0.94 on `unsupported_figure` purely because the
    summary omitted the quarterly history the read had used.
    """
    body = json.dumps(pack, indent=1)
    head = f"Ticker {pack.get('ticker')}; complete fact pack supplied to the analysis ({len(body)} chars).\n"
    return head + (body if len(body) <= 24000 else body[:24000] + "\n...[truncated]")


def panel_state(panel: dict) -> str:
    rows = []
    for lens in panel.get("lenses", []):
        rows.append(f"{lens['lens']}: {lens['stance']} {lens['confidence']}"
                    + ("" if not lens.get("dropped") else " (dropped)"))
    text = "Lens panel:\n" + "\n".join(rows) + "\nTally: " + json.dumps(panel.get("tally", {}))
    synth = (panel.get("synthesis") or {}).get("text") or ""
    if synth:
        text += "\nRisk desk synthesis: " + synth[:1800]
    return text


# ---------------------------------------------------------------- gates

ADMISSION = {
    "priced_evidence": {
        "type": "noul",
        "instructions": "The supplied facts are sufficient to support a priced opinion on this issuer.",
        "criteria": {"true": "Enough filed figures for revenue, earnings and balance sheet to form a valuation view",
                     "false": "A material input is missing, so any price view would be guesswork"},
    },
    "internal_conflict": {
        "type": "noul",
        "instructions": "The supplied facts contain a conflict that must be resolved before a verdict is written.",
        "criteria": {"true": "Two supplied figures contradict each other, or a tag is stale against the computed value",
                     "false": "The figures are consistent with each other"},
    },
    "pack_route": {
        "type": "choice",
        "instructions": "What should be done with this fact pack?",
        "criteria": {
            "proceed": "The facts support a full read and panel now",
            "fetch_missing": "A specific filed datum is absent and must be retrieved first",
            "abort": "The facts cannot support this study at all",
        },
    },
}

CONFORMANCE = {
    "wrong_period": {
        "type": "noul",
        "instructions": "The analysis draws its growth or earnings conclusion from the most recent fiscal year, rather than from the last twelve months or the current year to date.",
        "criteria": {"true": "The growth or valuation claim is built on the fiscal-year row as if it were current",
                     "false": "The analysis compares LTM to the prior fiscal year, or states the period it uses"},
    },
    "stance_overreach": {
        "type": "noul",
        "instructions": "The recommendation is stronger than the analysis's own stated evidence supports.",
        "criteria": {"true": "A directional call rests on inference the facts do not show",
                     "false": "The call is bounded by the evidence, with its open question named"},
    },
    "names_limits": {
        "type": "noul",
        "instructions": "The analysis names at least one thing the supplied facts cannot establish.",
    },
    "defect": {
        "type": "choice",
        "instructions": "Which defect, if any, does this analysis exhibit?",
        "criteria": {
            "none": "No material defect: periods labelled, figures sourced, call bounded",
            "period": "Anchored on the wrong period",
            "fabrication": "Asserts a figure the facts do not contain",
            "overreach": "Recommends more than the evidence supports",
            "multiple": "More than one of the above",
        },
    },
}

VERDICT = {
    "verdict": {
        "type": "choice",
        "instructions": "What stance can be published on this issuer today?",
        "criteria": {
            "buy": "The evidence supports a positive position now, and no absent datum would change it",
            "hold": "Evidence is mixed or incomplete: own it only with the open question stated",
            "avoid": "The evidence positively argues against owning it",
            "escalate": "The evidence cannot settle the stance; a human must decide",
        },
    },
    "absent_datum": {
        "type": "noul",
        "instructions": "A verdict on this issuer cannot be published without a datum the supplied facts lack.",
    },
    "panel_should_override": {
        "type": "noul",
        "instructions": "The lens panel's refusal should override the analysis's recommendation.",
        "criteria": {"true": "The lenses refuse for reasons the analysis did not address",
                     "false": "The analysis already answers the lenses' objections"},
    },
}


def decide_admission(a):
    route = a["pack_route"]
    ev = a["priced_evidence"]["noul"]
    conflict = a["internal_conflict"]["noul"]
    if route["choice"] == "abort" and route["confidence"] >= FLOOR:
        return "abort", "the pack cannot support this study"
    if ev < NO:
        return "abort", f"priced evidence {ev:.2f} below {NO}"
    if route["choice"] == "fetch_missing" and route["confidence"] >= FLOOR and conflict < YES:
        return "fetch_missing", f"a filed datum is absent (conf {route['confidence']:.2f})"
    if conflict >= YES:
        return "proceed_flagged", (f"contradiction {conflict:.2f} inside the pack: proceed, but the "
                                   "review must name both figures and which one wins")
    if NO <= ev < YES or conflict >= NO:
        return "proceed_flagged", f"priced evidence {ev:.2f}, conflict {conflict:.2f}"
    return "proceed", f"priced evidence {ev:.2f}, conflict {conflict:.2f}"


def decide_conformance(a):
    """Retry only on a specific, nameable defect.

    The document-wide "does it state any unsupported figure?" question was
    dropped: it scored a fully sourced read 0.78 on fabrication. Fabrication is
    now decided by the deterministic residue - numbers that survive matching
    against the pack - with one Noul per surviving number. The remaining
    questions are behavioural, which a small model judges reliably.
    """
    period = a["wrong_period"]["noul"]
    over = a["stance_overreach"]["noul"]
    limits = a.get("names_limits", {}).get("noul", 1.0)
    invented, ambiguous = [], []
    for k, v in a.items():
        if not k.startswith("asserted_") or v["noul"] < YES:
            continue
        i = k.split("_")[1]
        deriv = a.get(f"derivable_{i}", {}).get("noul", 1.0)
        if deriv <= NO:
            invented.append(i)
        elif deriv < 0.50:
            ambiguous.append(i)
    if invented:
        return "retry", f"{len(invented)} asserted figure(s) are not derivable from the pack " \
                        f"(figure #{', #'.join(invented[:4])})"
    if ambiguous:
        return "proceed_flagged", f"figure(s) #{', #'.join(ambiguous[:4])} are asserted but " \
                                   "only ambiguously derivable: a human should check the arithmetic"
    if period >= YES:
        return "retry", f"anchored on the wrong period ({period:.2f})"
    if over >= YES and limits < NO:
        return "retry", f"overreach {over:.2f} with no stated limits ({limits:.2f})"
    if max(period, over) >= NO or limits < NO:
        return "proceed_flagged", f"period {period:.2f}, overreach {over:.2f}, " \
                                   f"names limits {limits:.2f}"
    return "proceed", f"period {period:.2f}, overreach {over:.2f}, residue clear"


def decide_verdict(a):
    v = a["verdict"]
    absent = a["absent_datum"]["noul"]
    override = a["panel_should_override"]["noul"]
    if v["choice"] == "escalate" or v["confidence"] < 0.5:
        return "escalate", f"verdict {v['choice']} at confidence {v['confidence']:.2f}"
    if absent >= YES:
        return "hold", f"absent datum {absent:.2f}: the verdict must name what is missing"
    if override >= YES and v["choice"] == "buy":
        return "hold", f"panel override {override:.2f} against a buy"
    if v["confidence"] < FLOOR:
        return "hold", f"verdict {v['choice']} below the {FLOOR} floor at {v['confidence']:.2f}"
    return v["choice"], f"{v['choice']} at {v['confidence']:.2f}, absent datum {absent:.2f}"


GATES = {
    "admission": (ADMISSION, decide_admission),
    "conformance": (CONFORMANCE, decide_conformance),
    "verdict": (VERDICT, decide_verdict),
}


# ---------------------------------------------------------------- report

def report(gate, answers, decision, reason, meta):
    print(f"\n=== jev gate: {gate} ===")
    for qid, ans in answers.items():
        if ans["type"] == "noul":
            print(f"  {qid:20s} {ans['noul']:.2f}")
        elif ans["type"] == "choice":
            probs = " ".join(f"{k}={v:.2f}" for k, v in ans["probabilities"].items())
            print(f"  {qid:20s} {ans['choice']} (conf {ans['confidence']:.2f})  {probs}")
    print(f"  DECISION: {decision}  <- {reason}")
    print(f"  model {meta['model']}  tokens {meta['usage']}")
    return {"gate": gate, "answers": answers, "decision": decision,
            "reason": reason, "meta": meta}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gate", choices=list(GATES) + ["ask"])
    ap.add_argument("--pack")
    ap.add_argument("--read")
    ap.add_argument("--panel")
    ap.add_argument("--state-file")
    ap.add_argument("--questions")
    ap.add_argument("--model", default="jev-latest")
    ap.add_argument("--self-test", action="store_true",
                    help="conformance only: run a clean read, a fabricated figure and a "
                         "wrong-period read, and check the gate separates them")
    ap.add_argument("--out", default="jev_gates.json")
    a = ap.parse_args()

    pack = json.loads(Path(a.pack).read_text()) if a.pack else {}
    read = Path(a.read).read_text() if a.read else ""
    panel = json.loads(Path(a.panel).read_text()) if a.panel else {}

    if a.gate == "admission":
        state = pack_state(pack)
        questions = ADMISSION
    elif a.gate == "conformance":
        from figure_residue import residue, residue_questions
        state = ("SUPPLIED FACTS\n" + pack_state(pack) +
                 "\n\nANALYSIS UNDER TEST\n" + read[:14000])
        res = residue(read, pack)
        questions = dict(CONFORMANCE)
        questions.update(residue_questions(res))
        print(f"  figures: {res['checked']} in the read, {res['matched']} matched in the pack, "
              f"{len(res['unmatched'])} to judge")
        if a.self_test:
            doctored = {
                "clean": read,
                "fabricated": read + ("\n\nLTM revenue was $11,480m with free cash flow of "
                                      "$2,940m, and the shares trade at 9.1x earnings."),
                "period": ("NTRS revenue declined 2.5% in FY2025 to $8,086.4m, so the franchise "
                           "is shrinking and the shares should be avoided.\n\n") + read,
            }
            print("self-test: expected / observed")
            ok = True
            for name, text in doctored.items():
                st = ("SUPPLIED FACTS\n" + pack_state(pack) +
                      "\n\nANALYSIS UNDER TEST\n" + text[:14000])
                r_ = residue(text, pack)
                qs = dict(CONFORMANCE)
                qs.update(residue_questions(r_))
                r = system_one(st, qs, model=a.model)
                d, why = decide_conformance(r["answers"])
                got = r["answers"]["defect"]["choice"]
                want = {"clean": ("proceed", "proceed_flagged"), "fabricated": ("retry",),
                        "period": ("proceed_flagged",)}[name]
                good = d in want
                ok &= good
                print(f"  {name:11s} want {'|'.join(want):14s}  got {d:8s}/{got:11s}"
                      f"  residue {len(r_['unmatched'])}  {'PASS' if good else 'FAIL'}  ({why})")
            print(f"  self-test {'PASSED' if ok else 'FAILED'}: "
                  f"{'the gate separates clean from doctored reads' if ok else 'do not wire this gate in'}")
            return
    elif a.gate == "verdict":
        state = ("SUPPLIED FACTS\n" + pack_state(pack) +
                 "\n\nANALYSIS UNDER TEST\n" + read[:9000] +
                 "\n\n" + panel_state(panel) if panel else "")
        questions = VERDICT
    else:
        state = Path(a.state_file).read_text()
        questions = json.loads(Path(a.questions).read_text())

    resp = system_one(state, questions, model=a.model)
    meta = {"model": resp.get("model"), "usage": resp.get("usage"),
            "cached": resp.get("cached"), "state_chars": len(state)}
    answers = resp["answers"]
    if a.gate == "ask":
        print(json.dumps(answers, indent=2))
        Path(a.out).write_text(json.dumps({"answers": answers, "meta": meta}, indent=1))
        return
    _, decide = GATES[a.gate]
    decision, reason = decide(answers)
    out = report(a.gate, answers, decision, reason, meta)
    out["state_chars"] = len(state)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"  wrote {a.out}")


if __name__ == "__main__":
    main()
