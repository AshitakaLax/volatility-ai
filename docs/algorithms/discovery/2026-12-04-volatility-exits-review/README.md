# Discovery batch 2026-12-04-volatility-exits-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill's
triage, from an `algo-research` request, on 2026-12-04. Ledger entries:
[§8D](../../../algorithm_ledger.md#8d-discovery-batches).

## The question

**Aspect:** exit

The owner attached an outside brief, "Volatility Exit Strategies for volatility-ai", proposing
four exits that fit the rules: two regime exits (absorption ratio, financial turbulence) and two
profit-only exits (an Ornstein-Uhlenbeck optimal take-profit and an upside-only ATR target). The
question: which the catalog lacks, and whether any would improve the one exit allowed below cost
(the regime exit) or the per-lot take-profit. This is a review of a supplied list (Lead mode). Its
searches verified the brief's sources and looked for each one's critique.

## Already in the catalog

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| Financial turbulence regime exit (Kritzman & Li 2010) | A2 (built: `research/strategies/turbulence_regime.py`, `tools/leverage_stepdown.py --regime turbulence`; unmeasured) | yes: the full citation |
| Ornstein-Uhlenbeck optimal take-profit (Leung & Li 2015) | RK75 (OU spread trading; Bertram's analytic thresholds), C-MR2; `research/strategies/mean_reversion.py` half_life | yes: Leung & Li, Huang & Wang |
| Upside-only ATR target | the `vol_scaled_target` sell policy (`research/composition/exit_library.py`, unmeasured), listed as a variant on RK38's page; RK38 ⏳ as a profit-only trail; V10 | yes: Kaminski & Lo, Glynn & Iglehart |
| Price stops, trailing stops, chandelier exits (rejected by the brief) | RK38 ⛔ as a stop, C-X2 | yes: Kaminski & Lo |
| End-of-day flatten (rejected by the brief) | C-X2 ⛔ (loss-realising) · 🧪 (profit-only) | no |
| Drawdown governor and 10-month MA (called equivalent by the brief) | RK23, RK17 | no |

## Summary

Four candidates screened. One is new: **D4, the absorption-ratio regime** (brief,
`worth_testing`). It is a market-structure trigger for the regime exit on sector-ETF closes
already here, with a published timing result and a contested replication. The other three are
existing entries. Turbulence is A2, already built. The OU take-profit is RK75's family; in the
single-asset form the brief proposes, it amounts to a target scaled by volatility and the speed of
mean reversion. The ATR target is the `vol_scaled_target` sell policy, built and unmeasured. The
brief's strongest point stands: Kaminski & Lo show stops cost return without momentum. But they
also show stops add value with momentum, which the brief leaves out.

## Candidates

Every lead considered, in triage order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D4 | [Absorption ratio regime](absorption-ratio-regime.md) | Kritzman, Li, Page & Rigobon 2011 | brief | worth_testing | correlation concentration as a regime exit trigger; distinct from A2 and NATR; data here |
| - | Financial turbulence regime exit | Kritzman & Li 2010 | evidence for A2 | - | the same measure; the brief's 5-session EMA and 90th/75th-percentile hysteresis are a parameterisation of A2 with a minimum hold (N10) |
| - | OU optimal take-profit | Leung & Li 2015 | evidence for RK75 | - | the same family as Bertram's analytic OU thresholds; as a per-lot target it is a volatility- and speed-scaled target, `vol_scaled_target`'s family |
| - | Upside-only ATR target | Kaminski & Lo 2014 (as cited) | evidence for RK38 and `vol_scaled_target` | - | target = entry + k x ATR is `vol_scaled_target` with ATR for the stdev of log returns |

## Research order

1. **D4**: the regime exit is the lever that moves results (L1), the data is here, and A2's
   covariance code is a starting point.
2. Not a brief, but the cheaper follow-up the review points to: measure the built, unmeasured
   exits it names, A2 (`--regime turbulence`) and `vol_scaled_target` in the buy x sell matrix,
   before building more.

## New evidence for existing entries

* **A2**: Kritzman, M., Li, Y. (2010). "Skulls, Financial Turbulence, and Risk Management."
  *Financial Analysts Journal* 66(5), 30-41. https://doi.org/10.2469/faj.v66.n5.3
  [checked: cited only] -- the ledger entry names "Kritzman & Li" without a citation; this is it
  (Crossref record). The brief's rule (a 5-session EMA of the index, turbulent above its 90th or
  95th percentile, calm below the 75th) adds smoothing and hysteresis to A2's raw index against
  its trailing 90th percentile. That is a parameter set for the first measurement, and the
  hysteresis does what N10's minimum hold does. The brief's other sources for it (Alpha Architect,
  2020; Souto, 2023, *Journal of Mathematical Finance*) were not read.
* **RK75**: Leung, T., Li, X. (2015). "Optimal Mean Reversion Trading with Transaction Costs
  and Stop-Loss Exit." *International Journal of Theoretical and Applied Finance* 18(3),
  1550020. https://doi.org/10.1142/S021902491550020X [checked: abstract] -- entry and exit on an
  OU price as an optimal double-stopping problem with transaction costs and a stop-loss. The
  entry region is a bounded interval above the stop-loss level, and a higher stop-loss level
  lowers the optimal take-profit. That is the cost-aware, stop-aware counterpart of Bertram's
  thresholds already on RK75's page. The brief's single-asset form (an OU fitted to log price
  minus its 20-session EMA, selling lots above cost at the boundary b*) is unpublished. Its
  boundary scales with the OU's stationary spread, sigma / sqrt(2 theta), and with costs. As a
  sell policy, it is `vol_scaled_target` with k set by the fitted speed of mean reversion: worth
  adding to the composition only if `vol_scaled_target` shows that volatility-scaled targets
  help. The brief's "Theorem 5.1 and Proposition 5.3" were not checked.
* **RK75**: Huang, P., Wang, T. (2016). "On the Profitability of Optimal Mean Reversion Trading
  Strategies." arXiv:1602.05858. https://arxiv.org/abs/1602.05858 [checked: cited only] -- the
  title and authors come from a reference listing. The brief's "out-of-sample Sharpe above 1.9 on
  MLE-selected OU equity pairs" was not seen.
* **RK38, C-X2** (also `vol_scaled_target`): Kaminski, K. M., Lo, A. W. (2014). "When do
  stop-loss rules stop losses?" *Journal of Financial Markets* 18, 234-254.
  https://dspace.mit.edu/handle/1721.1/114876 [checked: abstract] -- under the random walk,
  simple 0/1 stop-loss rules always lower a strategy's expected return. With momentum, they can
  add value: on monthly data from 1950 to 2004, some rules added 50-100 basis points a month
  during stop-out periods. This supports the owner's no-stop rule for a book that harvests mean
  reversion. It is also the price of that rule in trending declines, which the regime exit is
  there to pay.
* **RK38**: Glynn, P. W., Iglehart, D. L. (1995). "Trading Securities Using Trailing Stops."
  *Management Science* 41(6), 1096-1106. https://doi.org/10.1287/mnsc.41.6.1096
  [checked: cited only] -- the paper behind the brief's "Kang (2026)" link (ResearchGate
  227446784). The brief's attribution and its claim that ATR exits add value only conditionally
  are not from any source read.

