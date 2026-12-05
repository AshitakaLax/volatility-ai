# Discovery batch 2026-12-04-asymmetric-volatility-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill's
triage, from an `algo-research` request, on 2026-12-04. Ledger entries:
[§8D](../../../algorithm_ledger.md#8d-discovery-batches).

## The question

**Aspect:** regime

The owner pasted a second outside scout. It had read the ledger and proposed four
"constraint-compliant" volatility strategies: a signed-jump and semivariance regime exit, a
VIX-gated long-only reversal, a 0DTE upside variance-risk-premium overlay, and an adaptive HMM
with drawdown control. The question: which of the four the catalog does not already hold, and
whether any could challenge the NATR regime that decides when the book holds and when it exits.
This is a review of a supplied list (Lead mode). Its searches verified the list's sources and
looked for each one's critique.

## Already in the catalog

The scout read only the ledger's first entries (it names RK1-RK97). The ledger runs to RK425,
§8A's catalog and §8D, and two of its four candidates are already there.

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| High-VIX long-only liquidity-provision reversal (Nagel 2012) | C-MR1 (built: `research/strategies/mean_reversion.py` contrarian_weights), RK215, RK151 ⛔ | yes: Drechsler, Moreira & Savov |
| Adaptive online HMM with MPC and drawdown control (Nystrup et al.) | RK102 (built: `rk102_hmm`), C-R3; Nystrup et al. (2016, JPM) already cited on the regime-aware allocation concept pages | yes: three Nystrup papers |
| Downside semivariance (Patton & Sheppard 2015, cited inside C-S5) | C-S5 cites it for a daily-return sizer; the intraday regime is new (D2) | yes: a wrong DOI corrected |
| The scout's "rejected" list (rest-of-day momentum, ORB, 0DTE iron condor, VIX futures carry) | X1, C-M2/RK110, RK285, RK168 | no: reviewed earlier today in [2026-12-04-intraday-volatility-review](../2026-12-04-intraday-volatility-review/README.md). X1's long-only gate form is in scope, though the scout rejects it |

## Summary

Four candidates screened. Two are new to the catalog: **D2**, the realised-semivariance and
signed-jump regime (brief, `candidate`), and **D3**, the 0DTE upside variance risk premium as a
market-state input (ledger only, reference only). D2 is the one worth research. It acts on the
regime, the channel that moves this project's results, and it fills the open "HAR-type realised
volatility" lead from the catalog's gap analysis. It runs on minute bars the warehouse already
holds. Its weakness is that the published evidence is about forecasting volatility, not timing
drawdowns. The other two are existing entries with new evidence. Several of the scout's numbers
did not match their sources (see "Corrections to the pasted list").

## Candidates

Every lead considered, in triage order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D2 | [Realized semivariance and signed-jump regime](realized-semivariance-and-signed-jump-regime.md) | Patton & Sheppard 2015 | brief | candidate | a regime challenger to NATR on asymmetric intraday variance; differs from C-S5 in role and input |
| D3 | 0DTE upside variance risk premium as a market-state input | Almeida, Freire & Hizmeri 2025 (WP) | ledger only | reference_only | in-scope information, but it predicts intraday returns, needs bought intraday SPX option chains, and a later version reportedly weakens it |
| - | High-VIX long-only reversal | Nagel 2012 | evidence for C-MR1 | - | the same rule (VIX-conditioned short-term reversal, long-only basket), already built |
| - | Adaptive online HMM with MPC | Nystrup, Madsen & Lindström 2018 | evidence for RK102, C-R3 | - | the same channel (regime) and inputs (daily returns). The adaptive estimation and trading penalty are refinements of the built HMM |

## Research order

1. **D2**: the regime decides most of each book's result (L1). It runs on data here, and the
   first test that settles it is cheap: count the sessions on which it disagrees with NATR.
2. **D3**: research only if an intraday SPX option feed becomes available and the paper's current
   version still reports the predictability.

## New evidence for existing entries

* **C-MR1** (also RK215): Drechsler, I., Moreira, A., Savov, A. (2020). "Liquidity and
  Volatility." NBER Working Paper 27959. https://www.nber.org/papers/w27959 [checked: summary]
  -- daily US stocks, 2001-2020. A five-day short-term reversal portfolio (buy the low-return
  decile, sell the high) stands in for liquidity provision. Its return correlates 46% with the
  VIX, and one VIX point predicts 5.37 bps more five-day reversal return. The paper's reading is
  that liquidity providers are short volatility: the premium is pay for losing when volatility
  spikes. That supports C-MR1's VIX conditioning, and it is also its critique, because the
  long-only basket takes the market's fall in the spikes it waits for. The scout's figures
  (quote-midpoint 0.17% a day against 0.29% on transaction prices; the long-only leg capturing
  about half of the alpha in Nagel's Table A.5) were not seen in any source read.
* **RK102** (also C-R3): Nystrup, P., Madsen, H., Lindström, E. (2018). "Dynamic portfolio
  optimization across hidden market regimes." *Quantitative Finance* 18(1), 83-95.
  https://doi.org/10.1080/14697688.2017.1342857 [checked: abstract] -- model predictive
  control on mean and variance forecasts from an HMM whose parameters vary in time. A penalty on
  trading made the approach more robust. This answers RK102's "states lag turning points" only
  partly: adaptive estimation tracks drifting parameters, and the trading penalty is a
  hysteresis like N10's minimum hold. The scout's claim that it "outperforms static VIX thresholds
  (RK21) and drawdown governors (RK23)" is not in any source read.
* **RK102**: Nystrup, P., Madsen, H., Lindström, E. (2017). "Long memory of financial time
  series and hidden Markov models with time-varying parameters." *Journal of Forecasting*
  36(8), 989-1002. https://doi.org/10.1002/for.2447 [checked: cited only] -- the adaptive
  (exponentially forgetting) estimator the scout describes. Bibliographic record only.
* **RK102, RK23**: Nystrup, P., Boyd, S., Lindström, E., Madsen, H. (2019). "Multi-period
  portfolio selection with drawdown control." *Annals of Operations Research* 282, 245-271.
  https://doi.org/10.1007/s10479-018-2947-3 [checked: cited only] -- the drawdown-controlled
  risk aversion behind the scout's "drawdown control". Bibliographic record only, and an
  allocator over several assets, which a one-symbol engine cannot run yet.
* **C-S5**: its link for Patton & Sheppard (2015) pointed at `10.1162/REST_a_00574`, which
  Crossref does not resolve. The correct DOI is `10.1162/rest_a_00503` (REStat 97(3), 683-697),
  and the ledger entry is corrected.

## Corrections to the pasted list

* Alexiou, Bevilacqua & Hizmeri (2026) is "Uncovering the asymmetric information content of
  high-frequency options", *JBF* 188, 107720. Its semivariances and signed jumps come from
  **option** returns, not the underlying's, and its out-of-sample volatility-timing gain is up to
  206 basis points a year. The list said ">120 bps at the daily horizon" and presented it as
  support for an underlying-only rule.
* Patton & Sheppard is volume 97, issue 3. The list called it a proof that a regime exit avoids
  whipsaws. The paper is about volatility forecasts; it does not test a trading rule.
* *Update, same day:* the full text was read in the
  [2026-12-04 tail-risk review](../2026-12-04-tail-risk-review/README.md), which supersedes this
  bullet: the t-statistic of -4.10 (-4.105) and R² of 5.08% are in its Table 3, the effect holds
  after May 2022 with smaller R², and D3 is rewritten from it.
* Almeida, Freire & Hizmeri: the available abstracts say the premium negatively predicts
  **intraday** market returns. A later version reportedly finds the premium hard to monetise
  after frictions. The list's t-statistic of -4.10, R² of 5.08% and the post-2022 figures were not
  seen (the SSRN page and the PDF could not be read).
* The scout's "rejected" verdict on rest-of-day momentum misses X1, the long-only gate form that
  the brief allows.

## Data questions

The inputs the briefs need that the repository lacks, for algo-research step 1 to ask.

| Input | Key | Needed by | Options |
|---|---|---|---|
| Intraday SPX (or SPY) option chains | `options_chain` | D2's option variant only (optional); D3 | an options data vendor (paid); the Fidelity bridge's daily TQQQ chains do not cover it; document now, evaluate later |

D2's required inputs (QQQ, SPY and TQQQ minute bars) are present in the warehouse.

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-04 | catalog (`discovery.py dedupe`) | "semivariance", "signed jump", "realized semivariance", "downside volatility", "good and bad volatility", "jump variation"; Patton, Sheppard, Bollerslev, Alexiou, Bevilacqua | 10 hits | C-S5 (sizer), RK95 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "liquidity provision", "short-term reversal", "VIX-conditioned reversal", "evaporating liquidity"; Nagel, Drechsler, Savov | 10 hits | C-MR1, RK215, RK151 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "VRP+", "upside variance risk premium", "0DTE", "variance risk premium predictability"; Almeida, Freire, Hizmeri | 2 hits, neither the rule | none: D3 new |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "Hidden Markov", "online HMM", "adaptive HMM", "model predictive control", "forgetting factor"; Nystrup, Madsen, Lindstrom | 10 hits | RK102, C-R3, concept pages |
| 2026-12-04 | WebSearch | `Patton Sheppard Good Volatility Bad Volatility Signed Jumps Persistence of Volatility abstract` | 10 results; Duke, IDEAS, EconPapers records | D2 |
| 2026-12-04 | WebSearch | `Alexiou Bevilacqua Hizmeri option-implied signed jumps Journal of Banking and Finance` | 10 results; not found, Bu et al. 2023 found | critique for D2 |
| 2026-12-04 | WebFetch | livrepository.liverpool.ac.uk/3198377 (record page) | abstract | Alexiou et al. 2026 |
| 2026-12-04 | WebSearch (extended) | `"0DTE Asset Pricing" Almeida Freire Hizmeri upside variance risk premium predicts market returns` | 9 results; SSRN, FMA, ResearchGate listings | D3 |
| 2026-12-04 | WebFetch | SSRN 4701401; ResearchGate 378190173 | both refused (403) | none |
| 2026-12-04 | WebSearch | `Nystrup Madsen Lindström dynamic portfolio optimization across hidden market regimes` | 10 results; Lund, DTU, IDEAS records | evidence for RK102 |
| 2026-12-04 | WebSearch | `Drechsler Moreira Savov "Liquidity and Volatility" reversal strategy VIX` | 10 results; NBER, AEA, Quantpedia | evidence for C-MR1 |
| 2026-12-04 | Crossref API | Patton Sheppard; `10.1162/REST_a_00574`; Nystrup drawdown control; Nystrup long memory HMM | 4 lookups | DOIs confirmed; C-S5's DOI corrected |
