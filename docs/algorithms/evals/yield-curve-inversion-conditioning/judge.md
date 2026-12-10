# Judge: Yield-Curve Inversion Conditioning (D42)

**Verdict: harmful (suggested harmful, not moved), confidence low.**

The run is valid and fresh. Causality passes on every asset and form (120 cuts, from 1982 on
AAPL). The adapter is the pre-registered rule, cash while the FRED 10y-3m (or 10y-2y) spread
is negative, with no window and no future row. It is the first screen in which the
inversions exist at all, because the series loader now keeps negative values instead of
dropping them. The weakness is the number of independent decisions. The flag changes about
three times a year, but those changes are flickers inside a few long inversions, and on SPY's
33-year window it touches only six QQQ correction windows.

Why harmful: the median asset sits at the 36.5th percentile (skill -27). The owner's
instrument shows the clearest harm. TQQQ is at the 6.5th percentile, and its CAGR drops from
39.3% to 26.3% with a slightly deeper drawdown. The rule caught the 2024 and 2025 corrections
(+37 and +40 points of excess) but sat in cash through most of the advance during the
2022-24 inversion. CAGR is below buy-and-hold on all eight assets. The halves disagree (TQQQ
86 then 5), so the thin episode count is a real validity concern, and it rules out the
upward move the borderline skill might otherwise invite.

What would change it: nothing in this window. A test on more inversion episodes (the longest
histories) that showed timing skill would be needed to lift it, and the candidate should
stay reference_only.
