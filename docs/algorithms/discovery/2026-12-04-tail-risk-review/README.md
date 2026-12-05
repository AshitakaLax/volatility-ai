# Discovery batch 2026-12-04-tail-risk-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill's
triage, from an `algo-research` request, on 2026-12-04. Ledger entries:
[§8D](../../../algorithm_ledger.md#8d-discovery-batches).

## The question

**Aspect:** regime

The owner attached an outside report, "Systematic Volatility-Harvesting Improvement Report
(TQQQ / QQQ)", ranking six candidates. Most are aimed at the regime's two measured weak points:
flips (L7) and calm re-entry inside a bear (L8, L12). The question: which the catalog lacks, and
whether any could filter the regime's re-entry or exit better than NATR with the bear filter.
This is a review of a supplied list (Lead mode). Unlike the earlier reviews today, the three
papers behind the strongest claims were read in full (the report's figures are checked below).

## Already in the catalog

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| 0DTE upside variance risk premium, now proposed as a profit-only exit | D3 (ledger only, recorded earlier today) | yes: the full text, and D3 is rewritten |
| Asymmetric bull/bear peak-to-trough filter (Lunde & Timmermann 2004) | the Ultimate bear filter (`bear_dd`, `bear_window`; Ultimate L8, L12; X10, and RK14 cites it) | yes: Lunde & Timmermann, Kole & van Dijk |
| Average stock correlation (Pollet & Wilson 2010) | D4's mean-correlation alternative; COR1M and COR3M already in the outside-series registry used by the risk-governor study | yes: four papers |
| Drawdown-at-risk optimisation (dropped by the report) | RK53 (CVaR optimisation) | yes: citations |
| Volatility harvesting by rebalancing (dropped by the report) | RK117 (equal-weight rebalancing) | yes: a citation |
| The report's "duplicates found" (semivariance, turbulence, absorption ratio, downside volatility, adaptive HMM, VIX regimes, OU thresholds) | D2, A2, D4, C-S5, RK102, RK21/RK168, RK75 | no: all correct |

## Summary

Six candidates screened. Three are new: **D5, the high-frequency tail risk premium** (brief,
`candidate`), and two ledger-only entries, **D6** (left jump tail variation) and **D7** (excess
bond premium), both reference only. D5 is the one to research. It needs only minute bars the
warehouse holds, and its paper (read in full) shows a one-day return signal that the physical
tail measures behind NATR lack. Its weakness is that horizon: nothing at 5 or 21 days, for a
re-entry that commits for weeks. The bull/bear filter is the bear filter the Ultimate book
already has, in another form; average correlation belongs with D4. The 0DTE exit use fits its
paper's same-day horizon better than the regime use first proposed, but still needs bought
intraday option data. Most of the report's figures checked out. Its errors are listed under
"Corrections".

## Candidates

Every lead considered, in triage order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D5 | [High-frequency tail risk premium](high-frequency-tail-risk-premium.md) | Almeida, Ardison, Freire, Garcia & Orłowski 2024 | brief | candidate | a risk-neutral tail premium from 5-minute index returns alone; one-day return skill that physical tail measures lack |
| D6 | Left jump tail variation | Bollerslev, Todorov & Xu 2015 | ledger only | reference_only | needs bought S&P 500 option chains; slow; no one-day power; as a re-entry block it is a veto on the regime |
| D7 | Excess bond premium | Gilchrist & Zakrajšek 2012 | ledger only | reference_only | a buy pause on credit stress, which the risk governor already has; monthly and revised |
| - | 0DTE upside VRP as a profit-only exit | Almeida, Freire & Hizmeri 2025 (WP) | evidence for D3 | - | the same measure, used at its own same-day horizon; D3's text now says so |
| - | Asymmetric bull/bear filter | Lunde & Timmermann 2004 | evidence for the Ultimate bear filter (X10) | - | the same channel (calm re-entry) and input (QQQ closes); re-entry on a rally from the trough instead of nearness to the high |
| - | Average stock correlation | Pollet & Wilson 2010 | evidence for D4 | - | the mean-correlation form of D4's alternative (c); COR1M is already an outside series here |
| - | Expected regret of drawdown, CDaR | Ding & Uryasev 2022; Chekhlov, Uryasev & Zabarankin 2005 | evidence for RK53 | - | the drawdown member of the CVaR-optimisation family; a multi-asset allocator |
| - | Opportunistic rebalancing / volatility harvesting | Daryanani 2008; Bouchey et al. 2012 | evidence for RK117 | - | rebalancing bands across several assets |
| - | Stop-loss and take-gain orders and the disposition effect | Fischbacher, Hoffmann & Schudy 2017 | dropped | - | a laboratory study of investor behaviour, not a trading rule |

## Research order

1. **D5**: the data is here, the paper is read, and the first test is cheap: does DES[t] say
   anything about the next 5-20 sessions, which is what a re-entry needs?
2. **Bear filter, Lunde-Timmermann form**: not a new entry, but one more parameter form for the
   existing filter's sweep (rally of +12-20% from the trough), on data already here.
3. **D7, D6, D3**: only if, respectively, EBP vintages, S&P 500 option chains, or an intraday
   option feed become available.

## New evidence for existing entries

* **D3**: Almeida, C., Freire, G., Hizmeri, R. (2025). "0DTE Asset Pricing." Working paper,
  draft of 23 May 2025 (FMA Derivatives 2025; SSRN 4701401).
  https://www.fma.org/assets/docs/Derivatives2025/Almeida.pdf [checked: full text] -- 1,815
  expiration dates, January 2012 to March 2025. Investors mainly demand compensation for upside
  risk. The total 0DTE VRP averages 1.54-2.95% annualised across the day, and its upside part
  0.935-1.971% (Table 1). Standardised VRP+ at each half hour from 10:00 to 14:00 negatively
  predicts the excess market return from then to the close: t-statistics -1.70 to -4.11, R² up
  to 5.08% (Table 3). It still does so after daily expiries began on 11 May 2022, with smaller R²
  (Table OA.5). The options' mispricing profits dissipate after 2022 (abstract). This settles
  the earlier review's open points (the horizon is same-day; the premium is upside), and D3's
  ledger text is rewritten from it. The report's "up to 206 bps annualized" is not in this paper;
  it is the figure in Alexiou, Bevilacqua & Hizmeri (2026), another paper by one of the authors.
* **X10 (the Ultimate bear filter)**: Lunde, A., Timmermann, A. (2004). "Duration Dependence in
  Stock Prices: An Analysis of Bull and Bear Markets." *Journal of Business & Economic
  Statistics* 22(3), 253-273. https://doi.org/10.1198/073500104000000136 [checked: cited only]
  -- the rule-based dating of bull and bear markets: a bear starts after a fall of lambda_bear
  from the running peak and ends only after a rise of lambda_bull from the running trough. The
  Ultimate bear filter allows calm re-entry only near a recent high (`bear_dd`, `bear_window`).
  The Lunde-Timmermann form keys re-entry to the rally from the trough instead, so after a deep
  fall it re-enters well below the old high. Add it to the filter's sweep as a form (the report's
  defaults: out at -10%, back at +20% from the trough; alternatives +12% and 12%/15%). The
  report's parameter values come from a secondary summary it cites, not from the paper.
* **X10, RK102**: Kole, E., van Dijk, D. (2017). "How to Identify and Forecast Bull and Bear
  Markets?" *Journal of Applied Econometrics* 32(1), 120-139. https://doi.org/10.1002/jae.2511
  [checked: abstract] -- on the S&P 500, rule-based methods (Lunde-Timmermann, Pagan-Sossounov)
  identify the state better in sample, but Markov-switching models forecast it better out of
  sample. That is the case against any rule-based re-entry filter, the bear filter included, and
  for RK102. The Ultimate study already records the filter's cost: it re-enters later in
  recoveries (2023).
* **D4**: Pollet, J. M., Wilson, M. (2010). "Average correlation and stock market returns."
  *Journal of Financial Economics* 96(3), 364-380.
  https://doi.org/10.1016/j.jfineco.2010.02.011 [checked: abstract] -- the average pairwise
  correlation of stocks' daily returns forecasts the market's quarterly excess return, and
  *positively*: high correlation means high aggregate risk and so a higher expected return,
  while variance changes at constant correlation predict negatively. That cuts against the
  report's use (confirm a regime exit only when correlation is high) on the return side. The
  exit would fire into the states the paper says are followed by higher returns. D4's brief
  should carry this.
* **D4**: Oh, J.-M. (2024). "Predicting stock market returns with average correlation and
  average variance: Decomposition approach." *Finance Research Letters* 63, 105343.
  https://doi.org/10.1016/j.frl.2024.105343 [checked: cited only]; Peterburgsky, S., Baek, Y.
  (2021). "Is average correlation related to expected returns: evidence from global markets."
  *Applied Economics Letters* 28(9), 731-736. https://doi.org/10.1080/13504851.2020.1773388
  [checked: cited only] -- the report cites Oh as a US and UK replication and Peterburgsky &
  Baek as an international out-of-sample failure; neither was read here.
* **D4**: Goyal, A., Welch, I., Zafirov, A. (2024). "A Comprehensive 2022 Look at the Empirical
  Performance of Equity Premium Prediction." *Review of Financial Studies* 37(11), 3490-3557.
  https://doi.org/10.1093/rfs/hhae044 [checked: cited only] -- re-examines average correlation
  among the post-2008 predictors. The report does not state their verdict on it, and it was not
  read here.
* **RK53**: Ding, R., Uryasev, S. (2022). "Drawdown beta and portfolio optimization."
  *Quantitative Finance* 22(7), 1265-1276. https://doi.org/10.1080/14697688.2022.2037698
  [checked: cited only]; Chekhlov, A., Uryasev, S., Zabarankin, M. (2005). "Drawdown measure in
  portfolio optimization." *International Journal of Theoretical and Applied Finance* 8(1),
  13-58. https://doi.org/10.1142/S0219024905002767 [checked: cited only] -- conditional drawdown
  at risk as the optimisation's risk measure, beside RK53's CVaR. A multi-asset allocator, as the
  report says. The report calls the 2022 paper "Expected Regret of Drawdown"; its title is
  "Drawdown beta and portfolio optimization".
* **RK117**: Bouchey, P., Nemtchinov, V., Paulsen, A., Stein, D. M. (2012). "Volatility
  Harvesting: Why Does Diversifying and Rebalancing Create Portfolio Growth?" *Journal of Wealth
  Management* 15(2), 26-35. https://doi.org/10.3905/jwm.2012.15.2.026 [checked: cited only] --
  rebalancing across volatile, imperfectly correlated assets as a source of growth. On one fund
  and cash, the grid's own step already does this, as the report says.

## Corrections to the attached report

* Almeida et al. (2024) use the S&P 500 **index** at 5 minutes (TickData), not futures. The LTV
  coefficient in their Table 2 is -0.10 (s.e. 0.07), not 0.10.
* 0DTE VRP+ is sampled every half hour from 10:00 to 14:00, not hourly.
* The "up to 206 bps annualized" volatility-timing gain belongs to Alexiou, Bevilacqua &
  Hizmeri (2026, *JBF*), not to "0DTE Asset Pricing".
* Ding & Uryasev (2022) is "Drawdown beta and portfolio optimization".
* Pollet & Wilson's correlation predicts returns positively, which the report's exit-confirmation
  use does not reflect.
* The report's figures that were checked and hold: Almeida et al. (2024) Table 2 (7.50, 8.83,
  R² 0.73% and 2.03%), the out-of-sample table's range, the 5- and 21-day null; the 0DTE paper's
  Table 1, Table 3 and post-2022 result.

