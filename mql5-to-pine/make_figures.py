#!/usr/bin/env python3
"""Figures for the MQL5-to-Pine report.

fig1: block entropy of a compiled EX5 against the source that produced it.
fig2: what the translator actually emitted, per file, from out/coverage.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def entropy(blob: bytes) -> float:
    if not blob:
        return 0.0
    counts = [0] * 256
    for b in blob:
        counts[b] += 1
    n = len(blob)
    return -sum((c / n) * math.log2(c / n) for c in counts if c)


def blocks(blob: bytes, size: int = 4096) -> list[float]:
    return [round(entropy(blob[i : i + size]), 4) for i in range(0, len(blob), size)]


def fig_entropy() -> Path:
    ex5 = (HERE / "artifacts" / "ZoneRecovery.ex5").read_bytes()
    mq5 = (HERE / "artifacts" / "ZoneRecovery.mq5").read_bytes()
    e_ex5, e_mq5 = blocks(ex5), blocks(mq5)
    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
    ax.plot(range(len(e_ex5)), e_ex5, marker="o", ms=3.5, lw=1.4, color="#1f3b73",
            label=f"ZoneRecovery.ex5, compiled ({len(ex5):,} B, file entropy {entropy(ex5):.3f})")
    ax.plot(range(len(e_mq5)), e_mq5, marker="s", ms=3.0, lw=1.2, color="#b45309",
            label=f"ZoneRecovery.mq5, source ({len(mq5):,} B, file entropy {entropy(mq5):.3f})")
    ax.axhline(7.2, color="#6b7280", ls=":", lw=1)
    ax.text(6.1, 7.30, "REA high-entropy threshold 7.2", fontsize=7, color="#6b7280")
    ax.annotate(
        "header block: 7.15, the only block\nwith visible structure",
        xy=(0, e_ex5[0]), xytext=(0.35, 6.05), fontsize=7, color="#1f3b73",
        arrowprops=dict(arrowstyle="-", color="#1f3b73", lw=0.8),
    )
    ax.set_xlabel("4 KiB block index")
    ax.set_ylabel("Shannon entropy, bits per byte")
    ax.set_ylim(0, 8.4)
    ax.set_title("The compiled body is opaque; the source that made it is not", fontsize=9.5, loc="left")
    ax.legend(fontsize=7, loc="lower right", frameon=False)
    ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    path = OUT / "fig1-entropy.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def fig_coverage() -> Path:
    cov = json.loads((OUT / "coverage.json").read_text())
    names = ["ZoneRecovery", "ForexLAB Tokyo-fix"]
    clean = [c["audit"]["clean_lines"] for c in cov]
    tainted = [c["audit"]["tainted_lines"] for c in cov]
    todo = [c["audit"]["todo_lines"] for c in cov]
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=200)
    xs = range(len(names))
    ax.barh(list(xs), clean, color="#1f3b73", label="emitted, resolves in Pine")
    ax.barh(list(xs), tainted, left=clean, color="#b45309", label="emitted, names Pine cannot resolve")
    ax.barh(list(xs), todo, left=[c + t for c, t in zip(clean, tainted)], color="#d1d5db",
            label="commented out as TODO")
    for i, c in enumerate(cov):
        total = clean[i] + tainted[i] + todo[i]
        ax.text(total + 3, i,
                f"{c['mapped_pct']:.1f}% of {c['code_lines']} code lines mapped\n"
                f"{c['clean_pct']:.1f}% of emitted lines clean",
                va="center", fontsize=7.5)
    ax.set_yticks(list(xs))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("lines of Pine")
    ax.set_xlim(0, 600)
    ax.set_title("Mechanical translation of two real expert advisors", fontsize=9.5, loc="left")
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    path = OUT / "fig2-coverage.png"
    fig.savefig(path)
    plt.close(fig)
    return path


if __name__ == "__main__":
    for p in (fig_entropy(), fig_coverage()):
        print(p)
