# Discovery batch 2026-12-04-intraday-volatility-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill's
triage, from an `algo-research` request, on 2026-12-04. Ledger entries:
[§8D](../../../algorithm_ledger.md#8d-discovery-batches).

## The question

**Aspect:** entry

The owner pasted an outside scout of "volatility-targeting daily trading strategies" (four
ranked candidates, plus equivalents and dropped leads) and asked which of them could join the
ledger. The question: which of its rules the catalog does not yet hold, and whether any has a
form the brief allows that would change when the grid buys within a session. This is a
review of a supplied list (Lead mode), so its searches verified the list's sources rather than
looked for new ones.

## Already in the catalog

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| Market intraday momentum, rest-of-day form (Baltussen et al. 2021) | X1 (the gate), catalog M3; its gamma filter is C-RJ1 ⛔; its mechanism is C-MS6 | yes: see below |
| Market intraday momentum, first half hour (Gao et al. 2018) | X1, RK79 | no: already X1's source |
| 5-minute ORB on Stocks in Play (Zarattini, Barbon & Aziz 2024) | C-M2, RK110 (page researched, `reference_only`) | yes: Mesfin 2026 |
| 0DTE SPX iron condor, intraday variance risk premium | RK285 ⛔, RK114 ⛔ | yes, out of scope: Almeida et al. 2025 |
| VIX futures basis carry (Simon & Campasano 2014) | RK168 ⏳ (the term structure as a regime input; the trade ⛔), `TermStructureGate` built | yes: Bordonado et al. 2017, Augustin et al. 2021 |
| Volatility-managed portfolios (Moreira & Muir 2017; Cederburg et al. 2020) | RK22 🔬, RK54, S4, V18 | no: both already cited |
| The 14 intraday OHLCV families of Mesfin 2026 | RK110, RK79, RK149, RK69 | yes: Mesfin 2026 |
| Index dispersion carry | RK87 ⛔ | no: the list gave no source |

## Summary

Eight leads screened. Seven are already in the catalog; one is new and out of scope:
Goyal & Saretto's volatility-gap option portfolios, recorded as **D1 ⛔** (ledger only). No
brief: every form the brief allows in the list is an existing entry. The finding that matters
here is that the long-only rest-of-day gate is X1 with `momentum_early_minutes=360`, and
Baltussen et al. find the rest-of-day return a better predictor of the last half hour than
X1's default first-half-hour window. Several of the list's numbers could not be verified, and
two of its citations are wrong (see "Corrections to the pasted list").

## Candidates

Every lead considered, in triage order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D1 | Volatility-gap option portfolios | Goyal & Saretto 2009 | ledger only | out_of_scope | long/short single-stock options; it predicts option returns, so no stock or ETF form exists |
| - | Market intraday momentum, rest of day | Baltussen et al. 2021 | evidence for X1 | - | X1 with a 360-minute early window is exactly the long-only rest-of-day gate |
| - | Market intraday momentum, first half hour | Gao et al. 2018 | evidence for X1 | - | X1's own source; the list calls it subsumed by the rest-of-day form |
| - | 5-minute ORB on Stocks in Play | Zarattini, Barbon & Aziz 2024 | evidence for C-M2, RK110 | - | already their defining source; the published form needs a stop, a short side and an end-of-day exit |
| - | 0DTE SPX iron condor | Schwartz (Cboe) 2025; Almeida et al. 2025 | evidence for RK285, RK114 | - | options; a 0DTE variant of the iron condor, too close to need its own ID |
| - | VIX futures basis carry | Simon & Campasano 2014 | evidence for RK168 | - | the same rule with the same defining source |
| - | Volatility-managed portfolios | Moreira & Muir 2017 | evidence for RK22, RK54 | - | nothing new; in scope and measured here, not out of scope as the list says |
| - | Mesfin's positive controls (RTH Confluence Signal, London Session Signal B) | Mesfin 2026 | dropped | - | not disclosed: the paper takes them from "a separate research program" |
| - | Mesfin's GMM regime models and Kalman-velocity gap continuation | the pasted list | dropped | - | not in any abstract read, and the full text could not be read |

## Research order

No briefs. The one follow-up the review suggests is a measurement on existing code, not
research: add `momentum_early_minutes: 360` (with `momentum_late_minutes: 30`) to X1's probe,
`config/probe_entry_gate_intraday_momentum.yaml`, beside the default 30-minute window.

## New evidence for existing entries

* **X1** (also catalog M3, RK79, C-MS6): Baltussen, G., Da, Z., Lammers, S., Martens, M.
  (2021). "Hedging demand and market intraday momentum." *Journal of Financial Economics*
  142(1), 377-403. https://doi.org/10.1016/j.jfineco.2021.04.029 [checked: abstract] -- In
  more than 60 futures across equities, bonds, commodities and currencies, 1974-2020, the
  return from the previous close to 30 minutes before the close predicts the last 30 minutes,
  and the effect reverses over the following days. The authors attribute it to gamma hedging by
  option market makers and to leveraged-ETF rebalancing. What it adds: (1) X1's
  `IntradayMomentumGate` (`research/strategies/entry_gates.py`) already computes this predictor
  with `early_minutes=360, late_minutes=30`: it measures the previous close to minute 360
  (15:30 ET) and blocks buys from minute 360, so the rest-of-day gate needs a probe setting, not
  code. (2) The list reports that the rest-of-day form beats the first-half-hour form out of
  sample (pooled equity R² 2.88% against -1.71%), which is the reason to test that setting.
  Those figures, the 1.73 Sharpe ratio, the 55% hit rate and the gamma-conditioned beta of 6.63
  were not seen, because the PDF's text could not be extracted. (3) The reversal over the next
  days fits the Daily Harvest book's sale of day parts before the close, which already cites
  this paper (`docs/research/daily-harvest.md`). The net-gamma filter stays C-RJ1 ⛔ because it
  needs options positioning data.
* **C-M2, RK110** (also RK79): Mesfin, M. (2026). "Structural Limits of OHLCV-Based Intraday
  Momentum Signals in MNQ Futures: A Systematic Falsification Study." arXiv:2605.04004, v3 of
  15 Sep 2026 (q-fin.TR). https://arxiv.org/abs/2605.04004 [checked: abstract] -- Fourteen
  intraday OHLCV signal families on five-minute MNQ bars, 2021-2025 (947 days), with
  expanding-window walk-forward validation and five gates: an out-of-sample T of at least 2.0
  on net returns, at least 30 trades per fold, positive net return after friction, the same
  direction in 2023, 2024 and 2025, and a permutation test. None passed. Eleven families made
  0.07-1.50 points gross per trade, under a 2-point friction floor. The long ORB scored T = 0.88
  and was unstable across years. Gap continuation short scored T = 1.46 and failed stability
  and the sample minimum (v2 had reported T = 3.23). This adds a post-2021 out-of-sample failure
  of the generic ORB on Nasdaq futures, consistent with RK110's "index edge does not survive
  costs". The paper is unrefereed and single-author. The list's other per-family figures (ORB
  short T = -0.58, Asia expansion T = -11.52, liquidity grab T = -14.12, the MGC
  mean-reversion results) are not in the abstracts, and the v1 and v2 abstracts name MNQ only.
