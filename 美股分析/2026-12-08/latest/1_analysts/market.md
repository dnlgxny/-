# .NDX Technical Analysis — As of 2026-12-08

**Data-verification note:** `get_verified_market_snapshot` returned DATA_UNAVAILABLE (vendor rate limiting) for 2026-12-08. All figures below come from the `get_stock_data` CSV and `get_indicators` outputs; they are internally consistent but **not** independently snapshot-verified. Treat exact levels as best-available, not authoritative.

## 1. Price structure and the dominant trend
The last five sessions show a sharp break in the short-term uptrend that had developed off the November trough:

| Date | Open | High | Low | Close | Volume |
|---|---|---|---|---|---|
| 2026-12-02 | 27,374.31 | 27,511.23 | 27,202.12 | 27,367.55 | 1.119B |
| 2026-12-03 | 27,307.98 | 27,747.08 | 27,260.34 | 27,610.99 | 1.334B |
| 2026-12-04 | 27,119.58 | 27,274.09 | 26,791.54 | 26,895.39 | 1.376B |
| 2026-12-07 | 26,565.42 | 26,635.73 | 26,342.65 | 26,454.18 | 1.547B |
| 2026-12-08 | 26,560.38 | 26,785.72 | 26,456.17 | 26,691.38 | 1.322B |

From the 2026-12-03 close of 27,610.99 to the 2026-12-08 close of 26,691.38 the index fell **919.61 points (-3.33%)** across three sessions, with volume expanding on the two down days (1.38B and 1.55B vs. 1.12–1.33B earlier). 2026-12-08 was a modest rebound close (+237.2 vs. 12-07) but it stalled below the 12-07 open (26,565) — actually closing above it, but failing to reclaim the prior session's high (26,635.73) by a wide margin... more precisely: 12-08's high of 26,785.72 exceeded 12-07's high, yet the close of 26,691.38 leaves the index ~1.7% below the 12-04 closing range. Read it as a weak, inside-plus bounce rather than a reversal confirmation.

**The critical structural fact:** price is now far below every major moving average:
- close_200_sma: **28,178.95** — price is ~1,487 points (-5.3%) below it
- close_50_sma: **28,548.11** — falling every session (29,753 on 11-03 → 28,548 on 12-08), confirming the intermediate downtrend is intact and still steepening downward
- close_10_ema: **26,903.42** — price is ~212 points (-0.8%) *below* the 10-EMA, and the EMA has turned back down after flattening on 12-03/12-04

The 50-SMA sits **above** the 200-SMA (28,548 vs. 28,179), but the gap has compressed from ~1,800 points on 11-03 to ~370 points on 12-08. A 50/200 death cross is approaching within days-to-weeks if the current glide continues — a medium-term bearish confirmation signal worth monitoring.

## 2. Momentum
- **MACD** improved materially off its November low: -832.16 on 2026-11-20 → -432.49 on 2026-12-03 → -427.34 on 2026-12-08. The MACD line remains below zero, so momentum is still negative in absolute terms, but the recovery shows the downtrend's rate of change decelerating.
- **MACD signal** (macds) has fallen continuously to -525.61 on 12-08. Because the MACD line (-427.34) is **above** its signal (-525.61), a bullish MACD crossover already occurred during the November-to-December recovery — historically the precursor to the rally into 12-03. However, note the **histogram is narrowing again**: the MACD-to-signal gap was 104 points on 12-03 (-432.49 vs -618.83), 160 on 12-04, 114 on 12-07, and only **98 on 12-08** (-427.34 vs -525.61). Momentum is rolling over from a still-sub-zero base — a weak, fragile setup.
- **RSI** at **44.38** on 12-08, down from a cycle high of 50.26 on 12-03 and from 49.51 on 12-01. RSI never exceeded 50 during the entire recovery. In November RSI printed 26.5 on 11-20 and 27.0 on 11-05 — two oversold readings. The pattern is textbook for a bear-market bounce: RSI rallies into the high-40s/low-50s, fails, and turns down. No positive divergence is visible in the recent data.

## 3. Volatility and risk
- **ATR** peaked at **875.68** on 2026-11-25 and has since declined to **716.19** on 12-08 — still extraordinarily elevated (roughly 2.7% of index value). Stop distances must reflect this: a 1x-ATR stop near 26,691 would sit at ~25,975, below the Bollinger lower band.
- **Bollinger middle (boll)** at **27,027.57**, falling steadily (29,626 on 11-03). Price (26,691.38) is ~336 points below the middle band — on the bearish side of the 20-SMA mean.
- **Bollinger lower band** at **25,478.27**. Price sits in the lower third of the band envelope; the bands have contracted modestly (upper band implied at ~28,577 from the 27,027.57 middle and 25,478.27 lower, i.e. roughly symmetric), so a squeeze-breakout setup may be forming. A daily close below 25,478 would be a significant downside expansion signal.

