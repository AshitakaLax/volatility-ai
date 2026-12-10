# Judge: Two-Factor Range-Based Volatility Regime (D35)

**Verdict: negligible (suggested marginal, moved down one step), confidence medium.**

This run follows the fix that makes the model wait for 250 real observations from the
QQQ range series' first value. It is in effect: every asset, including those with history
long before 2016, shares the 2017-05-25 start and the same 22 changes a year. Causality
passes, but on 3 cuts instead of 120, a pre-registered concession to the refit cost. Reading
the code, the persistent factor is causal by construction. Parameters are fitted only on
sessions before each refit and the states are filtered, not smoothed. The regime reading is
the pre-registered one: long while the factor is below its 100-session median.

Why negligible: the +26 is an average of two opposite halves. From mid-2017 to early 2022
the equity funds beat nearly every null placement (median 98.5th percentile). From 2022 on
they trail it (median 18.75th; RSP 2.5, SPY 8.5). Consistency is 44%, and the rolling-fit
variant shows the same split. An effect that lives in one half is an episode, which is the
judge's reason to move down one step. The total effect is not what the project wants either.
On TQQQ the drawdown falls from -81.7% to -72.3% and every correction improves, but CAGR
loses 7.1pp and Calmar ends below buy-and-hold. RSP loses 7.1pp of CAGR. Those gains are
largely the exposure: half the time in cash, in the high-volatility half.

What would change it: a second half that agreed with the first, on a longer high/low history
or a later re-run with more data, with the audit run on tens of cuts. Until then it gives no
reason to replace the incumbent regime measure.