* **RK168**: Bordonado, C., Molnár, P., Samdal, S. R. (2017). "VIX Exchange Traded Products:
  Price Discovery, Hedging, and Trading Strategy." *Journal of Futures Markets* 37(2),
  164-183. https://doi.org/10.1002/fut.21786 [checked: abstract] -- the most-traded VIX ETPs'
  performance, price discovery, hedging ability and a trading strategy, about 2009-2014 per the
  library record. It adds ETP-level evidence beside Simon & Campasano's futures-level evidence.
  Its findings were not read.
* **RK168, RK114**: Augustin, P., Cheng, I.-H., Van den Bergen, L. (2021). "Volmageddon and
  the Failure of Short Volatility Products." *Financial Analysts Journal* 77(3), 35-51.
  https://doi.org/10.1080/0015198X.2021.1913040 [checked: summary] -- on 5 February 2018 the
  inverse-VIX ETPs XIV and SVXY lost more than 90% in a day, through a feedback loop of hedge and
  leverage rebalancing under market concentration. It documents the crash risk RK168 lists as
  "short-vol blowups". It does not bear on the term structure used as a regime input.
* **RK285, RK114**: Almeida, C., Freire, G., Hizmeri, R. (2025). "0DTE Asset Pricing."
  Working paper, FMA Derivatives conference 2025.
  https://fmai.memberclicks.net/assets/docs/Derivatives2025/Almeida.pdf [checked: secondary]
  -- a search summary of the abstract reports a high variance risk premium in SPX 0DTE options.
  The PDF could not be extracted, so the list's 1.54-2.95% premium, its negative after-cost
  Sharpe ratios and the decline after daily listings began in May 2022 are unverified. The
  summary also contradicted itself on whether the premium mainly compensates upside or
  downside risk. Out of scope either way: it trades options. The practitioner rule the list
  gives (Schwartz, Cboe 2025: a 10-point SPX iron condor entered mid-day) [checked: cited only].
  *Update, same day:* the full text, read in the
  [2026-12-04 tail-risk review](../2026-12-04-tail-risk-review/README.md), confirms the total
  premium of 1.54-2.95% a year, mainly upside compensation, and negative same-day
  predictability before and after May 2022.

