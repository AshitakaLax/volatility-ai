# Judge: Bipower Continuous-Volatility Regime (D20)

**Verdict: negligible** (suggested negligible, not moved; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

A regime on the 10-session mean of sqrt(bipower variation) is indistinguishable from, or slightly worse than, random timing at the same 52% exposure: median 39th percentile, skill -21.5. The total-RV control does no worse (-7.5), so the jump-robust part of the measure is not adding information. Both readings did well in 2016-2021 (the 2020 crash; equities at the 60th-96th percentile) and poorly in 2022-2026 (4th-58th). The drawdown cuts against buy-and-hold (TQQQ -75% against -82%) come from being out half the time and cost 9 points of CAGR on the median asset; RSP is at the 24th percentile.

The audit passes on 120 cuts per asset and set.

## What would change it

An engine study, with the regime's own debouncing, in which BV beats NATR(14) on TQQQ in both halves would lift it.
