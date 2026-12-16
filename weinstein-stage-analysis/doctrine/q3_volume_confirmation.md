# q3_volume_confirmation

**Question.** What volume behaviour must accompany a breakout or pivot buy? Quote the thresholds: how far above average volume, over what lookback, and what volume pattern marks supply drying up inside the base. Cover Coulling and Minervini with chapter or page references.

**Notebook.** a37e3fda-4f93-41f3-a357-b8c2fb794299

## Answer

### Mark Minervini (*Trade Like a Stock Market Wizard*)

All of the following comes from **Chapter 10** of *Trade Like a Stock Market Wizard* (specifically the sections *"The Volatility Contraction Pattern," "What Does Volatility Contraction Tell Us?," "Detecting Overhead Supply," "Volume at the Pivot Point,"* and *"Extrapolating Volume Intraday"*), except where noted as coming from our own summary file, **`MINERVINI-RULESET.md`**.

* **Breakout / Pivot Buy Volume Behavior:**
  * You buy when the stock breaks above the **pivot buy point** (the high of the final, tightest contraction) on **expanding / increasing volume**—described as a *"noticeable increase in volume"* or *"stronger than usual volume"* [1-4].
  * After the breakout, volume should expand over several days at the start of the move, contract on any normal pullback/reaction, and expand again as the stock moves back into new highs [5-7].
* **Threshold Above Average Volume & Lookback Period:**
  * **Breakout threshold:** Minervini does **not** state a fixed mechanical percentage threshold (such as a specific percentage above average) for the breakout bar; this requirement is **discretionary** rather than mechanical [1, 2, 4]. In *"Extrapolating Volume Intraday"* (Chapter 10), he gives an illustrative example where trading half of a 1-million-share average daily volume in the first two hours extrapolates to **300% to 400% (or more) of average daily volume** for the full day [4]. In chart annotations, he labels qualifying breakouts as showing a *"Well Above Average Volume Increase"* (Figure 10.25) or *"Huge Volume on Breakout"* (Figure 10.39) [8, 9].
  * **Lookback period:** In *"Volume at the Pivot Point"* (Chapter 10), Minervini explicitly uses the **50-day average** as his volume benchmark when checking that volume has contracted on the final pullback [10]. He does not specify a separate lookback period for the breakout bar itself.
* **Supply Drying Up Inside the Base:**
  * Inside a Volatility Contraction Pattern (VCP), price volatility contracts from left to right across **2 to 6 contractions** (typically **2 to 4**), with each successive pullback roughly **half** the depth of the prior one [11, 12].
  * As weak hands are absorbed, **volume contracts significantly** during the tightest price areas on the right side of the base [2, 13, 14].
  * Specifically, on the final contraction forming the pivot point, **volume must drop below the 50-day average**, with **at least one or two days of extremely low volume**—often drying up to almost nothing or near the lowest volume level in the entire base (or since the advance began) [2, 10].
* **What our own summary document says (`MINERVINI-RULESET.md`):**
  * In `MINERVINI-RULESET.md` (which we wrote ourselves as an engineering blueprint summarizing *Trade Like a Stock Market Wizard*, citing printed **pp. 198–203 / PDF pp. 213–218**, and specifically **p. 203 / PDF p. 218**), we record that volume contracts along with price so the tightest right-side segment shows volume drying up—ideally to the lowest levels since the advance began—and the trade is triggered above the pivot on expanding volume [15, 16].
  * In our own implementation logic in `MINERVINI-RULESET.md`, we operationalize the base contraction check by testing whether volume in the final tight segment is **below the base average**, rather than coding a fixed breakout-volume percentage threshold [17].

---

### Anna Coulling (*A Complete Guide To Volume Price Analysis*)

* **Breakout Volume Behavior:**
  * In **Chapter Seven (*"Support And Resistance Explained"*)** and **Chapter Eleven (*"Putting It All Together"*)**, a valid breakout from a congestion/base region (either above resistance or below support) must show a clearly defined candle close beyond the barrier accompanied by **strong, well above average, and rising volume** (continuing over the next few bars as the market pulls away) [18-22].
  * In **Chapter Ten (*"Volume Price Analysis Examples"*)**, Coulling distinguishes between normal breakouts—which only require **steady, rising, above-average volume** rather than "explosive" volume—and **gap-up breakouts**, which should be accompanied by volume **well above average or ultra high** [23].
  * A breakout on **low volume** is treated as an **anomaly** and a classic insider **"trap up move"** or **"fake out"** [19, 24]. If the market pulls back to test the broken ceiling or floor after a valid breakout, volume on the pullback should be **low or falling** before rising again as the trend resumes [18, 20, 21].
