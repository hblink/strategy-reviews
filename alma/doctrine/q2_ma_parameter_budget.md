# Q2 — how many free parameters is a moving-average rule allowed?

**Question asked:** "What do the sources say about choosing or optimising moving-average
parameters, and about the risk of overfitting when a rule has several free parameters? Quote the
strongest passage with source and page, and say which source it comes from."

**Strongest passage, as returned:** Ernest P. Chan, *Quantitative Trading*, ch. 3 ("Data-Snooping
Bias"): *"As a rule of thumb, I would not employ more than five parameters, including quantities
such as entry and exit thresholds, holding period, or the lookback period, in computing moving
averages."*

Also returned: Chan on out-of-sample testing, sensitivity analysis and averaging across
parameter sets (ch. 3); Chan's Conditional Parameter Optimization (ch. 7); Hull on estimating the
EWMA decay by maximum likelihood (*Options, Futures, and Other Derivatives*, 9th ed., ch. 23);
López de Prado on purged K-fold cross-validation for tuning (*Advances in Financial Machine
Learning*, ch. 9).

**What this means for the review:** ALMA ships three free parameters — window, offset, sigma —
before any rule is attached to it. That is most of Chan's budget spent on the smoother, which is
why the defaults here are the authors' defaults and not fitted values, and why no optimisation
was run. An indicator with three knobs and no strategy has nothing to overfit *yet*; the risk
arrives the moment someone tunes 9/0.85/6 on the same bars they then measure on.

Full answer and 41 citations: `q2_ma_parameter_budget.json`.
