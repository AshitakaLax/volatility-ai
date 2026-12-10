# Judge: Risk Aversion versus Uncertainty Triage (D30)

**Verdict: marginal** (suggested marginal, not moved; confidence low; independent judge).

The mechanics are sound: causality passes on every asset and form, the adapter matches README.md
(cash while BEX uncertainty is above its trailing 80th percentile, 1.25 when risk aversion alone
is above its 80th, 1 otherwise), execution is next-close at 5 bps, and 17-19 switches a year is
enough activity. The inputs are the concern. The BEX indices are fixed-weight combinations of
same-day market data using the paper's loadings, read from the authors' current file. Loadings
fitted on a sample that overlaps the test can make earlier values look more prescient than they
were, and the folder has no point-in-time check.

The measured effect is weak and uneven. The median asset sits at the 67th percentile of the
exposure-matched null, no asset reaches the 80th, and the halves split: the broad equity indices
earn their skill in the first half, and TQQQ drops from the 67.5th percentile to the 10th. Against
buy-and-hold, the 25% cash cuts the median drawdown by 11 points for 3.9 points of CAGR, which is
mostly exposure. TQQQ fares worst: +19.9% vs +35.5% CAGR for 4 points less drawdown (29th
percentile). RSP's 23-point drawdown cut at the 73rd percentile is the best row. Form a (the 90th
percentile) is stronger in both halves, but the validity concern means it cannot lift the tier.

What would change it: recomputing the indices from point-in-time inputs. If form a's
second-half skill survives that, moderate would be in reach. If the first-half skill disappears,
the candidate is negligible.
