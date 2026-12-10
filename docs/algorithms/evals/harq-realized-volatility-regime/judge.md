# Judge: HARQ Realized-Volatility Regime (D16)

**Verdict: harmful** (suggested harmful, not moved; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

Replacing the regime measure with the square root of the HARQ forecast, read as long while it is below its 100-session median, does worse than random timing at the same 51% exposure: median 32nd percentile, skill -35.5, with RSP (5), IWM (3) and GLD (10) at the bottom. The plain HAR control scores +12, but only because of 2017-2021 (93rd-100th percentile on equities); in 2022-2026 it falls to the 4th-21st (AAPL 47). The quarticity term makes a half-period effect worse. The drawdown cuts against buy-and-hold (TQQQ -75% against -82%, 81 of 104 corrections improved) come from being out half the time, at a cost of 13 points of CAGR on the median asset.

Two validity notes, neither enough to change the reading: the audit ran only 6 cuts per asset (the code fits on completed targets only), and the screen's regime flips about 51 times a year because it has none of the engine's debouncing.

## What would change it

An engine study with the real regime (min_hold, bear filter) in which HARQ beats NATR(14) on TQQQ and RSP would be the only route up.