## 4. Volume confirmation
**VWMA** at **26,655.69** is essentially coincident with the 12-08 close of 26,691.38 (+36 points). This is notable: unlike the moving averages, VWMA fully reflects the heavy-volume selling of 12-04 to 12-07. Price closing marginally *above* VWMA suggests the volume-weighted cost basis of recent buyers is roughly at current price — no confirmation of a breakout in either direction. If price fails to hold above 26,655, the volume-weighted crowd is underwater, historically a bearish tell.

## 5. Indicator selection rationale
Chosen 8: close_200_sma, close_50_sma, close_10_ema, macd, macds, rsi, atr, boll + boll_lb (treated as one Bollinger pair), vwma. Rationale — the market is in a confirmed downtrend with elevated volatility. I need (a) trend hierarchy across three timeframes (200/50/10), (b) momentum inflection detection (MACD/MACD signal pair, because the crossover is the key swing signal right now), (c) an overbought/oversold oscillator to test whether the bounce is exhausted (RSI), (d) volatility for risk sizing (ATR), (e) envelope context to spot squeeze/breakout (Bollinger middle + lower), and (f) volume-adjusted price to validate whether buyers are actually stepping in (VWMA). I excluded macdh (redundant with the MACD/signal pair I already use to compute the gap), boll_ub (the symmetric band can be derived from middle ± lower), and stochrsi (overlaps with RSI).

## 6. Actionable interpretation
1. **Bias: bearish-to-neutral.** Trade with the trend, not the bounce. All long-term and medium-term averages (200-SMA 28,178.95, 50-SMA 28,548.11) sit well above price and are falling; the 50/200 cross is compressing toward a death cross.
2. **Key resistance to watch:** 27,027.57 (Bollinger middle / 20-SMA) and 28,178.95 (200-SMA). A close above 27,028 would be the first meaningful sign of trend repair; anything below it is a lower-high.
3. **Key support:** 25,478.27 (Bollinger lower band) with the cycle low region near 26,342.65 (12-07 low) and 26,456.17 (12-08 low) as immediate near-term floors. A daily close under 26,342 would likely trigger a test of the lower band.
4. **Risk sizing:** at 716 ATR, a 2-ATR stop is ~1,432 points (~5.4% of index) — size positions at roughly half the exposure you'd use in a normal-volatility regime.
5. **Momentum tripwire:** the MACD line remains below zero with the histogram narrowing (-427.34 vs -525.61, gap 98 and contracting). Watch for the MACD to cross back below its signal — that would confirm the 12-03 bounce failed and re-open the downside.
6. **Confirmation trigger:** the VWMA-at-price juncture (26,655.69) is the volume crowd's break-even. Failure to hold it favors shorts; a decisive reclaim of the 20-SMA favors a neutral stance and possible tactical longs.

## Key Points Summary

| Category | Indicator | Value (2026-12-08) | Signal / Interpretation |
|---|---|---|---|
| Long-term trend | close_200_sma | 28,178.95 | Price ~5.3% below; long-term trend broken |
| Medium-term trend | close_50_sma | 28,548.11 | Falling daily; 50/200 gap compressed to ~370 pts, death cross approaching |
| Short-term trend | close_10_ema | 26,903.42 | Turned back down; price below it — short-term trend bearish |
| Momentum | macd | -427.34 | Below zero (bearish) but recovered from -832 (11-20) |
| Momentum signal | macds | -525.61 | MACD above signal (bullish cross intact) but gap narrowing to 98 |
| Overbought/oversold | rsi | 44.38 | Failed at ~50 in the bounce; rolling over, no divergence |
| Volatility / risk | atr | 716.19 | Extremely elevated (~2.7% of index); size down, wide stops |
| Envelope basis | boll (20-SMA) | 27,027.57 | Price below middle band; bandwidth contracting (squeeze forming) |
| Envelope lower | boll_lb | 25,478.27 | Key downside target/breakdown trigger |
| Volume-adjusted | vwma | 26,655.69 | Price just above it — neutral, no volume confirmation either way |
| Price (last close) | — | 26,691.38 | -919.61 (-3.33%) from 12-03 close of 27,610.99 over 3 sessions |
| Bias | — | Bearish-to-neutral | Favor trend-following shorts; require close >27,028 to reconsider longs |

**Caveat:** The verified market snapshot was unavailable at analysis time; all levels are from the indicator tool outputs and should be re-verified before execution.