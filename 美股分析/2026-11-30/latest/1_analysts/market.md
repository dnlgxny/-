# .NDX Technical Analysis — As of Close 2026-11-30

**Data integrity note:** `get_verified_market_snapshot` returned `DATA_UNAVAILABLE` (vendor rate-limiting). All figures below come from the OHLCV series (`get_stock_data`) and the indicator tool outputs. They are consistent internally but are **not snapshot-verified**; treat exact levels as approximate until re-confirmed.

---

## 1. Price Context and Primary Trend Structure

`.NDX` closed at **27,065.43** on 2026-11-30 (open 26,890.69, high 27,191.74, low 26,853.86, volume 1.948B). The prior session (11-27) closed 26,726.39; the week's intraday low was **24,910.48 on 2026-11-20**, and 24,970.66 on 11-25.

Structure across the tool window:

| Reference | Value / Date | Relation to price |
|---|---|---|
| All-time-cycle high in window | 31,361.37 (intraday high, 2026-10-06); close peak 31,224.47 (10-06) | ~ −13.6% below (derived from tool data) |
| 10 EMA | 26,759.15 (11-30) | Price **above** by ~306 pts |
| 50 SMA | 28,958.22 (11-30) | Price **below** by ~1,893 pts |
| 200 SMA | 28,110.49 (11-30) | Price **below** by ~1,045 pts |
| 20-day Bollinger mid | 27,207.14 | Price marginally below |
| Bollinger lower | 25,453.80 | Far below — no longer breached |
| VWMA | 26,966.93 | Price marginally **above** |

**Key structural fact:** the 50 SMA (28,958) is now **above** the 200 SMA (28,110), but the 50 SMA has rolled over sharply from its 29,872 peak on 10-15 and is falling ~40–55 pts/day. The 200 SMA is still rising slowly (~+4–12 pts/day, 28,110 on 11-30 vs 28,074 on 11-20). The gap between the two averages is compressing: it was ~+2,150 on 11-20 and is ~+848 on 11-30. That is a classic **approaching bearish cross** setup — but no cross has occurred yet as of 11-30, and I won't claim one. Price has been continuously below the 200 SMA since roughly 11-05 (200 SMA 27,976 vs close 26,630 that day), i.e. a structural regime shift from uptrend to correction.

## 2. Momentum — Collapse and Nascent Repair

The MACD complex tells the most important story:

- **MACD** bottomed at **−832.16 on 2026-11-20** and has recovered to **−700.04 (11-30)** — three consecutive higher values (−830.66 on 11-25 → −777.55 on 11-27 → −700.04 on 11-30). This is the first sustained upward turn since the October top.
- **MACD signal** has flat-lined/rolled over: −726.16 (11-25) → −736.44 (11-27) → −729.16 (11-30).
- **Histogram turned positive: +29.12 on 11-30**, its first positive print since 2026-10-12 (+3.25). It went −195.01 (11-20) → −41.12 (11-27) → +29.12 (11-30). A bullish MACD histogram cross under a deeply negative MACD line signals **decelerating downside momentum**, not yet a trend reversal.

The previous positive histogram episode (09-18 to 10-12) preceded a peak MACD of +433; the subsequent negative episode produced the worst momentum reading in the data set. The current histogram is barely above zero, so it is a **tentative** signal highly vulnerable to reversal if price fails at the 27,200–27,500 area.

## 3. Oscillators — Oversold Reset, Not Overbought

RSI bottomed at **26.55 on 2026-11-20** and **27.00 on 2026-11-05** — both genuinely oversold. It has now recovered to **46.24** (11-30) from 41.99 (11-23): a sharp 5-day recovery that confirms sellers lost immediate control. At 46, RSI is neutral-to-slightly-weak, leaving ample room before overbought — meaning a short-term rally has "space" but also that the indicator gives no longer-term bullish confirmation. Note the 10-06 RSI high of **69.83** with price at 31,224 — overbought on the cycle peak, and price has not recovered since.

## 4. Volatility and Bands — Deceleration from a Volatility Spike

ATR has expanded dramatically: **~376 (10-01) → 445 (10-16) → 630 (11-06) → 875.68 peak (11-25) → 835.41 (11-30)**. Current ATR is ~3.1% of index value (835 / 27,065) — roughly double the September regime. Positions sized for September volatility are now at roughly 2× intended risk.

Bollinger bands have **flared and then begun to contract**: the upper band fell from 31,658 (10-08) to 28,960 (11-30) while the lower band fell from 28,818 (10-08) to 25,454 (11-30). The width (upper − lower) peaked around 11-05 (31,260 − 27,311 ≈ 3,949) and has narrowed slightly to ~3,507. Critically, **price is no longer tagging the lower band** — it printed 25,029 on 11-20 and 26,047 on 11-25 against a lower band of 25,596 / 25,381, i.e. intraday wicks below the band were rejected. That is a preliminary "failed breakdown" signal.

## 5. Volume — Passive-To-Forced Rotation Character

