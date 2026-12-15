# Doctrine answers used by the review

One notebook, five questions, asked on 2026-12-15 and archived here exactly as returned.

- **Notebook:** "Secrets of the Trading Pros", NotebookLM id
  `a37e3fda-4f93-41f3-a357-b8c2fb794299`, 19 sources.
- **Sources it holds:** Coulling, *A Complete Guide to Volume Price Analysis*; Minervini,
  *Trade Like a Stock Market Wizard*; Minervini's own ruleset document; López de Prado,
  *Advances in Financial Machine Learning*; Bailey & López de Prado, *The Deflated Sharpe
  Ratio*; Bailey, Borwein, López de Prado & Zhu, *The Probability of Backtest Overfitting*;
  Manning, *Proven Chart Patterns*; Chan, *Algorithmic Trading*; Hull; Natenberg; Profit King,
  *How To Read Price Action Chart*; and the remaining VPA and pattern texts.
- **Citations:** each JSON carries the answer text, the question as asked, and the full
  `references` array with the notebook's own `cited_text`, source id and character offsets —
  so a passage quoted in the review can be traced back to the page it came from without
  trusting this repository.

## The five questions

| File | Question, in the words used | Answer length | Passages cited |
| --- | --- | --- | --- |
| [q1_breakout_confirmation.json](q1_breakout_confirmation.json) | What do the sources say about entering on the break of an inside range inside a larger range — the rule, author, chapter, quoted passage? | 6,551 chars | 20 |
| [q2_risk_reward.json](q2_risk_reward.json) | Where is a minimum reward-to-risk stated, where does the stop belong relative to the pattern, and what is said about a setup's probability before it triggers? | 8,120 chars | 26 |
| [q3_volume_confirmation.json](q3_volume_confirmation.json) | What volume behaviour confirms a breakout of a narrow range, and what volume behaviour marks a failed one — quoted with page numbers? | 6,724 chars | 19 |
| [q4_pattern_failure_rates.json](q4_pattern_failure_rates.json) | What do Manning and the chart-pattern sources say about how often breakouts fail, about false breakouts, and about projecting a target from range height? | 6,640 chars | 14 |
| [q5_backtest_rigour.json](q5_backtest_rigour.json) | What must a single-instrument barrier test with a few dozen to a hundred labelled events report, and what makes such a test overfit? | 8,435 chars | 40 |

## How they were used

The answers were read before the study was designed, and each one that bears on the script
became a question the measurement had to answer:

- **q2** fixed the break-even arithmetic. Minervini's floor of 1:1 net of costs and his stated
  aim of 2:1 to 3:1 set the standard the script's default 0.2–0.4:1 geometry is measured
  against, and his percentage stops are the alternative to the script's far-side stop that the
  `past the 1` variant approximates.
- **q1 and q3** supplied the confirmation rule the script does not have. Coulling's demand for
  above-average, rising volume on a congestion break is the hypothesis the volume overlay
  tests — and the overlay is reported as it came out, including where it contradicts him.
- **q4** returned a negative result that matters: no source in the notebook gives a breakout
  failure rate, and Manning is slides without prose. The failure rate is therefore measured,
  not cited, and the review says so rather than borrowing a number.
- **q5** dictated the reporting. Every variant tried is published in `sensitivity.csv`, N is
  stated, and PSR and DSR are computed over that N; a study that hid its other eight readings
  would be exactly the file-drawer problem the PBO paper names.

None of these answers is treated as evidence about this script. They are the standard the
script's own arithmetic is held to; the numbers that decide the verdict come from the study
record next door.