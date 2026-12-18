# Does it repaint? A test you can rerun

*Draft for review — not published. Every number about my own runs comes from `record.json`, written by `run-record.mjs` from the engine's own output. The author's figures are quoted from the tool's page and marked as such.*

---

Every indicator seller is asked the same question, and the answer is usually a screenshot. The screenshot cannot answer it. A chart that is reloaded is recalculated from scratch, so an indicator that rewrites its own history looks immaculate on the picture you were sent. The line that moved while you watched it is the line that is missing from the evidence.

Allan Ninal's **RepaintCheck** (mql5.com/en/code/80718) is the smallest honest answer to that question I have seen. It is a MetaTrader 5 Expert Advisor that never opens a trade. It runs in the Strategy Tester on every tick, and it does three things:

1. When a bar closes, it reads the indicator's buffer on that bar and stores the value with the bar's open time.
2. On every later tick it re-reads the last 300 closed bars and compares them with what it stored.
3. A closed bar whose value is now different is counted once as a repaint. The first twenty are kept as examples.

At the end it prints one line to the Journal and writes a CSV. The author reports one run on EURUSD H1, July to October 2026, every tick: 2,933,976 ticks, 1,584 closed bars, **345 changed bars for ZigZag and 0 for a moving average**. The moving average is the control. A moving average of closed prices cannot change after the close, so a non-zero count there would mean the harness is broken rather than the indicator.

I wanted that test on my own engine, so I ported it to Pine and ran it through MarketView Terminal. What follows is what survived the port, what did not, and what the numbers mean.

## What survives, and what cannot

The three steps survive intact: store the value at the close, re-read the stored bars on every later bar, count each bar once. Three things cannot survive, and they are worth stating before any number is quoted.

**Pine cannot read another script's buffer.** MT5's `iCustom` hands the EA a handle to any indicator; Pine has no equivalent. So the port builds the buffer it tests: a moving average as the control, and a ZigZag-style buffer that writes a confirmed swing back onto the bar it belongs to.

**There is no tick stream.** The MT5 original re-reads on every tick, so a value that changes and changes back inside one bar is still caught, because the first differing tick sets the flag permanently. The port re-reads on every later bar, so an intra-bar flip is invisible to it. That is a loss of resolution, not a cosmetic one.

**There is no file to write.** The report is a table on the chart plus three hidden series a runner can read, instead of a CSV in the terminal's common folder.

One more difference changes what the test means. In the engine I used, `ta.pivothigh(high, 12, 12)` marks the pivot bar at once, because it tests a trailing window; TradingView confirms the same swing twelve bars later. The port writes that confirmation delay out explicitly, which is also the delay MT5's ZigZag has before it fills its buffer. The result is a faithful test of the mechanism, not a bit-identical copy of the original.

## The measurement

Three datasets, two modes each, the same port, a window of 300 closed bars, a pivot depth of 12 and a relative tolerance of 1e-10:

| market | mode | closed bars checked | changed after the close | share |
|---|---|---|---|---|
| EURUSD 1H | moving average (control) | 517 | 0 | 0.00% |
| EURUSD 1H | ZigZag-style write-back | 517 | 23 | 4.45% |
| SPY 1D | moving average (control) | 2,513 | 0 | 0.00% |
| SPY 1D | ZigZag-style write-back | 2,513 | 107 | 4.26% |
| BTCUSD 1H | moving average (control) | 730 | 0 | 0.00% |
| BTCUSD 1H | ZigZag-style write-back | 730 | 37 | 5.07% |

The bars are the terminal's own: 517 hourly EURUSD bars spanning two years, 2,513 daily SPY bars over ten years, 730 hourly bitcoin bars over two. The hourly FX feed is sparse — 517 bars is what the data source holds, not what two years should contain — so the EURUSD row is the thinnest of the three and the one I would rerun on a denser feed before quoting it anywhere else.

The control reads zero on all three, which is the point of having one: the bookkeeping is sound on this data, so the right-hand column is the indicator rather than the harness.

The write-back buffer changes between 4.26% and 5.07% of its closed bars, and it does so on every market, at two timeframes, over ten years of daily bars and two years of hourly ones. The share is not the finding; the sign is. A bar that showed nothing at its close shows a swing later, and a trader reading that bar in real time could not have seen it.

![The same test on three markets: the control reads 0.00% everywhere, the write-back 4.26% to 5.07%](figures/repaint-summary.png)

**Read the count as a floor, not a description.** MT5's ZigZag repaints in two ways: it writes a confirmed pivot back onto an older bar, and it revises the provisional last leg as the leg extends, sometimes erasing a value to empty. The port models the first. The second would add changes, so 4.45% on EURUSD is a lower bound on what a real ZigZag does, not a summary of it. The port also tests one buffer, with default inputs, on bars rather than ticks, and it cannot see a value that changes and reverts inside a single bar.

![EURUSD 1H in write-back mode: a triangle marks a confirmed swing, a band marks the bar where its stored value stopped matching](figures/rc-eurusd-writeback.png)

![The same chart in control mode: 517 closed bars checked, 0 changed](figures/rc-eurusd-control.png)

## What the books actually require

I put the claim against doctrine rather than against my own preferences. The notebook "Secrets of the Trading Pros" holds the books I test everything against, and the answer came back narrower than the marketing suggests.

