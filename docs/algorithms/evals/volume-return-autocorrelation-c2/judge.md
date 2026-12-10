# Judge: Volume-Return Autocorrelation c2 (D23)

**Verdict: harmful** (suggested harmful, not moved; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

Stepping out after a high-volume QQQ down day when the trailing c2 says volume predicts continuation does far worse than random timing at the same 96% exposure: QQQ at the 0th percentile, AAPL 2, TQQQ and SPY 4, IWM 11, and the same picture in both halves and with a 126-session c2 (-88). On TQQQ it costs 9.6 points of CAGR and deepens the drawdown. The sessions after heavy-volume selling have been good ones, and the rule sits them out.

Two notes. Under next-close execution these one-session flags take effect a session later than the engine's pause would, so the screen measures the second session after the down day. And the audit ran 6 cuts per asset (the code reads only data through D). Neither is likely to reverse a sign this consistent.

## What would change it

A re-run aligned to the session the engine acts on, in which the equity percentiles return toward 50, would move it to negligible.
