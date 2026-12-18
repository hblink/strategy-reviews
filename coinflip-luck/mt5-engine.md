# The engine on the other side of the port

What a static reverse-engineering bundle of MetaTrader 5 build 5.0.0.6390 establishes about
the platform CoinFlipEA runs on, what it cannot establish about the fills this study compares
against, and the one change it justified. Written 2026-12-18 from a REA evidence set (nine
records, `rea-evidence-bundle-mt.json`, hashes in `manifest.json`): no MetaQuotes binary was
installed or executed, so everything below is observation of shipped bytes.

## The platform the advisor ran on

| Artifact | Size | Identity |
| --- | --- | --- |
| `terminal64.exe` | 123,982,840 B | the desktop terminal, 5.0.0.6390 |
| `metaeditor64.exe` | 70,855,688 B | "MetaQuotes Language 5 Editor", same build |
| `metatester64.exe` | 21,809,312 B | "MetaTrader 5 Strategy Tester Agent", same build |
| `MQL5/` | 609 files | the standard library shipped as source: `.mqh`, templates, example EAs |

Three separate binaries in one build, which is the structural fact this study leans on: the
compiler, the terminal and the tester are different programs. A tester run is not the terminal
replaying bars in a window; it is `metatester64.exe` pricing orders and reporting deals, and the
report it writes is the only record of what happened. The compiler emits EX5 only ("MQL4 is not
supported. To compile this program, use MetaEditor from your MetaTrader 4 installation"), with
JIT strings present and no route back to source. The standard library ships as readable `.mqh`,
so the advisor's `CTrade` calls are documented semantics; what those calls are *filled at* is not
in the library.

The rest of the bundle is about the chart engine, and is filed in the chart-engine review rather
than here: the desktop chart is GDI+ and GDI software rendering (82 `Gdip*` and 135 GDI32
imports, zero `d3d11`, `dxgi` or `opengl32`), candle series are built from locally stored M1
history, and MetaEditor now ships an AI Assistant with three MCP servers on `127.0.0.1:22345`.

## What it does not establish

The article's tester settings — open prices only, symbol spread, 0.08 USD per lot commission —
are reported settings. Nothing in this bundle verifies them, and the reason is worth stating
precisely because it is easy to overstate: the tester's resource tree was parsed to 355
resources, but the parser leaves every payload except icon groups opaque, so **no strings were
ever decoded from `metatester64.exe`**. A search of the resource JSON for "every tick", "open
prices", "slippage", "commission" and "spread" returns zero hits because the file contains no
decoded strings at all, not because the binary lacks them. The absence is a gap in the probe,
not evidence about the platform.

That matters for how this study is read. The port's fidelity claim is scoped to what a port can
check — same direction, same bar, entry for entry, against the advisor's own SplitMix64
sequence — and it stays exactly that scoped claim. Whether the tester filled at the open, at the
ask, with or without the spread, is unobserved here in both directions: the study cannot show
the article's settings were what it says, and this bundle cannot show they were not. The one
probe that would settle it is a string pass over `metatester64.exe` and its locale data, which
this evidence set did not run.

## The change it justified

The comparison's one actionable finding is the one now in the study: the rerun's cost model was
the commission and nothing else, so the pass rates it reports were, if anything, generous to
luck. Section 6 of [paper.md](paper.md) measures that instead of disclaiming it, at five costs
from the commission alone to a news-print spread, and finds the verdict moves the conservative
way: the textbook bar is cleared by all 200 searches at every cost, the luck bar and the
Bonferroni bar get harder to clear, and the Deflated Sharpe Ratio falls further below 0.95.

Nothing in the port changed. The engine review confirmed the port's scope rather than
challenging it, which is the useful outcome of an audit: the claim that survives is the one that
was already the narrowest.