Volume spiked on downside days: **2.571B on 2026-11-05** (a −6.4% day from 28,437 to 26,630), 2.159B on 10-30, 2.139B on 11-20, and 2.380B on 11-23. Volume was comparatively light on 11-27 (0.98B) and re-expanded to 1.948B on the 11-30 up day — a favorable sign, but one day does not establish accumulation. VWMA (26,967) has been above price for weeks, which flipped on 11-30 (price 27,065 > VWMA 26,967) — a subtle indication that recent trades are occurring at or above the volume-weighted average cost, consistent with a shift in balance.

## 6. The Bull and Bear Case, Side by Side

**Bull case (tactical):**
- Higher lows held: 24,910 (11-20) and 24,971 (11-25) formed a shallow double bottom; both were rejected below the lower band.
- Price reclaimed the 10 EMA and VWMA in one session; MACD histogram positive.
- RSI off deeply oversold without having printed a lower low.
- ATR peaked at 875 (11-25) and is ticking down (835) — volatility receding alongside a bounce.

**Bear case:**
- Price is below both the 50 SMA and 200 SMA — institutionally significant levels.
- The 50/200 gap is closing and the 50 SMA is in a steep decline; a bearish cross is a live risk within days to weeks if price stalls.
- MACD remains deeply negative (−700); the histogram positive print is only 29 points — a single adverse session would revert it.
- Bollinger mid (27,207) and the 10/8-10-13 breakdown zone (30,500–30,800) are heavy overhead supply.
- Volume expanded on multiple declines, indicating distribution rather than a quiet pullback.

## 7. Actionable Levels and Trade Construction (derived from tool output)

| Level | Source | Interpretation |
|---|---|---|
| 27,191–27,200 | 11-30 high / Bollinger mid 27,207 | Immediate resistance; a close above confirms the MACD histogram cross |
| 27,760–27,900 | VWMA (11-06: 28,580; 11-11: 28,268), 11-12 closing area 28,289 | First meaningful supply shelf |
| 28,110 | 200 SMA | Regime line — reclaim flips the intermediate trend |
| 28,958 | 50 SMA | Major overhead; the bear case dies above here |
| 26,853 | 11-30 low | First support |
| 25,935–25,971 | 11-24 low / 11-25 low | Secondary support; double-bottom zone |
| 24,910–24,971 | 11-20 low / 11-25 intraday | Hard floor; break invalidates the bull case |

**Position sizing / stops:** with ATR 835, a 1.5×ATR stop from a long entry near 27,000 implies risk of ~1,250 pts (~4.6%). Options or futures size must be scaled to that, not to September's ~375 ATR regime. A stop below 24,900 (the double bottom) is the structural stop; a tighter tactical stop below 26,850 risks whipsaw in this volatility regime.

**Recommendation:** Treat this as a **tactical mean-reversion long off oversold, not a trend-following buy**. The momentum decay (MACD histogram → positive), RSI recovery, and failed lower-band breakdowns support a bounce toward the 200 SMA (~28,110). But the trend structure (price below 50/200 SMA, falling 50 SMA) argues against adding to core long exposure until price closes above the 200 SMA *and* the 50 SMA turns up. A valid sequence: (1) confirm a close above 27,207 with expanding volume; (2) add on a reclaim of 27,760–28,110; (3) reduce if the MACD histogram flips negative or price closes below 26,853.

---

## Summary Table

| Indicator | Latest value (11-30) | Signal | Weight |
|---|---|---|---|
| Close | 27,065.43 | Bounce day, +1.27% vs 11-27 close (derived) | — |
| 10 EMA | 26,759.15 | Price above — short-term bullish | Medium |
| 50 SMA | 28,958.22 | Price below, fast falling — bearish | High |
| 200 SMA | 28,110.49 | Price below, rising slowly — bearish regime | High |
| MACD | −700.04 | Improving from −832 (11-20) — bearish but repairing | High |
| MACD Signal | −729.16 | Rolling over — enabling cross | Medium |
| MACD Histogram | +29.12 | First positive since 10-12 — bullish trigger | High |
| RSI | 46.24 | Rebounded from 26.55 oversold — neutral/mildly bullish | Medium |
| ATR | 835.41 | Elevated (~3.1% of index); peaked 875.68 (11-25) | High (risk) |
| Bollinger Mid | 27,207.14 | Price just below — the pivot to watch | Medium |
| Bollinger Upper | 28,960.48 | Overhead; coincides with 50 SMA | Medium |
| Bollinger Lower | 25,453.80 | Undercut 11-20/11-25 then rejected — bullish nuance | Medium |
| VWMA | 26,966.93 | Price just above — improving participation | Low/Medium |

**Net assessment:** `.NDX` is in a **confirmed intermediate downtrend with an emerging short-term base**. Signals are mixed-to-improving on momentum and volatility, but trend structure remains bearish. Tactical long bias toward the 200 SMA (~28,110) with strict risk control; stand aside or defer bullish reallocation until a daily close above 28,110 and a rising 50 SMA.

*Caveat: the verified market snapshot was unavailable; any exact figure in this report should be re-verified before order execution.*