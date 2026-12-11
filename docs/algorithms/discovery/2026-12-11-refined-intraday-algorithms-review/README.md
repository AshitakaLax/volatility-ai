# Discovery batch 2026-12-11-refined-intraday-algorithms-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill on
2026-12-11. Ledger entries: [§8D](../../../algorithm_ledger.md#8d-discovery-batches), D47-D55.

## The question

**Aspect:** information (intraday volatility measures feeding the regime, the buy step and buy
pauses)

The owner uploaded an outside specification, "Plausibly Profitable QQQ & TQQQ 1-Minute Bar
Algorithms", holding 13 modules (about 22 numbered algorithms, after the list cut 26 others), and
asked whether they would be good to add to the algorithm ledger. This is a review of a supplied
list (Lead mode): which of its rules the catalog lacks, which have a form the owner's rules
allow, and which could move this project's results given what has already been measured. The
list's own "cut" table was not reviewed beyond noting the entries the catalog holds.

## Already in the catalog

| Lead (the list's ID) | Catalog entry | New evidence found? |
|---|---|---|
| #74 TQQQ EOD rebalancing-flow gate | C-MS6 (built: `letf_rebalance_demand`), X1 | no; C-MS6 already records Ivanov & Lenkey's (2018) finding that flows offset most of the effect, which the list does not mention |
| #1 Signed jump variation as a re-entry block | D2 (brief, candidate) | no new source; the re-entry form is weaker than D2's regime form (see below) |
| #8 HARQ (the "HARQ-CJ-ON core") | D16 ❌ (measured: cost TQQQ's Daily Ultimate book 29.7 points of CAGR) | yes: the overnight term (#63) is the follow-up D16's failure points to; see below |
| #23 HAR-CJ continuous/jump split, #39 MedRV | D20 ❌ (bipower continuous regime, Andersen, Bollerslev & Diebold 2007, measured) | yes: Andersen, Dobrev & Schaumburg 2012 (MedRV) |
| #13 GJR-GARCH(1,1) | RK195 ⏳ (GARCH for the step and bands) | no |
| #7 Hysteretic dual threshold | N10 (`natr_regime.debounce`, minimum hold) | no; the 2026-12-04 exits review reached the same equivalence |
| #6 Rebalancing-bonus target (k x sigma) | the `vol_scaled_target` sell policy (`research/composition/exit_library.py`) | no; the list gives no source for a "rebalancing bonus" |
| #90 Avellaneda-Stoikov inventory-skewed grid | C-G2 (built), RK246, RK274; sell side: `inventory_pressure` sell policy | no |
| #40 Lo-MacKinlay variance ratio for grid spacing | C-MR4 (built: `mean_reversion.variance_ratio`, dense in chop, wide in trends) | yes: the defining source, below |
| #9 Volume-conditioned reversal lot boost | D24 ❌ (measured: "lot boost after high-volume down days"), D23, X4 | no |
| Baseline numbers (V5 25.38% CAGR at `level` fills; S4 25.81% / 44.38%; N5) | V5, S4, N5 | correct as quoted; the 25.38% is the champion's `level` booking (ledger §10), a screen, not the causal measurement |
| The list's cut table: VPIN, CHL, Grossman-Zhou, BOCPD, HMM, CAViaR and others | RK247, C-MS5, RK23, RK104, RK102 / C-R3, others | not reviewed |

## Summary

Thirteen modules (22 numbered algorithms) screened. Eleven algorithms are already in the catalog, three of them
already measured and rejected here (HARQ D16, the bipower/HAR-CJ family D20, the high-volume lot
boost D24). Nine are new: four briefs and five ledger-only entries. The briefs, in research
order: **D49** (CUSUM on log NATR as a faster turbulent-flip vote) and **D50** (path-dependent
volatility as the regime's measure) act through the regime, the channel the lessons say moves
results, and both keep the overnight gap that sank every intraday challenger; **D48**
(multiplicative component GARCH as the forecaster for C-G3's buy step) is the use the lessons
recommend for forecasts; **D47** (drift-burst buy pause) is the list's most distinctive idea but
a buy gate, which has moved CAGR about half a point here. The main correction to the list: its
"gold-standard" daily variance core (HARQ, HAR-CJ, MedRV, pre-averaged RV) is the family this
repository measured as far worse than NATR, because session-only variance misses the overnight
gap.

## Candidates

Every lead considered, in triage order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D49 | [CUSUM Volatility-Break Regime Trigger](cusum-volatility-break-regime-trigger.md) | Page 1954; Gösmann & Ziggel 2018 | brief | candidate | a faster detector on NATR's own measure, for the regime exit; thin trading evidence |
| D50 | [Path-Dependent Volatility Regime](path-dependent-volatility-regime.md) | Guyon & Lekeufack 2023 | brief | candidate | asymmetric, long-memory forecast from close-to-close returns (overnight included) |
| D48 | [Multiplicative Component GARCH Grid Step](multiplicative-component-garch-grid-step.md) | Engle & Sokalska 2012 | brief | candidate | a time-of-day-shaped forecast for C-G3's step; the champion's step is fixed |
| D47 | [Drift Burst Flash-Crash Buy Pause](drift-burst-flash-crash-buy-pause.md) | Christensen, Oomen & Renò 2022 | brief | candidate | pauses rungs in a minute-scale cascade; a buy gate (L3) |
| D51 | Lee-Mykland intraday jump pause (#18, with #56's diurnal factor) | Lee & Mykland 2008; Boudt et al. 2011 | ledger only | reference_only | the pause starts after the jump bar has filled its rungs; test only as D47's variant |
| D52 | Pre-averaged RV and bipower variation (New-1) | Jacod et al. 2009; Podolskij & Vetter 2009 | ledger only | reference_only | an estimator; as a regime measure it repeats D16/D20's failure |
| D53 | FHS expected-shortfall sizer (#84) | Barone-Adesi et al. 1999 | ledger only | reference_only | volatility targeting times a slow tail multiplier; D10 had no effect |
| D54 | Partial adjustment of S4 lots (#29) | Gârleanu & Pedersen 2013 | ledger only | not_useful | S4 scales each new buy; no position to trade toward, so no turnover to cut |
| D55 | NR7 target multiplier (#27) | Crabel 1990 | ledger only | not_useful | practitioner-only; volatility persistence argues against its premise |
| - | Signed jump variation re-entry block (#1) | Patton & Sheppard 2015 | evidence for D2 | - | D2's measures in a re-entry role; re-entry filters cost the grid its rebounds |
| - | HARQ-CJ-ON core (#8, #23, #63) | Bollerslev et al. 2016; Andersen et al. 2007 | evidence for D16, D20 | - | measured and rejected; the overnight term is a pre-registered follow-up, below |
| - | MedRV (#39) | Andersen, Dobrev & Schaumburg 2012 | evidence for D20 | - | a jump-robust continuous variance, D20's channel and input |
| - | GJR-GARCH (#13) | Glosten, Jagannathan & Runkle 1993 | evidence for RK195 | - | an asymmetric GARCH, RK195's family; D50's comparison |
| - | Hysteretic dual threshold (#7) | the list | evidence for N10 | - | the minimum hold does the same job; no source given |
| - | CUSUM on log RV (#91, the list's input) | the list | folded into D49 | - | D49 uses log NATR instead |
| - | Rebalancing-bonus target + NR7 (#6) | the list | equivalent to `vol_scaled_target`; NR7 is D55 | - | no source for the bonus |
| - | AS-Grid (#90) | Avellaneda & Stoikov 2008 | equivalent to C-G2, RK246, RK274 | - | built; the sell side is `inventory_pressure` |
| - | Variance ratio spacing (#40) | Lo & MacKinlay 1988 | evidence for C-MR4 | - | built; the defining source was missing |
| - | Volume-conditioned reversal boost (#9) | the list | equivalent to D24's lot-boost form | - | measured and rejected |
| - | EOD rebalancing gate (#74) | Cheng & Madhavan 2009 | equivalent to C-MS6 | - | built; contested |
| - | WSD diurnal normaliser (#56) | Boudt, Croux & Laurent 2011 | a component, cited in D48 and D51 | - | not a rule on its own |

## Research order

1. **D49**: the cheapest regime challenger (daily bars, two parameters, no new data), in the
   channel that moves results; run first as an OR vote with NATR's turbulent flip.
2. **D50**: the second regime challenger; its sigma-only variant settles whether the asymmetry
   is what helps. Shares D49's harness.
3. **D48**: only after C-G3's volatility-scaled step has been measured against the fixed step;
   if C-G3 does not help, D48 cannot.
4. **D47**: an engine-only intraday gate; count TQQQ's bursts on calm sessions first, since a
   calm-grid lever acts only there.

## New evidence for existing entries

* **D16, D20** (HARQ and bipower regimes, rejected): the list's HAR-ON term adds the overnight
  squared return r_on^2 = ln(O_t / C_{t-1})^2 as its own regressor and flags sessions where its
  share of total variance exceeds 0.5. D16's and D20's pages attribute their failure to missing
  the overnight gap, so a HARQ-ON regime is the one variant worth a single pre-registered run
  before the family is closed. The list gives no source for the term; it is not a new ID.
* **D20** (bipower continuous regime): Andersen, T. G., Dobrev, D., Schaumburg, E. (2012).
  "Jump-robust volatility estimation using nearest neighbor truncation." *Journal of
  Econometrics* 169(1), 75-93. NBER WP 15533. [checked: abstract] -- MedRV, the median of
  three adjacent absolute returns, squared and scaled, is more efficient than tripower variation
  and more robust to jumps and zero returns. A better continuous-variance estimator does not
  touch D20's failure (the overnight gap).
* **C-MR4** (mean-reversion diagnostics): Lo, A. W., MacKinlay, A. C. (1988). "Stock market
  prices do not follow random walks: evidence from a simple specification test." *Review of
  Financial Studies* 1(1), 41-66. [checked: abstract] -- the variance-ratio test C-MR4's
  `variance_ratio` implements; weekly index returns reject the random walk (1962-1985), mostly
  from small stocks, and the authors stress that rejection does not imply mean reversion. A later
  study on 1950-2013 weekly data reached different conclusions (search summary). The list's
  thresholds (VR < 0.85 tighten the step 0.85x, VR > 1.15 widen it 1.25x) are a
  parameterisation for C-MR4's probe.
* **D2** (signed-jump regime): no new source. The list's form blocks next-day re-entry when the
  5-day EMA of dJ2 / RV is in its bottom 20th percentile. Market-state signals found that every
  re-entry condition that moved the TQQQ book by more than a point cost it 3.8-33 points of CAGR,
  and D32 (semibeta re-entry) was rejected, so D2's regime form remains the one to test.
* **C-MS6** (EOD rebalancing flow): no new source. The list's rule (pause buys 15:35-16:00 when
  the session is beyond ±1.5%) is C-MS6's stated fit, which X1 already covers.

## Corrections to the pasted list

* **The variance core is the rejected family.** HARQ (D16), the bipower/HAR-CJ continuous split
  (D20) and total 5-minute variance were measured here as the regime's measure and cost the TQQQ
  Daily Ultimate book 17-30 points of CAGR; noise-robust estimators (PRV, PBV, MedRV) do not
  address why.
* **Five of the 13 modules are wholly in the catalog and four more partly** (table above); C-MS6, C-G2, C-MR4 and the two sell policies are already built.
* **The drift-burst arXiv number is right but late**: arXiv 2601.08974 is a 2026 posting of the
  November 2020 draft; the journal article is *Journal of Econometrics* 227(2), 461-497
  (doi:10.1016/j.jeconom.2020.11.004). Its "about 71% revert, R² 21-51%" could not be
  verified (the full text was unreachable from this session).
* **#29's turnover premise does not hold here**: S4 scales the size of each new buy; it never
  rebalances a position.
* **#74's "directly exploits a known flow" overstates it**: Ivanov & Lenkey (2018, as C-MS6 cites)
  find fund flows offset most of the rebalancing demand.
* **The PRV formula's bias term is garbled**: "- psi1 / (2 theta^2 psi2) * omega^2 * 2n" mixes
  a per-observation noise variance with an n-scaled one; take the correction from Jacod et al.
  (2009) directly if D52 is ever built.

## Data questions

None blocks a brief. Every brief runs on the fund's and QQQ's daily and minute bars, which the
owner's warehouse holds from 2016 (the recent studies used them). This cloud checkout has no
warehouse, so nothing here could be computed.

| Input | Key | Needed by | Options |
|---|---|---|---|
| TQQQ and QQQ 1-minute bars | `ohlcv_intraday` | D47, D48 | the owner's warehouse; else `cli.py fetch-data --timeframe 1Min` (Alpaca credentials) and `tools/build_warehouse.py --ingest` |
| Daily OHLC of TQQQ and QQQ | `ohlcv_daily` | D49, D50 | the warehouse, or Yahoo closes in `data/external/` |

## Dropped

| Lead | Why |
|---|---|
| The list's adapters (percentile-rank regime, sigma-to-spacing clip, refit-and-fallback protocol, OMS pause state) | plumbing for the modules above, not algorithms |
| "Validate via C-ML3/C-ML4 (CPCV, DSR, PBO)" | the project's measurement protocol already requires deflated Sharpe or PBO for selection |

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-11 | catalog (`discovery.py dedupe`) | 20 term sets: drift burst / flash crash; Lee-Mykland / jump test; weighted standard deviation / diurnal / Boudt; leveraged ETF rebalancing / Cheng / Madhavan; signed jump / semivariance / Patton; mcGARCH / Engle / Sokalska; pre-averaging / Podolskij / Jacod; MedRV / Dobrev; HAR-CJ / HAR-ON / Corsi; PDV / Guyon; GJR / GARCH; hysteresis / dual threshold; CUSUM / ICSS / Inclán / Ziggel; rebalancing bonus / volatility pumping; NR7 / narrow range / Crabel; Avellaneda / inventory skew; variance ratio / Lo-MacKinlay; FHS / expected shortfall; partial adjustment / Gârleanu; volume reversal / capitulation | about 120 hits | C-MS6, D2, D16, D20, RK195, N10, C-G2, RK246, RK274, C-MR4, D23, D24, X4, RK104, RK247 |
| 2026-12-11 | ledger and code (grep) | the same authors and terms; `vol_scaled_target`, `inventory_pressure`, `vol_target` in `research/` | counts and lines | the two sell policies; S4 scales each new lot |
| 2026-12-11 | Crossref, OpenAlex | drift burst | refused by this session's network policy | none |
| 2026-12-11 | WebSearch | `Christensen Oomen Renò "The drift burst hypothesis" Journal of Econometrics 2022 227(2) mean reversion` | 10 results; EconPapers, arXiv, CREATES | D47's citation and abstract |
| 2026-12-11 | WebSearch | `arXiv 2601.08974` | 10 unrelated results | none (identified by the previous query) |
| 2026-12-11 | WebSearch | Engle & Sokalska 2012 title | 10 results; IDEAS, NYU archive | D48 |
| 2026-12-11 | WebSearch | Guyon & Lekeufack "Volatility is (mostly) path-dependent" | 10 results; EconPapers, SSRN, follow-up papers | D50 |
| 2026-12-11 | WebSearch | Lee & Mykland 2008 title | 10 results; RFS record, author PDF | D51 |
| 2026-12-11 | WebSearch | Boudt, Croux & Laurent 2011 title | 10 results; IDEAS, EconPapers | D48, D51 |
| 2026-12-11 | WebSearch | `drift burst test critique volatility burst ... Laurent Shi` | 10 results | Laurent & Shi 2018; Renò's volatility-burst test (D47 "Against") |
| 2026-12-11 | WebSearch | `intraday jump detection trading strategy Lee-Mykland jump reversal ... ETF` | 10 results | Van Tassel's replication (over-counts at open and close); no ETF trading test |
| 2026-12-11 | WebSearch | `CUSUM volatility change point detection trading strategy ... Inclán Tiao` | 10 results | Gösmann & Ziggel 2018; Höchstötter & Safarian |
| 2026-12-11 | WebSearch | `Gösmann Ziggel 2018 Journal of Asset Management volatility change points` | 10 results; IDEAS, EconBiz | D49 |
| 2026-12-11 | WebSearch | Lo & MacKinlay 1988 title | 10 results; MIT, NBER, IDEAS | evidence for C-MR4 |
| 2026-12-11 | WebSearch | Andersen, Dobrev & Schaumburg 2012 title | 10 results; NBER, NY Fed, EconPapers | evidence for D20 |
| 2026-12-11 | WebFetch | arxiv.org/html/2601.08974 (full text) | unreachable from this session | none |