## Data questions

None for D5: QQQ and SPY minute bars and the 3-month T-bill (`fred_DGS3MO`) are present.

| Input | Key | Needed by | Options |
|---|---|---|---|
| Intraday S&P 500 (or QQQ) option chains | `options_chain` | D3 | a vendor (Cboe DataShop, OPRA via a provider; paid); document now, evaluate later |
| Daily S&P 500 option chains | `options_chain` | D6 | a vendor (OptionMetrics, Cboe; paid); the free proxy, CBOE SKEW, is present |
| Point-in-time EBP vintages | (none yet) | D7 | the Federal Reserve's monthly file, archived from now on; the daily high-yield spread `fred_BAMLH0A0HYM2` as a non-revised proxy (present) |

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-04 | catalog (`discovery.py dedupe`) | "tail risk premium", "expected shortfall", "risk-neutral", "stochastic discount factor", "Cressie-Read"; Almeida, Ardison, Garcia, Orlowski | 8 hits, none the measure | D5 new |
| 2026-12-04 | catalog (`discovery.py dedupe`) and `docs/research/ultimate-algorithm.md` | "bull and bear", "peak-to-trough", "bear filter", "duration dependence"; Lunde, Timmermann, Kole, van Dijk, Pagan, Sossounov | 8 hits; the Ultimate bear filter | X10's bear filter |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "left jump", "tail risk", "jump tail", "SKEW", "crash risk", "tail index"; Bollerslev, Todorov, Xu | 8 hits | C-S6; D6 new |
| 2026-12-04 | catalog (`discovery.py dedupe`), `research/ml/sources.py` | "average correlation", "implied correlation", "COR1M", "mean absolute correlation"; Pollet, Wilson, Goyal, Welch, Zafirov | 8 hits; COR1M/COR3M registered | D4 |
| 2026-12-04 | catalog (`discovery.py dedupe`), `docs/research/risk-governor.md` | "excess bond premium", "credit spread", "high yield spread", "BAMLH0A0HYM2", "OAS"; Gilchrist, Zakrajsek | 1 hit; the governor's credit warning | D7 new |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "conditional drawdown", "CDaR", "drawdown at risk", "opportunistic rebalancing"; Uryasev, Chekhlov, Daryanani | 3 hits | RK53 |
| 2026-12-04 | Crossref API | 13 DOIs from the report, plus the Applied Economics Letters critique | 14 lookups | all resolve; two titles corrected |
| 2026-12-04 | WebSearch | `Almeida Ardison Freire Garcia Orłowski "High-Frequency Tail Risk Premium..." abstract` | 10 results | D5 |
| 2026-12-04 | WebSearch | `Pollet Wilson 2010 "Average correlation and stock market returns" abstract` | 10 results | evidence for D4 |
| 2026-12-04 | WebSearch | `Kole van Dijk "How to Identify and Forecast Bull and Bear Markets" abstract` | 10 results | evidence for X10, RK102 |
| 2026-12-04 | WebSearch | `Bollerslev Todorov Xu 2015 "Tail risk premia and return predictability" abstract` | 10 results | D6 |
| 2026-12-04 | WebSearch | `Gilchrist Zakrajsek excess bond premium predicts stock returns; Federal Reserve EBP revised` | 10 results | D7 |
| 2026-12-04 | PDF text (pypdf, scratch) | TSE copy of Almeida et al. 2024; Liverpool copy of Almeida et al. 2026; FMA copy of "0DTE Asset Pricing" | three full texts | D5, D3 |