## Corrections to the pasted list

* Simon & Campasano (2014) appeared in *The Journal of Derivatives* 21(3), not the *Journal of
  Futures Markets* (RK168's page has the right venue).
* Bordonado, Molnár & Samdal is 2017, titled "VIX Exchange Traded Products: Price Discovery,
  Hedging, and Trading Strategy". The list gave it Simon & Campasano's title and the year 2016.
* Volatility management (Moreira & Muir) is in scope here: it is RK22 and S4, measured on TQQQ
  and RSP (V18).
* The list's Mesfin figures mix versions: the +14.52 points net is the v2 abstract's, and the
  T = 1.46 is v3's. The GMM regime models and the MGC results are in no abstract read.

## Data questions

None: there is no brief. The rest-of-day setting of X1 runs on the minute bars the warehouse
already holds for the gate's existing probe.

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-04 | catalog (`discovery.py dedupe`) | "intraday momentum", "rest of day", "last half hour", "r_ROD", "first half hour"; Baltussen, Gao, Lammers, Martens | 18 hits | X1, M3, C-RJ1, RK79, C-M1 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "VIX futures basis", "VIX term structure", "contango", "roll yield", "VIX3M"; Simon, Campasano, Bordonado, Molnar, Samdal, Augustin | 8 hits | RK168 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "0DTE", "iron condor", "variance risk premium"; Almeida, Freire, Hizmeri, Schwartz | 5 hits | RK285, RK114 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "straddle", "DiffVol", "volatility mispricing", "dispersion"; Goyal, Saretto | 8 hits, none the rule | Q12, RK87 checked; D1 new |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "Kalman velocity", "Gaussian mixture regime", "gap continuation", "liquidity grab", "Asia session"; Mesfin | 7 hits | RK79, RK110 |
| 2026-12-04 | catalog (`discovery.py dedupe`) | "volatility-managed portfolios"; Moreira, Muir, Cederburg | 5 hits | RK22, RK54 |
| 2026-12-04 | WebSearch | `arXiv 2605.04004 intraday OHLCV signals MNQ MGC walk-forward` | 10 results; arXiv abstracts v1, v2, v3 | Mesfin 2026 |
| 2026-12-04 | WebSearch | `Almeida Freire Hizmeri 0DTE options variance risk premium` | 10 results | Almeida et al. 2025 (secondary) |
| 2026-12-04 | WebSearch | `Goyal Saretto 2009 Cross-section of option returns and volatility` | 10 results; IDEAS and EconPapers records | D1 |
| 2026-12-04 | WebSearch | `Augustin Cheng Van den Bergen Volmageddon` | 10 results; CFA Institute summary | evidence for RK168 |
| 2026-12-04 | WebSearch | `Bordonado Molnár Samdal VIX exchange traded products` | 10 results; IDEAS record | evidence for RK168 |
| 2026-12-04 | WebSearch | `Baltussen Da Lammers Martens hedging demand market intraday momentum` | 10 results; EUR repository and EconPapers abstract | evidence for X1 |
| 2026-12-04 | WebFetch | arXiv PDF 2605.04004, nd.edu intramom.pdf, FMA Almeida.pdf | three PDFs; text not extractable (no PDF tools on the host) | abstracts only |