None of those books uses the word "repainting". What they name is the underlying error: **look-ahead bias**, using information that was not available at the moment the decision was made. Ernest Chan defines it in *Quantitative Trading* (Chapter 3, p. 58) with the example that matters here: entering on a signal computed from the day's low, which is unknowable until the day closes. Marcos López de Prado lists it among the seven sins of quantitative investing (*Advances in Financial Machine Learning*, Chapter 11, p. 152) and tells the reader to verify the exact timestamp of every data point.

Chan also prescribes a test. Run the backtest on the full history and save the positions; truncate the most recent N days, where N is ten to a hundred, and run again; if the positions in the overlap differ, the program is using the truncated future. In his own example N is 60 (p. 67). That is the same question RepaintCheck asks, from the other side: one asks whether earlier decisions change when the future is cut off, the other whether a bar's stored value changes when later bars arrive.

Neither test makes an indicator profitable. A clean repaint result does not mean the signal has an edge; the corpus is equally clear that a statistic needs a benchmark and a significance test before it means anything, and that a fixed cut-off is the selection bias the deflated Sharpe ratio exists to correct. Passing the repaint test says the measurement is not contaminated. It says nothing about whether what is measured is worth trading.

## Where the two methods disagree, and why it matters

My repository already had Chan's test as a script, so I ran it on the same data. It reports **every shared value identical**: 743 of 743 for the control on EURUSD 1H and 2,295 of 2,295 for a script that draws a swing back onto its bar — including a cut placed deliberately inside a twelve-bar confirmation gap, where 1,099 of 1,099 agree. On ten years of SPY it is 3,497 of 3,497 for the control and 10,535 of 10,535 for the swing script.

The truncation test is not wrong. It is answering its own question. It compares a bar's value in the full run with the same bar's value when the tail is removed; a swing confirmed before the cut is written in both runs, so the overlap agrees, and only bars within twelve of the cut could differ. RepaintCheck asks something else: what did that bar hold at its close, and what does it hold now. A retroactive write is reproducible under truncation and visible to the re-read, which is why the two disagree here.

I checked that explanation rather than asserting it, because the obvious objection is that a cut inside the confirmation gap should have caught something. Both parts are measured and sit in `record.json` under `engineChecks`. The engine records a marker at the bar where its condition is true and does not move the recorded point when the script asks for an offset — markers land on exactly the bars the condition fires on — so the marker's value depends only on that bar and earlier, and is genuinely causal under truncation. The port's write, by contrast, lands on the pivot bar twelve bars after that bar closed; the write is present in both the full and the truncated run, so a rerun cannot observe that the bar ever held anything else. One method reads the final state twice; the other reads the same bar at two different times.

That is the practical difference. Truncation tests whether a program can reach the future. RepaintCheck tests whether a bar changed after you could have acted on it. Run both; neither one's silence covers the other.

## The audit I ran on my own port

Before publishing any of this I had a second model read the MQL5 source and the Pine port side by side and list every place they diverge. It found one that mattered. In my first version the write-back mode stored a hard-coded zero as the value at the close, so the verdict "the buffer repaints" was true by construction: the test could not have said anything else. The fix was to store a real read of the buffer at that moment, which is empty then and holds the swing later.

That fix is now enforced rather than remembered. The port plots the value it stored at each close under a fixed name, and the runner that produced the table above refuses to report a comparison when that plot is constant across bars: a hard-coded value announces itself as one number repeated five hundred times. The same runner rejects a variant whose input silently failed to apply, and two variants that produce the same stored series. I tested it against the defect it exists for. The correct port passes with no guard fired and every number in the table unchanged. The same file with `0.0` put back trips the guard on all three datasets and exits without reporting anything. What the control stores is 507 distinct prices on EURUSD, not one number written 517 times, and in write-back mode that plot is empty at every close, because that is when the swing is not yet in the buffer.

The same audit made me drop a sentence about the engine's `pivothigh` that I had written from memory and could not verify, and reword three claims that were stronger than the evidence. Two of its findings I rejected after testing them: the counts it expected near the cut were an artefact of the moving average's warm-up, not a hole in the comparison.

## What I would do with it

Three things, in order. Run the control first, every time, and distrust a non-zero result on a test series until the control reads zero — 0 is not a certificate of quality, it is the check that the counter can count. Treat a positive count as a disqualification of the *chart*: an indicator that rewrites a closed bar cannot be traded on that bar without lagging the signal, which is Chan's own remedy (pp. 58–59) and a different strategy from the one advertised. And read the count as a floor, because the mechanisms the port does not model all push it up.

The tool is small and it answers one question. That is what makes it useful. A seller who will not run it has told you something.

---

*Port, record, figures, audit and the runner: `hblink/strategy-reviews`, folder `repaint-check`. Source tool: Allan Ninal, RepaintCheck, mql5.com/en/code/80718. Bars and charts: MarketView Terminal. Doctrine: notebook "Secrets of the Trading Pros"; Chan, *Quantitative Trading*, ch. 3 pp. 58–59 and p. 67; López de Prado, *Advances in Financial Machine Learning*, ch. 11 p. 152 and ch. 14 pp. 203–205.*
