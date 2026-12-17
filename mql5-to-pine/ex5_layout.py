#!/usr/bin/env python3
"""Parse the recoverable part of a MetaTrader 5 EX5 container.

There is no public EX5 specification and no EX5 loader in Ghidra, so this script
only claims what a differential read of real files supports: the fixed magic and
format version, the fields that are byte-identical across two unrelated EAs
(build constants), the fields that differ per file (salt material), the compile
timestamp, the UTF-16 property strings that survive compilation, and the entropy
profile of the body.

Everything else in the file is one high-entropy run: the compiler emits an
encrypted or compressed container whose string table, identifiers and bytecode
are not readable statically. This script therefore documents the container, not
the instruction set.

Usage:
    python3 ex5_layout.py FILE.ex5 [FILE2.ex5 ...] [--json out.json]
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

# offsets that are byte-identical across unrelated EX5 files (observed, not spec)
BUILD_CONSTANT_FIELDS = [
    (0, 4, "magic 'EX5' + container format version byte"),
    (4, 4, "build id"),
    (8, 4, "header block length in bytes"),
    (12, 4, "format flags"),
    (16, 4, "code page of embedded property strings"),
    (64, 4, "property record count"),
    (88, 4, "string table offset hint"),
    (96, 4, "compiler build word"),
    (100, 4, "compiler build word (repeat)"),
]
PER_FILE_FIELDS = [
    (32, 16, "per-file random block (salt/key material)"),
    (128, 32, "per-file random block (salt/key material)"),
]


def entropy(blob: bytes) -> float:
    if not blob:
        return 0.0
    counts = [0] * 256
    for b in blob:
        counts[b] += 1
    n = len(blob)
    return -sum((c / n) * math.log2(c / n) for c in counts if c)


def block_profile(blob: bytes, size: int = 4096) -> dict:
    blocks = [blob[i : i + size] for i in range(0, len(blob), size)]
    ent = [round(entropy(b), 4) for b in blocks]
    return {
        "block_size": size,
        "blocks": len(blocks),
        "min": min(ent),
        "max": max(ent),
        "mean": round(sum(ent) / len(ent), 4),
        "low_entropy_blocks": [i for i, e in enumerate(ent) if e < 7.5],
    }


def utf16_strings(blob: bytes, min_chars: int = 3) -> list[dict]:
    found, i, n = [], 0, len(blob)
    while i < n - 2:
        if 32 <= blob[i] < 127 and blob[i + 1] == 0:
            start, chars = i, []
            while i < n - 1 and 32 <= blob[i] < 127 and blob[i + 1] == 0:
                chars.append(chr(blob[i]))
                i += 2
            if len(chars) >= min_chars:
                found.append({"offset": start, "text": "".join(chars)})
            continue
        i += 1
    return found


def ascii_strings(blob: bytes, min_chars: int = 5) -> list[dict]:
    found, start, chars = [], None, []
    for i, b in enumerate(blob):
        if 32 <= b < 127:
            if start is None:
                start = i
            chars.append(chr(b))
        else:
            if start is not None and len(chars) >= min_chars:
                found.append({"offset": start, "text": "".join(chars)})
            start, chars = None, []
    if start is not None and len(chars) >= min_chars:
        found.append({"offset": start, "text": "".join(chars)})
    return found


def parse(path: Path) -> dict:
    blob = path.read_bytes()
    rec = {
        "file": path.name,
        "bytes": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "magic": blob[:3].decode("latin-1"),
        "format_version": blob[3],
        "entropy": round(entropy(blob), 4),
        "build_constants": [],
        "per_file_blocks": [],
    }
    for off, size, label in BUILD_CONSTANT_FIELDS:
        raw = blob[off : off + size]
        rec["build_constants"].append(
            {
                "offset": off,
                "size": size,
                "hex": raw.hex(),
                "uint_le": int.from_bytes(raw, "little"),
                "meaning": label,
            }
        )
    for off, size, label in PER_FILE_FIELDS:
        raw = blob[off : off + size]
        rec["per_file_blocks"].append(
            {"offset": off, "size": size, "hex": raw.hex(), "entropy": round(entropy(raw), 3), "meaning": label}
        )
    ts = int.from_bytes(blob[160:164], "little")
    rec["compile_timestamp"] = {
        "offset": 160,
        "uint_le": ts,
        "utc": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat() if 1e9 < ts < 4e9 else None,
    }
    rec["utf16_strings"] = utf16_strings(blob)
    rec["ascii_strings"] = ascii_strings(blob)
    rec["block_entropy"] = block_profile(blob)
    return rec


def main(argv: list[str]) -> int:
    files, out = [], None
    args = argv[:]
    if "--json" in args:
        i = args.index("--json")
        out = Path(args[i + 1])
        del args[i : i + 2]
    files = [Path(a) for a in args]
    if not files:
        files = sorted(Path("artifacts").glob("*.ex5"))
    records = [parse(f) for f in files]
    payload = {
        "what_this_is": (
            "Differential layout of the recoverable EX5 container header. Not an "
            "opcode table: the body is a single high-entropy run."
        ),
        "files": records,
    }
    if out:
        out.write_text(json.dumps(payload, indent=2) + "\n")
    for r in records:
        print(f"{r['file']}  {r['bytes']} B  entropy {r['entropy']}  sha256 {r['sha256'][:16]}...")
        print(f"  magic {r['magic']!r} format v{r['format_version']}  compiled {r['compile_timestamp']['utc']}")
        print(f"  utf-16 strings: {[s['text'] for s in r['utf16_strings']][:6]}")
        print(f"  ascii strings >=5 chars: {len(r['ascii_strings'])}")
        bp = r["block_entropy"]
        print(f"  body entropy over {bp['blocks']} x {bp['block_size']} B blocks: min {bp['min']} max {bp['max']}")
    if out:
        print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
