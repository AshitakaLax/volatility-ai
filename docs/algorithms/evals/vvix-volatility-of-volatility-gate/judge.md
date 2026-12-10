# Judge: VVIX Volatility-of-Volatility Gate (D9)

**Verdict: marginal** (suggested marginal, not moved; confidence low). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

The primary form, cash while VVIX is above its trailing 80th percentile, beats an exposure-matched null on the broad equity indices (RSP 95th percentile, IWM 87, SPY 76, QQQ 68) but not on TQQQ (16), TLT (16) or GLD (4), so its skill of +34 falls just short of the moderate breadth gate. Fewer than half the asset-halves beat the null (44%), and the equity skill sits mostly in 2007-2016: QQQ drops from the 89th percentile to the 10th. On TQQQ, whose window starts in 2011, the pause costs 15.6 points of CAGR and deepens the maximum drawdown (-86.4% against -81.7%).

Against that, variant b (long only while VVIX is below its trailing median) scores +73.5 with both halves above the null on every broad equity index, so VVIX's level does carry information; the 80th-percentile pause is a weak way to use it. The two balance and the suggested tier stands. Validity is clean: causality passes on 120 cuts per asset and set, next-close execution, 5 bps.

## What would change it

A pre-registered engine study of the below-median reading on TQQQ and RSP, with min_hold debouncing, is the evidence that could move VVIX up. Evidence that the primary's equity skill does not survive outside 2008 would move it down.
