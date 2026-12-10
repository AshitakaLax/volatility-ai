# Judge: Higher-Moment Tail-Risk Sizer, SKEW proxy (D10)

**Verdict: marginal** (suggested marginal, not moved; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

Shrinking exposure to 0.75 while Cboe SKEW is above its trailing 75th percentile beats an exposure-matched null on the median asset (61st percentile, skill +22), with RSP (84) and IWM (82) the only assets past the 80th. The sign is stable: both variants score +24 and +29.5, and 69% of asset-halves beat the null. But the size is small (uplift +0.003 Calmar, CAGR -0.7pp and drawdown +2.2pp against buy-and-hold on the median asset), and the effect fades in the second half (TQQQ 56 then 17, QQQ 68 then 31).

On TQQQ it is at the 25th percentile: a 2.8-point CAGR cost for half a point of drawdown. The audit passes on 120 cuts per asset and set; activity is 27-31 changes a year. Nothing here argues for a move.

## What would change it

A larger effect on TQQQ, or an engine study showing RSP's drawdown benefit survives at matched exposure, would lift it. A re-run where the second-half decline continues would drop it to negligible.
