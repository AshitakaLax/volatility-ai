# Judge: Funding-Liquidity Spread Gate (D40)

**Verdict: moderate** (suggested moderate, not moved; confidence medium; independent judge).

Causality passes on every asset and all four forms. The adapter matches README.md: cash while
the funding-stress series is above its trailing 85th percentile and higher than five sessions
earlier, or, in form b, long while it is below its trailing median. Execution is next-close, and
12-14 switches a year is enough activity. One validity concern stands. The primary reads OFR's
funding sub-index from today's download, a model-built index the folder does not show
point-in-time. Form c checks it with inputs that are not a model estimate (the published
commercial-paper minus bill spread, stamped next day). It was added after the first run, but it
agrees and is stronger (skill +58).

The effect is timing, and it is on the instruments the owner trades. TQQQ sits at the 94th
percentile of the exposure-matched null and RSP at the 90th, both in both halves. TQQQ's drawdown
falls from -81.7% to -68.1% with CAGR unchanged (+35.4% vs +35.5%), and RSP's from -59.9% to
-51.4% with CAGR unchanged. Across the core assets the median sits at the 66th percentile and
consistency is 69%, but AAPL is harmed (2.5th) and GLD gets nothing. The SOFR form's high score
comes from 2019-2022 alone and should not be quoted.

What would change it: evidence that the OFR history is stable, or an engine study where form c
holds on TQQQ and RSP. Either removes the concern that stops a move to strong. If the primary
were found to depend on revised values while form c weakened in the engine, marginal would fit
better.
