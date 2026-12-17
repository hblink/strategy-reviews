# What the MQL5 compiler is, and what it takes to move an expert advisor to Pine

A reverse-engineering study of the MetaTrader 5 toolchain, a comparison with the Pine engine in
marketview-terminal, and a measured attempt at mechanical translation.

2026-12-17

---

## 1. The question, and what can actually be answered

The request was to reverse engineer the MQL5 compiler with REA and compare it against the
PineScript engine in marketview-terminal, then explain how to convert MQL5 to Pine. Two of those
three are answerable with evidence. The first one is only partly answerable, and the reason is
itself the most important finding in this paper.

MQL5 is the language of MetaTrader 5 [1]. Its compiler ships inside MetaEditor, which ships inside
`mt5setup.exe` [2]. The language reference is public [3]; the compiler is not, and neither is the
format of its output, the `.ex5` file. There is no published instruction set, no loader for Ghidra,
and no disassembler that reads the bytecode [4][5]. A prior attempt, `ex5lab` [6], reached the same
wall and said so: the same source compiled twice produces different bytes, and a naive
`objdump`-style read of an `.ex5` decodes nothing that behaves like code.

So this study does what can be done with evidence rather than what was asked in the abstract. It
establishes three things:

1. What the toolchain *is*, from the artefacts: a packed, code-signed Windows installer that
   produces a container whose entire body is one high-entropy run, with no readable identifiers.
2. What the Pine engine *is*, by reading its source: a source-to-source compiler to JavaScript with
   a rewrite layer in front of it. That side is fully inspectable, which is the asymmetry that
   decides the conversion question.
3. What a mechanical conversion achieves, measured on two real expert advisors: 71.7% and 82.1% of
   code lines translated, 74.7% and 69.3% of emitted lines clean, and neither file yet accepted by
   the Pine parser. The gap between those two statements is the paper's practical content.

Everything below is recomputable from the files in this folder: `ex5_layout.py` reproduces the
container table, `rea-evidence.json` carries the tool evidence ids, `mql5_to_pine.py` reproduces the
translation, and `run_pine.mjs` plus `engine_check.py` reproduce the parser verdicts.

## 2. The toolchain, from the artefacts

### 2.1 The installer is packed, and it says so in its imports

`mt5setup.exe` is 23,784,536 bytes, SHA-256 `a879492d…f4c93`, PE32+ for x86-64 (machine 34404). REA's
`inspect_pe_imports` (evidence `ev_7424a611…`) returns eight DLLs and no more: WS2_32, CRYPT32,
KERNEL32, USER32, GDI32, ADVAPI32, SHELL32, ole32. For a 23 MB installer that is a very short import
list, and the KERNEL32 entries are the giveaway. Alongside the ordinary file and registry work there
are `OpenProcess`, `ReadProcessMemory`, `Thread32First`, `Thread32Next`, `SuspendThread`,
`ResumeThread`, `GetThreadContext`, `CreateToolhelp32Snapshot`, `Module32FirstW`, `Module32NextW`,
`IsDebuggerPresent`, `VirtualProtect`, `AddVectoredExceptionHandler` and
`SetUnhandledExceptionFilter`. That is the process-enumeration and anti-debug surface of a
runtime packer, not the import list of an installer's own logic.

The section table agrees. The executable has ten sections, two of which are named `.cod1` (3,584
bytes) and `.cod2` (5,317,632 bytes). `.cod2` has an entropy of 7.886 bits per byte, which is
Themida/WinLicense's characteristic layout: a small stub, a very large encrypted body, and the real
imports resolved at load time. The strings confirm it. There is no plaintext `metaeditor`,
`terminal.exe` or `mql5.com` anywhere in the file, in ASCII or UTF-16, because the resources that
carry them are inside the encrypted section.

`inspect_binary_hardening` (evidence `ev_12703a14…`) adds the ordinary hardening flags -
`dynamic_base`, `high_entropy_va` and `nx_compat` enabled - and notes that `guard_cf` is disabled at
the `DllCharacteristics` level while `GuardFlags` still claims `IMAGE_GUARD_CF_INSTRUMENTED`. The
tool is careful about that distinction and so should the reader be: it is a linker claim, not proof
that control-flow checks run.