* **Threshold Above Average Volume & Lookback Period:**
  * Coulling does **not** specify any numeric percentage threshold above average volume or any fixed lookback period (such as a 20-day or 50-day moving average).
  * Her method is **explicitly discretionary and relative** rather than mechanical:
    * In **Chapter Four (*"Volume Price Analysis - First Principles"*, Principle No. 3: *"It's All Relative"*)**, she explains that volume is judged **relatively** by visually comparing the current bar against preceding bars in the same timeframe to classify it as low, average, high, or very high [25, 26].
    * In **Chapter Six (*"Volume Price Analysis - The Next Level"*)** and **Chapter Eleven (*"Putting It All Together"*)**, she states that VPA is **"an art and not a science"** and **"all subjective"** [27, 28], and in **Chapter Seven** she notes there is **"no hard and fast rule"** for how much "clear water" is needed on a breakout [18].
* **Supply Drying Up Inside the Base:**
  * In **Chapter Five (*"Volume Price Analysis - Building The Picture"*)**, **Chapter Six**, **Chapter Ten**, and **Chapter Eleven**, insiders absorb selling during accumulation with **high or extremely high volume** (e.g., stopping volume and buying climaxes) [29-31].
  * Once in congestion, volume drops to **low / well below average** [32]. Before launching the uptrend, insiders execute one or more **low-volume tests** (marked by a probe down into a prior heavy-selling zone that recovers and closes on **low volume**, as in Figures 5.12 and 5.13) [33-38].
  * A **low-volume test** confirms that residual selling pressure ("supply") has been absorbed and the market is ready to break out, whereas a **high-volume test** signals that sellers are still present and further "mopping up" is required [31, 34, 36-38].

---

### Side-by-Side Summary

| Dimension | Mark Minervini (*Trade Like a Stock Market Wizard*, Ch. 10) | Anna Coulling (*A Complete Guide To Volume Price Analysis*) |
| :--- | :--- | :--- |
| **Breakout / Pivot Volume** | Expanding / stronger-than-usual volume as price crosses the pivot [1, 2, 4] | Strong, well above average, and rising volume on a clear close beyond congestion (Ch. 7, 11) [19, 20, 22] |
| **Breakout Threshold** | No fixed percentage rule (discretionary; gives 300%–400% intraday extrapolation example) [4] | No numeric threshold (explicitly subjective/relative; "above average" for normal breakouts, "well above average / ultra high" for gap-ups, Ch. 4, 6, 10) [23, 25, 27] |
| **Lookback Period** | **50-day average** for checking base contraction [10]; none specified for breakout bar | None specified; relative comparison to recent bars on the chart (Ch. 4) [25, 26] |
| **Supply Drying Up in Base** | Price & volume contract left-to-right across VCP; final contraction below 50-day average with 1–2 days near lowest base volume [2, 10, 13] | Congestion volume drops below average, confirmed by **low-volume tests** into prior selling zones (Ch. 5, 6, 10, 11) [32, 34, 35, 37] |

🔍 If you'd like, we can also check how these discretionary volume rules compare against the quantitative backtesting or price-action sources in your notebook.

## References (38)

- [1] source fbf166b5 — rallied once again, this time to just above $17 a share, and then it pulled back to below $16, a much tighter price range of about 8 percent. At this point, I began getting interested in the stock.Fin
- [2] source fbf166b5 — What Does Volatility Contraction Tell Us?If a stock is under accumulation, a price consolidation represents a period when strong investors ultimately absorb weak traders. Once the “weak hands” have be
- [3] source fbf166b5 — Figure 10.32 New Oriental Education (EDU) 2007Stock emerged from a VCP set-up in April 2007. Note the extreme price and volume contraction which established the pivot point and line of least resistanc
- [4] source fbf166b5 — After the last narrow contraction in a VCP pattern on light volume, ide- ally you want to see an upward move in the making on stronger than usual volume. Let’s say that a stock normally trades 1 milli
- [5] source fbf166b5 — Netflix illustrates a successful breakout coming out of a 27W 27/7 3T VCP setup. You can see the pullbacks are five and seven days, respectively, and the stock subsequently moves right back into new h
- [6] source fbf166b5 — At the beginning of the move, volume should expand over a number of days.Prices generally should move upward for a few days with little resistance.Figure 10.44 Stryker Corp. (SYK) 1995In January 1995,