# The MQL5 compiler against the Pine engine, and what converting costs

A reverse-engineering study of the MetaTrader 5 toolchain with REA, a source-level comparison with
the Pine engine in marketview-terminal, and a measured attempt at mechanical MQL5 to Pine
translation on two real expert advisors.

Read [paper.md](paper.md) for the argument. This page is the index and the receipts.

## What the study found

1. **The compiler is closed and packed.** `mt5setup.exe` is a Themida-packed PE32+ binary signed by
   MetaQuotes Ltd (DigiCert, valid 2023-02-24 to 2026-02-23, timestamp countersignature present).
   Eight DLLs of imports, of which the KERNEL32 set is the packer's process and anti-debug surface.
2. **The output is a salted container.** Across two unrelated `.ex5` files, bytes 0-31 and 48-127 are
   identical build constants, bytes 32-47 and 128-159 differ per file with no internal repetition,
   offset 160 is a compile timestamp, and offset 680 holds the UTF-16 version property. The whole
   file is one high-entropy run: 7.9736 and 7.9661 bits per byte, `run_count` 1 in both.
3. **No identifier survives.** None of the 18 input names or 15 function names of the known source
   appears in the binary, in ASCII or UTF-16. The only UTF-16 string is `1.00`. So there is no
   decompiler to be had from the container, and no public instruction set either.
4. **The Pine engine is the opposite kind of artefact.** marketview-terminal rewrites the source
   eight ways, then transpiles Pine to JavaScript with PineTS 0.13.1 and runs that per bar. Every
   stage is readable, and every failure is a parse error with a line and column.
5. **Mechanical translation gets most of the lines and none of the program.** 71.7% and 82.1% of code
   lines mapped, 74.7% and 69.3% of emitted lines clean, and both files still rejected by the real
   engine. The TODO list is the useful output: order wrapper, position bookkeeping, symbol metadata,
   persistence, deal history.
6. **The route that works is a rewrite, not a translation.** The same Tokyo-fix advisor, ported by
   hand in [../gotobi-tokyofix](../gotobi-tokyofix/), runs and produces a ledger.

## Files

| File | What it is |
| --- | --- |
| [paper.md](paper.md) | the report |
| [ex5_layout.py](ex5_layout.py) | EX5 header differential parser; writes `ex5-layout.json` |
| [ex5-layout.json](ex5-layout.json) | field table, per-file blocks, timestamp, strings, block entropy |
| [rea-evidence.json](rea-evidence.json) | the five REA evidence ids with parameters and findings |
| [mql5_to_pine.py](mql5_to_pine.py) | the MQL5 to Pine v6 translator, with its own audit |
| [coverage.json](coverage.json) | per-file receipts: mapped, TODO, clean, tainted, unknown identifiers |
| [run_pine.mjs](run_pine.mjs) | headless harness for the real Pine engine, 400 synthetic daily bars |
| [engine_check.py](engine_check.py) | runs the harness over the translated files; writes `engine-check.json` |
| [engine-check.json](engine-check.json) | the engine's verdict per file, with the parser message |
| [make_figures.py](make_figures.py) | builds the two data figures |
| [pipelines.d2](pipelines.d2) | source of the toolchain diagram |
| [ZoneRecovery.pine](ZoneRecovery.pine) | translated output, 301 code lines in, 134 mapped |
| [ForexLAB_TokyoFix_USDJPY.pine](ForexLAB_TokyoFix_USDJPY.pine) | translated output, 556 code lines in, 308 mapped |
| [fig1-entropy.png](fig1-entropy.png) | compiled body against source, 4 KiB blocks |
| [fig2-coverage.png](fig2-coverage.png) | what the translator emitted, per file |
| [fig3-pipelines.png](fig3-pipelines.png) | MQL5 and Pine toolchains side by side |
| [provenance.json](provenance.json) | SHA-256 of every file, tool versions, engine commit |

The worked example that ports a complete advisor is in [../coinflip-luck](../coinflip-luck/): a
seeded coin-flip expert advisor, reproduced draw for draw in the Pine engine, with the published
luck-bar experiment rerun on hourly gold bars.

## Recomputing

```bash
python3 ex5_layout.py artifacts/ZoneRecovery.ex5 artifacts/AutoLot20PipScalper_v2.ex5 --json ex5-layout.json
python3 mql5_to_pine.py artifacts/ZoneRecovery.mq5 /path/to/ForexLAB_TokyoFix_USDJPY.mq5 --out .
python3 engine_check.py ZoneRecovery.pine ForexLAB_TokyoFix_USDJPY.pine
python3 make_figures.py
python3 make_provenance.py
```

`run_pine.mjs` needs a checkout of marketview-terminal at commit `434ae82` or later; the import path
is at the top of the file. The two `.ex5` files and the `.mq5` sources are not redistributed here -
they are fetched from the repositories named in `provenance.json` - so the layout script takes their
paths as arguments.

## What this study does not claim

It does not claim to have decompiled the MQL5 compiler or its bytecode. It does not claim the
translated files work: both are rejected by the engine, and the exact messages are in
`engine-check.json`. It does not claim 71.7% and 82.1% are population figures; they are two files,
chosen because both are public and both are real.