### 2.2 Who signed it

`inspect_pe_certificates` (evidence `ev_4912d037…`) decodes one PKCS#7 blob of 10,024 bytes at file
offset 23,774,512. The signer is a certificate whose subject is `C=CY, L=Limassol, O=MetaQuotes Ltd,
CN=MetaQuotes Ltd`, serial `04390a4c5f8906a1d7052c1768d45047`, issued by DigiCert Trusted G4 Code
Signing RSA4096 SHA384 2021 CA1, valid 2023-02-24 to 2026-02-23, digest algorithm SHA-256, signature
`rsaEncryption`. The signer carries authenticated attributes and one unsigned attribute,
OID 1.2.840.113549.1.9.6, which is the countersignature slot that holds the RFC 3161 timestamp; the
chain in the blob includes DigiCert Timestamp 2024 for exactly that purpose.

The tool does not verify the signature, the chain or the timestamp, and this paper does not claim it
did. What is established is narrower and still useful: the installer that carries MetaEditor is a
packed binary signed by MetaQuotes Ltd with a current code-signing certificate and a timestamp
countersignature. There is no path from a Linux analysis box to the compiler's code except
unpacking Themida, and no path at all to its source.

### 2.3 What comes out of it

The recoverable half of the story is the output. Two compiled expert advisors were used, both with
provenance:

| File | Bytes | SHA-256 | Source available |
| --- | --- | --- | --- |
| `ZoneRecovery.ex5` | 43,256 | `3c13cffd…7913` | yes, `ZoneRecovery.mq5`, 275 lines, NadirAliOfficial/mt5-zone-recovery [7] |
| `AutoLot20PipScalper_v2.ex5` | 36,812 | `18c3ad29…d54e` | no, closed source, NadirAliOfficial/eurusd-scalper-ea [8] |

Having one file with its source is what makes a differential read possible. `ex5_layout.py` walks
both and finds that bytes 0-31 and 48-127 are identical across the two unrelated files, while bytes
32-47 and 128-159 differ. That splits the header into build constants and per-file material:

| Offset | Size | ZoneRecovery | Meaning |
| --- | --- | --- | --- |
| 0 | 4 | `45 58 35 02` | ASCII `EX5` then container format version 2 |
| 4 | 4 | `0x17fc0071` | build id, 402,391,153 |
| 8 | 4 | 1,088 | header block length |
| 12 | 4 | 65,536 | format flags |
| 16 | 4 | 1,252 | code page of the embedded property strings |
| 32 | 16 | per file | 16 bytes with no repetition (entropy 4.000 = log2 16) |
| 64 | 4 | 14 | property record count |
| 88 | 4 | 1,024 | string table offset hint |
| 96 | 4 | 3,937 | compiler build word |
| 100 | 4 | 3,937 | compiler build word, repeated |
| 128 | 32 | per file | 32 bytes with no repetition (entropy 4.81 against a maximum of 5.0) |
| 160 | 4 | `0x6ad1d0d4` | compile timestamp, 2026-10-16T07:23:00Z |
| 680 | 4 | `31 00 2e 00` | UTF-16 `1.00`, the EA version property |

The two per-file blocks are the interesting ones. Sixteen and thirty-two bytes that never repeat a
byte inside themselves are what a salt or a nonce looks like, not what a path or a GUID looks like;
and they sit exactly where a container would keep key material. The scalper's timestamp decodes to
2026-09-21T18:44:27Z and its version property is `2.00`. Two files, two builds, same constants,
different per-file bytes.

