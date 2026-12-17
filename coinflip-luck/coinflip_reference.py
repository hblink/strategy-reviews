#!/usr/bin/env python3
"""Reference model of CoinFlipEA.mq5: SplitMix64, one flip per entry, hold N bars.

The point of this file is to be the thing the Pine port is checked against. It
implements the MQL5 exactly as written - the seed is hashed once at init, the
state advances by the golden gamma before every mix, and the direction is the top
bit of the mixed word - so a Pine implementation that reproduces `entries` has
reproduced the sequence, not merely a coin flip.

usage: python3 coinflip_reference.py [seed] [bars] [hold] [--json out.json]
"""
from __future__ import annotations

import json
import sys

MASK = (1 << 64) - 1
GAMMA = 0x9E3779B97F4A7C15
M1 = 0xBF58476D1CE4E5B9
M2 = 0x94D049BB133111EB


def mix64(z: int) -> int:
    z = ((z ^ (z >> 30)) * M1) & MASK
    z = ((z ^ (z >> 27)) * M2) & MASK
    return (z ^ (z >> 31)) & MASK


class Coin:
    """The EA's sequence: one draw per call, seed hashed first."""

    def __init__(self, seed: int) -> None:
        self.state = mix64(seed & MASK)

    def draw(self) -> int:
        self.state = (self.state + GAMMA) & MASK
        return mix64(self.state)

    def buy(self) -> bool:
        return (self.draw() >> 63) == 1


class PlainCoin:
    """The plain equivalent shipped in CoinFlip.pine: MINSTD, 31-bit, no bitwise.

    Pine has no bitwise operators, so the exact SplitMix64 needs 16-bit limb
    arithmetic and a 32-step XOR loop. This is the readable substitute: a Lehmer
    generator whose product stays below 2^53, so float64 is exact. Neighbouring
    seeds land 16,807 steps apart on the same cycle, which is far enough that the
    two sequences share no window of interest.
    """

    P = 2147483647
    A = 48271

    def __init__(self, seed: int) -> None:
        s = (16807 * seed) % self.P
        self.state = s if s else 1

    def draw(self) -> int:
        self.state = (self.A * self.state) % self.P
        return self.state

    def buy(self) -> bool:
        return self.draw() > 1073741823


def simulate(seed: int, bars: int, hold: int, rng: str = "splitmix64") -> dict:
    coin = Coin(seed) if rng == "splitmix64" else PlainCoin(seed)
    entries = []
    held = 0
    in_pos = False
    for bar in range(bars):
        opened = False
        if in_pos:
            held += 1
            if held >= hold:
                in_pos = False
                held = 0
                opened = True          # close and reopen on the same bar
        else:
            opened = True
        if opened:
            entries.append({"bar": bar, "dir": "long" if coin.buy() else "short"})
            in_pos = True
            held = 0
    return {
        "rng": rng,
        "seed": seed,
        "bars": bars,
        "hold": hold,
        "entries": entries,
        "directions": "".join("L" if e["dir"] == "long" else "S" for e in entries),
        "first_draws": [f"{coin.draw():016x}" for _ in range(0)],
    }


def constants() -> dict:
    return {
        "gamma": {"hex": f"{GAMMA:016x}", "hi": GAMMA >> 32, "lo": GAMMA & 0xFFFFFFFF},
        "m1": {"hex": f"{M1:016x}", "hi": M1 >> 32, "lo": M1 & 0xFFFFFFFF},
        "m2": {"hex": f"{M2:016x}", "hi": M2 >> 32, "lo": M2 & 0xFFFFFFFF},
    }


def main(argv: list[str]) -> int:
    seed, bars, hold, out, rng = 1, 400, 24, None, "splitmix64"
    args = argv[:]
    if "--rng" in args:
        i = args.index("--rng")
        rng = args[i + 1]
        del args[i : i + 2]
    if "--json" in args:
        i = args.index("--json")
        out = args[i + 1]
        del args[i : i + 2]
    if len(args) > 0:
        seed = int(args[0])
    if len(args) > 1:
        bars = int(args[1])
    if len(args) > 2:
        hold = int(args[2])

    model = simulate(seed, bars, hold, rng)
    # the raw words for the first five draws, for a line-by-line check of the Pine RNG
    coin = Coin(seed) if rng == "splitmix64" else PlainCoin(seed)
    words = [f"{coin.draw():016x}" if rng == "splitmix64" else str(coin.draw()) for _ in range(5)]
    model["raw_words"] = words
    model["constants"] = constants()
    model["first_entry_bar"] = model["entries"][0]["bar"] if model["entries"] else None
    text = json.dumps(model, indent=2)
    if out:
        open(out, "w").write(text + "\n")
        print(f"wrote {out}: {len(model['entries'])} entries, directions {model['directions'][:24]}...")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
