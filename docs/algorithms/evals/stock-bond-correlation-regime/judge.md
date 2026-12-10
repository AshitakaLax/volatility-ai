# Judge: Stock-Bond Correlation Regime (D41)

**Verdict: harmful** (suggested harmful, not moved; confidence low; independent judge).

**Why.** The screen is valid as far as the artifacts show. The causality audit passes on all
eight assets and three sets, and the adapter computes the README's rule: cash while the
63-session QQQ/TLT return correlation is above 0.25 and QQQ is more than 5% below its
63-session high. Execution is next close. Both inputs are prices, so the harness's
extra-series defect, which dropped non-positive values, does not touch them. Both harmful
gates are met: skill -60 and harm breadth 50%. TQQQ is the worst row: 9th percentile, CAGR
-4.9pp, max drawdown no better (-80.6% vs -81.7%). The 2022 bear went by without the flag,
and the few cash sessions fell on rebounds. RSP is at the 29th percentile, with -0.6pp of CAGR
and an unchanged drawdown.

**What holds it at low confidence.** The rule is rarely active: about 2 changes a year,
around 22 cash episodes over the window, and 1-2% of sessions out. At that exposure the
null's range is narrow and a handful of sessions decide the percentile. The harm sits in the
second half: first-half percentiles are 71-85 on the equity funds and second-half 2.5-23.5.
It also disappears on both variants (-1 and -5.5). That pattern points to an episode rather
than a property. The screen reads a 1.25x step widening as full cash, which overstates
whatever the engine form would do. These points argue for a milder tier, but low activity is
a validity concern, and the tier does not move up past one.

**What would change it.** It would rise to negligible if a re-screen on a longer window, with
more positive-correlation episodes, put the primary form back inside the null. It would leave
the harmful tier with higher confidence if a further such regime again cost the equity funds
their rebounds. Either way, the primary form gives no reason to throttle TQQQ or RSP.