Everything after the header is one run. REA's `inspect_byte_entropy` reports, for the ZoneRecovery
file, `file_entropy` 7.9736 over 11 blocks of 4 KiB with `run_count` 1: a single high-entropy run
from offset 0 to offset 43,256, classified high against the tool's 7.2 threshold
(`ev_fd1dc699…`). The scalper gives 7.9661 over 9 blocks and the same single run
(`ev_5e90fc82…`). My own block profile, in `ex5-layout.json`, is slightly more informative: block 0
sits at 7.15, just under the threshold, and every later block sits between 7.93 and 7.96. So the
first kilobyte carries the little structure there is, and the remaining 42 KiB carries none.

![Block entropy of a compiled expert advisor against the source that produced it](fig1-entropy.png)

The string evidence is the part that settles the conversion question. The ZoneRecovery source
declares 18 inputs and 15 functions, with names like `UpperZonePips`, `RiskPercent`, `ReadBasket`
and `CloseBasket`. Not one of those names appears in the 43,256-byte binary, in ASCII or in UTF-16.
The only UTF-16 string in the file is `1.00`. A scan for printable ASCII runs of five characters or
more returns 217 hits, of which 18 look word-shaped - `WK_dR`, `NTKqiZ`, `GACYj`, `xfXy4` - and all
18 are noise from high-entropy bytes. The compiler does not strip identifiers; it encrypts or
compresses the whole body, and the evidence cannot distinguish which, as REA's own limitation note
says.

That is the answer to "reverse engineer the compiler": the container is recoverable, the bytecode is
not, and no public effort has recovered it. `ex5lab` [6] documents the same result from the other
direction, including that recompiling identical source yields a different file each time, which
means the container is salted per build.

## 3. The Pine engine, from its source

The other half of the comparison needs no reverse engineering, because marketview-terminal ships the
engine in its own repository. At commit `434ae82` (2026-12-15) the path from a Pine file to a result
is:

![The two toolchains side by side](fig3-pipelines.png)

`server/pine.mjs` is 2,835 lines and exports `evaluatePine`. It does not interpret Pine. It rewrites
the source, then hands it to PineTS, an npm package [9] whose own description is "open-source
transpiler and runtime" for Pine, version 0.13.1, AGPL-3.0, with a 19 MB distribution. PineTS
transpiles Pine to JavaScript; marketview-terminal then runs that JavaScript bar by bar over a
`StaticSeriesProvider` (`server/pine-provider.mjs`), which is where bars, symbol metadata and
timeframe come from.

The rewrite layer exists because PineTS is not the only dialect in the wild. `evaluatePine` applies
eight named rewrites before compilation - `rewriteTernaryTables`, `rewriteMathClamp`,
`rewriteNamedColours`, `rewriteArrayGetFields`, `rewriteStringFormats`, `rewriteTostringCall`,
`rewriteDrawingDeleteHistory`, `rewriteNaSemantics` - each compensating for a construct that Pine v6
accepts and the transpiler does not, or vice versa. In parallel, `server/pine-facts.mjs` (416 lines)
lexes the source once to build a facts table - inputs, plots, security calls, strategy calls - which
the UI uses without running anything. Strategy orders come back in `ctx.strategy` when
`allowStrategy: true`, so the ledger is produced by the transpiled program, not by a separate
backtester.

Two consequences matter for the comparison. First, the Pine side has no opaque artefact: every stage
is source, and a defect can be located by reading `pine.mjs` and the emitted JavaScript. Second, the
Pine engine's failure mode is a parse or transpile error with a line and column, which is why the
conversion work below can be measured at all.

## 4. The comparison

