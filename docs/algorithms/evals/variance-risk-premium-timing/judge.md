# Judge: Variance Risk Premium Timing (D18)

**Verdict: harmful** (suggested harmful, not moved; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

Re-entering only while the variance risk premium is positive is in the market 99% of the time, and the 1% it sits out has been costly: the median asset lands at the 3rd percentile of an exposure-matched null, TQQQ and SPY at the 0th, RSP at the 2nd. The primary changes only about 2.3 times a year (roughly 11 spells in ten years), too few to trust its percentile alone. But the two variants change 23-26 times a year and are harmful too: long only while VRP is above its median scores -71, and 1.25 lots while VRP is high scores -62, deepening TQQQ's drawdown to -85%. VRP read this way has the wrong sign for the project throughout 2017-2026.

The audit passed, but on only 6 cuts per asset.

## What would change it

A longer VRP history (the HAR leg needs 5-minute variance, available from 2016 here) in which the variants return to the null would move it to negligible.