## Corrections to the attached brief

* "Kang (2026), Trading Securities Using Trailing Stops" is Glynn & Iglehart (1995),
  *Management Science* 41(6).
* "MDPI Entropy (2018)" is Parker, "The Relationship between the US Economy's Information
  Processing and Absorption Ratios: Systematic vs Systemic Risk", *Entropy* 20(9), 662. It is
  not a study of false positives at loose thresholds.
* Kaminski & Lo do not show that stops destroy return in volatile regimes in general. They
  show stops lose under a random walk and can add value under momentum.
* The brief's Kaminski & Lo link is a Google search URL, not the paper. The open copy is on MIT
  DSpace.
* The brief places the 14,225 ranked algorithms in §8C. Those are §8C's triage tables; its
  researched entries run RK1-RK425, and the turbulence index (A2) and the ATR/volatility targets
  (RK38, `vol_scaled_target`) are outside the first rows the brief checked.

## Data questions

None: D4's inputs (the nine original sector SPDRs from 1998, QQQ and TQQQ) are present in
`data/external` and the warehouse.

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-04 | catalog (`discovery.py dedupe`) | "absorption ratio", "systemic risk", "principal components", "PCA", "eigenvalue"; Kritzman, Page, Rigobon | 10 hits, none the measure | RK262's triage row; D4 new |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "financial turbulence", "turbulence index", "Mahalanobis"; Kritzman, Souto | 10 hits | A2 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "Ornstein-Uhlenbeck", "optimal stopping", "optimal take-profit", "optimal mean reversion trading", "exit boundary"; Leung | 10 hits | RK75, C-MR2 |
| 2026-12-04 | catalog (`discovery.py dedupe`) and `research/composition/exit_library.py` | "ATR target", "profit target", "stop-loss", "stopping premium"; Kaminski, Lo, Kang | 12 hits; the sell-policy list | V10, RK38, `vol_scaled_target` |
| 2026-12-04 | Crossref API | Kritzman et al. 2011; Kritzman & Li 2010; Leung & Li 2015; Kaminski & Lo; Glynn & Iglehart; 10.3390/e20090662 | 6 lookups | citations confirmed or corrected |
| 2026-12-04 | WebSearch | `Kritzman Li Page Rigobon absorption ratio "principal components as a measure of systemic risk" abstract` | 10 results; State Street, SSRN, top1000funds | D4 |
| 2026-12-04 | WebSearch (extended) | `absorption ratio systemic risk out-of-sample test market timing critique replication` | 18 results; Shu 2026, Portfolio Optimizer, Chulalongkorn | critique for D4 |
| 2026-12-04 | WebSearch | `arXiv 1411.5062 Leung Li optimal mean reversion trading ...; arXiv 1602.05858` | 10 results; arXiv, IDEAS | evidence for RK75 |
| 2026-12-04 | WebSearch | `Kaminski Lo "When do stop-loss rules stop losses" Journal of Financial Markets abstract` | 10 results; MIT DSpace, EconPapers | evidence for RK38, C-X2 |