| | MQL5 (MetaTrader 5) | Pine v6 (marketview-terminal) |
| --- | --- | --- |
| Compilation | ahead of time, closed compiler, salted encrypted container | source-to-source to JavaScript at run time, open transpiler |
| Unit of execution | bytecode on the terminal's VM, event-driven | one JavaScript evaluation per bar |
| Type system | static: `int`, `double`, `bool`, `string`, `datetime`, `color`, enums, structs, classes, pointers | dynamic series of `int`, `float`, `bool`, `string`, `color`, plus objects and UDTs |
| History model | explicit: `iClose(sym, tf, shift)`, `CopyBuffer`, arrays | implicit: every expression is a series, `close[1]` is last bar |
| State across bars | globals, `static`, terminal global variables, files | `var` declares once and persists; `:=` reassigns |
| Order model | `CTrade`/`OrderSend`, positions and orders as broker objects, `PositionSelect`, `HistorySelect` | `strategy.entry/exit/close`, one implicit position, fills and costs as strategy properties |
| Event model | `OnInit`, `OnTick`, `OnTimer`, `OnTrade`, `OnChartEvent`, `OnCalculate`, `OnDeinit` | per-bar body; `calc_on_every_tick` is the only variant |
| Artefact readability | opaque: one high-entropy run, no identifiers | source and emitted JavaScript, both readable |
| Failure mode | silent runtime error codes (`retcode`), terminal log | compile error with line and column, or `na` propagation |
| Portability | Windows terminal, broker connection, DLLs allowed | any browser or Node process, no broker |

The row that decides the conversion is the order model. Everything else in MQL5 has a Pine
counterpart that a translator can emit. Positions do not. In MQL5 an expert advisor owns a set of
positions it selected by ticket or magic number, each with its own stop, target and comment; in Pine
a strategy has one net position per symbol and its `strategy.*` calls are the only way to change it.
A grid, a hedge, or a basket with per-leg stops - which is exactly what `ZoneRecovery` is - has no
direct expression. The honest conversion is a rewrite of the position bookkeeping, not a
translation of it.

## 5. How to convert, and what it measures

### 5.1 The mechanical mapping

`mql5_to_pine.py` in this folder is a line-oriented translator that implements the mapping that can
be done without understanding the program. It is deliberately shallow: it does not build an AST, it
does not resolve types, and it does not attempt the order model.

| MQL5 | Pine v6 | Note |
| --- | --- | --- |
| `input double Risk = 1.0;` | `risk = input.float(1.0, "Risk")` | grouped by the preceding `input group` |
| `_Symbol`, `_Period` | `syminfo.ticker`, `timeframe.period` | |
| `Bars`, `TimeCurrent()`, `Time[0]` | `bar_index + 1`, `time`, `time` | |
| `MathAbs`, `MathMax`, `NormalizeDouble` | `math.abs`, `math.max`, `math.round(x, digits)` | |
| `iMA(_, tf, 20, 0, MODE_SMA, PRICE_CLOSE, 0)` | `ta.sma(close, 20)` | same for `iRSI`, `iATR`, `iStdDev` |
| `Print`, `Comment` | `log.info`, `label` | `PrintFormat` is a TODO, the format string is not portable |
| `if (a && b)`, `!c` | `if a and b`, `not c` | |
| `x += 1`, `x++` | `x := x + 1` | first assignment becomes `=`, later ones `:=` |
| `void f(int a)` + `return x;` | `f(a) =>` + `_result := x` | typed result variable, one `_result` per function |
| `{ … }` | indentation | brace depth becomes indentation level |
| `GlobalVariableSet`, `PositionSelect`, `OrderSend`, `SymbolInfoDouble`, `HistorySelect`, `MQLInfoInteger` | - | emitted as `// TODO(mql5)` with the original line kept |

The translator's own audit is the measurement. Every emitted line is checked against a Pine
namespace allowlist; a line whose identifiers all resolve is *clean*, a line that names something
Pine cannot resolve is *tainted*, and a line the translator refused to translate is a *TODO*.

| | ZoneRecovery | ForexLAB Tokyo-fix |
| --- | --- | --- |
| code lines | 301 | 556 |
| inputs | 18 | 20 |
| functions | 15 | 27 |
| mapped | 134 (71.7%) | 308 (82.1%) |
| TODO | 53 | 67 |
| emitted lines clean | 145 (74.7%) | 233 (69.3%) |
| emitted lines tainted | 49 | 103 |

![What the translator emitted, per file](fig2-coverage.png)

The TODO taxonomy is more useful than the percentages, because it is a list of what Pine cannot
express:

