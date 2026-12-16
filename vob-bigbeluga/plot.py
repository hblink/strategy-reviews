#!/usr/bin/env python3
"""Two figures: what the indicator draws on ES 5m, and what its claims measure.

vob-es-5m.png   price with the EMA cloud and the live order blocks, drawn from the
                replication in measure.py (the script's own colour convention:
                green = fast above slow, purple = fast below slow).
claim_tests.png forward returns by cloud colour and zone-held rates, with the
                bootstrap intervals from measure_es.json / measure_spy.json.
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
import numpy as np

from measure import replicate

START, COUNT = 9800, 420   # a stretch with several zone creations and a trend flip

bars = json.load(open("/tmp/es5m.json"))
rep = replicate(bars)
cloud = rep["cloud"]

sl = bars[START:START + COUNT]
t = np.arange(len(sl))
high = np.array([b["high"] for b in sl])
low = np.array([b["low"] for b in sl])
close = np.array([b["close"] for b in sl])

fig, ax = plt.subplots(figsize=(13, 6.2), dpi=140)

# --- the cloud: EMA5 above EMA18 is green, below is purple, transparency with |diff|
ema5 = []
ema18 = []
for i in range(START, START + COUNT):
    c = cloud[i]
    ema5.append(None if c is None else None)
# recompute the two EMAs for the visible slice straight from the series
from measure import ema
closes = [b["close"] for b in bars]
e5 = ema(closes, 5)
e18 = ema(closes, 18)
a5 = np.array(e5[START:START + COUNT], dtype=float)
a18 = np.array(e18[START:START + COUNT], dtype=float)

for i in range(len(sl) - 1):
    d = a18[i] - a5[i]
    if np.isnan(d):
        continue
    scale = max(1e-9, np.nanmax(np.abs(np.array(e18[START:START + COUNT]) - np.array(e5[START:START + COUNT]))))
    alpha = min(0.55, 0.12 + 0.5 * abs(d) / scale)
    colour = "#26ba9f" if d < 0 else "#6626ba"
    ax.fill_between([t[i], t[i + 1]], [a5[i], a5[i + 1]], [a18[i], a18[i + 1]],
                    color=colour, alpha=alpha, linewidth=0)

# --- candles, thin
for i in range(len(sl)):
    c = "#2e7d32" if close[i] >= sl[i]["open"] else "#b71c1c"
    ax.plot([t[i], t[i]], [low[i], high[i]], color=c, linewidth=0.6, alpha=0.75)

# --- order blocks that were live during the window (as the script holds them)
for z in rep["zones"]:
    if not (START <= z["bar"] < START + COUNT):
        continue
    x0 = max(0, z["indx"] - START)
    x1 = len(sl) - 1
    colour = "#26ba9f" if z["side"] == "bull" else "#6626ba"
    ax.add_patch(Rectangle((x0, z["lower"]), x1 - x0, z["upper"] - z["lower"],
                           facecolor=colour, alpha=0.18, edgecolor=colour, linewidth=1.0))
    ax.plot([x0, x1], [z["mid"], z["mid"]], color=colour, linewidth=0.7, linestyle=(0, (4, 3)))

for x in rep["touches"]:
    if START <= x["bar"] < START + COUNT:
        ax.plot(x["bar"] - START, low[x["bar"] - START], marker="^", color="#ff9800", markersize=5, zorder=5)

ax.set_title("Volume Order Blocks [BigBeluga] as the source draws it — ES 5m, bars %d-%d\n"
             "cloud green = EMA5 above EMA18, purple = below; alpha tracks |EMA18-EMA5|. "
             "Triangles: first touch of a live bullish zone." % (START, START + COUNT - 1),
             fontsize=9.5, loc="left")
ax.set_xlabel("bars")
ax.set_ylabel("price")
ax.grid(alpha=0.15)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig("vob-es-5m.png")
plt.close(fig)

# --- claim tests
es = json.load(open("measure_es.json"))
spy = json.load(open("measure_spy.json"))

fig, axes = plt.subplots(1, 3, figsize=(13, 4.0), dpi=140)

ax = axes[0]
labels, vals, errs, cols = [], [], [], []
for name, d, colour in (("ES", es, "#1f77b4"), ("SPY", spy, "#ff7f0e")):
    c = d["cloud"]["24b"]
    labels.append(f"{name}\ngreen")
    vals.append(c["green"]["mean_bps"])
    lo, hi = c["green"]["ci95"]
    errs.append([c["green"]["mean_bps"] - lo, hi - c["green"]["mean_bps"]])
    cols.append("#26ba9f")
    labels.append(f"{name}\npurple")
    vals.append(c["purple"]["mean_bps"])
    lo, hi = c["purple"]["ci95"]
    errs.append([c["purple"]["mean_bps"] - lo, hi - c["purple"]["mean_bps"]])
    cols.append("#6626ba")
ax.bar(range(4), vals, yerr=np.array(errs).T, color=cols, alpha=0.85, capsize=4)
ax.set_xticks(range(4))
ax.set_xticklabels(labels, fontsize=7.5)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_ylabel("forward return, 24 bars (bps)")
ax.set_title("Claim: green cloud = up, purple = down", fontsize=9)
ax.grid(axis="y", alpha=0.2)

ax = axes[1]
th = es["thickness"]["24b"]
names = ["thin", "mid", "thick"]
vals = [th[n]["aligned_mean_bps"] for n in names]
los = [th[n]["aligned_mean_bps"] - th[n]["ci95"][0] for n in names]
his = [th[n]["ci95"][1] - th[n]["aligned_mean_bps"] for n in names]
ax.bar(names, vals, yerr=[los, his], color=["#c9d6df", "#7ba7c9", "#26ba9f"], capsize=4)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_ylabel("direction-aligned return, 24 bars (bps)")
ax.set_title("Claim: thicker cloud = stronger trend\n(ES 5m, terciles of |EMA18-EMA5|)", fontsize=9)
ax.grid(axis="y", alpha=0.2)

ax = axes[2]
groups = ["ES zones", "ES control", "SPY zones", "SPY control"]
vals = [es["zones"]["touch_held_rate"], es["zones"]["control_held_rate"],
        spy["zones"]["touch_held_rate"], spy["zones"]["control_held_rate"]]
cols = ["#26ba9f", "#bbbbbb", "#26ba9f", "#bbbbbb"]
ax.bar(groups, [v * 100 for v in vals], color=cols)
for i, v in enumerate(vals):
    ax.text(i, v * 100 + 1.5, f"{v*100:.1f}%", ha="center", fontsize=8)
ax.set_ylim(0, 70)
ax.set_ylabel("% of touches still holding after 24 bars")
ax.set_title("Claim: green zones are where buyers step in\n(ES z=-2.84 p=0.004; SPY z=-2.22 p=0.027)", fontsize=9)
ax.tick_params(axis="x", labelsize=7.5)
ax.grid(axis="y", alpha=0.2)

fig.suptitle("Volume Order Blocks [BigBeluga]: the four claims in the post, measured on 5-minute bars", fontsize=10)
fig.tight_layout()
fig.savefig("claim_tests.png")
plt.close(fig)
print("wrote vob-es-5m.png, claim_tests.png")
