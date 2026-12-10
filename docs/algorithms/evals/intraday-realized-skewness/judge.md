# Judge: Intraday Realized Skewness (D15)

**Verdict: harmful (suggested harmful, not moved), confidence low.**

The run is valid. Causality passes on all eight assets and all three forms, with 120 cuts from
2017 to 2026. The adapter computes the pre-registered rule: 5-day pooled realized skewness,
or the 1-day value for form a, against its trailing 85th or 90th percentile, with the
threshold excluding the current day and no future row read. Execution is next_close at 5 bps.
On the primary form the median asset sits at the 37.5th percentile of the exposure-matched
null, exactly on the harmful line. The picture is split. RSP, IWM and SPY beat the null
(90-98th percentile), RSP and IWM in both halves. QQQ, TQQQ and AAPL beat it in 2017-21 and
fall well below it from 2022, and GLD sits at the 1st percentile throughout. The 1-day variant
flips to +32 and the 90th-percentile variant falls to -39.

Why it stays harmful: two of the three pre-registered forms are at or below -25. On TQQQ the
rule costs 7.8pp of CAGR with a slightly deeper drawdown (Calmar 0.33 vs 0.43). An upward move
is also barred by a validity concern. Next-close execution holds each flag from the second
session after the reading, and the primary's cash spells last about 2.8 sessions, so a
material share of every flag is measured a session late.

What would change it: a re-run with opens (next_open) that keeps the RSP and IWM effect and
lifts the Nasdaq names to the null would justify negligible or better. Until then the
candidate stays reference_only.