| Reason | ZoneRecovery | Tokyo-fix |
| --- | --- | --- |
| terminal global variables (`GlobalVariable*`) | 17 | 0 |
| CTrade order wrapper | 10 | 9 |
| symbol properties (`SymbolInfoDouble/Integer/Tick`) | 2 | 13 |
| position query (`PositionSelect*`, `PositionsTotal`) | 4 | 6 |
| deal history (`HistorySelect`, `HistoryDeal*`) | 0 | 8 |
| MQL5 struct type | 5 | 5 |
| printf format | 2 | 9 |
| bitwise operator | 2 | 5 |
| account query (`AccountInfo*`) | 2 | 3 |
| include/dll/resource | 2 | 1 |
| event handler other than the per-bar one | 0 | 2 |

Two of these are worth separating. `GlobalVariable*` is *terminal-persistent state*: MQL5 can write a
value that survives a restart, and an EA that recovers its basket after a crash depends on it. Pine
has no equivalent, so that state has to move into `var` and accept that it dies with the script.
`HistoryDeal*` is *closed-trade accounting*: MQL5 can read the deal history to decide whether it
already traded today, which the Tokyo-fix EA does. Pine's `strategy.closedtrades` is a partial
substitute with different semantics, and a translator cannot know which one the author meant.

### 5.2 The engine verdict

`run_pine.mjs` drives the real engine headlessly - `evaluatePine({source, bars, symbol, timeframe,
allowStrategy: true})` over 400 synthetic daily bars - and `engine_check.py` records the result for
every translated file. The current result is:

| File | Engine | Verdict |
| --- | --- | --- |
| `ZoneRecovery.pine` | marketview-terminal / PineTS 0.13.1 | rejected, `Unexpected token SEMICOLON ';' at 220:116` |
| `ForexLAB_TokyoFix_USDJPY.pine` | marketview-terminal / PineTS 0.13.1 | rejected, `Unexpected token KEYWORD 'else' at 452:17` |

Both failures are downstream of the TODO mechanism, and both are the same defect in different
clothes: when a block's entire body was suppressed, the translator left the *header* behind. In
Tokyo-fix, `if trade.PositionModify(...)` has a body that is one `PrintFormat` TODO, so the `if` ends
up with no statement under it and the following `else` has nothing to attach to. In ZoneRecovery, a
statement with an embedded `;` survived the splitter and produced two statements on one line.

That is the paper's practical finding, stated plainly: a mechanical translator gets most of the
lines and none of the program. The remaining defects are not hard - a placeholder statement under
every emptied block, and a statement splitter that respects the emitted text - but they illustrate
the shape of the problem. Every fix is local to the translator's emission rules, and every one of
them was found by running the real engine rather than by reading the output. Nine such defects were
found and fixed this way before the two above; each fix is recorded in a comment at the
site it repairs.

### 5.3 What a mechanical pass cannot do

1. **The position model.** A basket with per-leg stops is not a Pine strategy. The conversion is a
   redesign: either a single net position with an average stop, or `strategy.entry` per leg with
   `strategy.exit` per leg and an explicit reconciliation of the net, which changes what the program
   measures.
2. **Persistence.** `GlobalVariable*` and file I/O have no Pine equivalent. State must become `var`,
   which survives bars but not reloads.
3. **Deal history and account state.** `HistorySelect`, `AccountInfoDouble`, `SymbolInfoDouble` have
   no Pine counterpart; margin, free margin, tick value and contract size come from the strategy
   properties and the data provider, not from the broker.
4. **Bitwise operators, shifts, and `#define`-heavy preprocessor code.** Pine has no bitwise
   operators and no preprocessor.
5. **Structs, classes, and pointers.** Pine has user-defined types, but no inheritance, no
   references, and no method dispatch, so an MQL5 class has to be flattened into functions over a
   type.
6. **Event handlers.** `OnTimer`, `OnTrade`, `OnChartEvent` do not exist per bar. A timer-driven EA
   must be re-expressed as a condition on `time`, which is only equivalent if the timer period
   matches the bar period.
7. **DLL calls and network access.** Not possible in Pine, by design.

### 5.4 The route that does work

The same Tokyo-fix expert advisor was ported by hand earlier, in the `gotobi-tokyofix` folder of
this repository [11], and that port runs: 558 trades over ten years, +1.64 pips a trade gross,
profit factor 0.93 at a 2.0-pip round-trip cost. It was written by reading the EA and re-expressing
its intent, not by translating its lines. The contrast is the whole argument of this paper:

| | mechanical (`mql5_to_pine.py`) | hand port (`gotobi-tokyofix`) |
| --- | --- | --- |
| effort | one pass, minutes | one reading of the EA, then a rewrite |
| output | 82.1% of lines mapped, does not compile | a strategy that runs and produces a ledger |
| state | `var`, with the basket bookkeeping TODO'd | explicit `var` state, one position |
| order model | TODO | `strategy.entry` / `strategy.close` with a time exit |
| verdict | a skeleton and a TODO list | a measurement |

The mechanical pass is still worth having, for one reason: it produces the TODO list automatically,
and that list *is* the specification of what the hand port has to solve. On these two files it names
the order wrapper, the position bookkeeping, the symbol metadata, the persistence and the history
query, in that order of frequency, which is exactly the order in which the hand port had to deal
with them.

## 6. Reproduction

```bash
# container layout and entropy (writes ex5-layout.json)
python3 ex5_layout.py ZoneRecovery.ex5 AutoLot20PipScalper_v2.ex5 --json ex5-layout.json

# translation and its receipt (writes *.pine and coverage.json)
python3 mql5_to_pine.py ZoneRecovery.mq5 ForexLAB_TokyoFix_USDJPY.mq5 --out .

# the real engine's verdict on the output (writes engine-check.json)
python3 engine_check.py ZoneRecovery.pine ForexLAB_TokyoFix_USDJPY.pine

# figures
python3 make_figures.py
```

`run_pine.mjs` imports `evaluatePine` from `marketview-terminal/server/pine.mjs`; the path is set at
the top of the file and must point at a checkout of that repository at commit `434ae82` or later.

## 7. Limitations

The compiler itself was never reached. What is established about it is what the installer and its
output show: a packed, signed Windows binary, and a container with build constants, per-file salt,
a timestamp and an encrypted or compressed body. The instruction set, the optimiser and the code
generator remain unobserved, and the entropy measurement cannot distinguish encryption from
compression.

The translation measurement is over two files. Both are real and both are public, but 71.7% and
82.1% are not population estimates: a file with no order logic would score much higher, and one
built on `CTrade` baskets much lower.

The engine verdicts are honest failures. Neither translated file compiles, and the report says so
rather than quoting the line counts as if they were success.

## References

[1]: https://www.metaquotes.net/en/metatrader5 "MetaTrader 5 trading platform, MetaQuotes"
[2]: https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe "MetaTrader 5 installer, 23,784,536 bytes"
[3]: https://www.mql5.com/en/docs "MQL5 language reference"
[4]: https://github.com/morluto/rea/issues/5185 "REA issue 5185: EX5 analysis"
[5]: https://github.com/NationalSecurityAgency/ghidra/issues/1173 "Ghidra issue 1173: EX5 loader"
[6]: https://github.com/MonkeyMoon104/ex5lab "ex5lab: prior art on EX5 structure"
[7]: https://github.com/NadirAliOfficial/mt5-zone-recovery "mt5-zone-recovery, source and compiled ZoneRecovery.ex5"
[8]: https://github.com/NadirAliOfficial/eurusd-scalper-ea "eurusd-scalper-ea, compiled AutoLot20PipScalper_v2.ex5"
[9]: https://www.npmjs.com/package/pinets "PineTS, Pine Script transpiler and runtime"
[10]: https://www.tradingview.com/pine-script-docs/ "Pine Script v6 reference"
[11]: https://github.com/hblink/strategy-reviews/tree/main/gotobi-tokyofix "Gotobi / Tokyo-fix review, hand port from MQL5"
[12]: https://www.oreans.com/Themida.php "Themida, Oreans Technology"
