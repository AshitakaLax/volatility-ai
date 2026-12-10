# Market-state signals: do 24 outside volatility signals improve the Daily Ultimate book?

2026-12-05 · Measured · `research/strategies/market_state_signals.py`,
`research/strategies/daily_ultimate_forms.py`, `research/strategies/market_state_screens.py`,
`tools/probe_market_state_signals.py`, `tools/build_market_state_inputs.py`

## The ask

The owner uploaded an outside list of 43 "novel volatility-harvesting strategies" and asked
for each to be researched with the algo-research skill, duplicates ignored, the new ones
added to the ledger, and then "a large number of simulations against TQQQ and RSP, or
whichever fund is needed for the algorithm, to evaluate the effectiveness of each of the
newly added strategies", documented in the most informative way. The bar is the brief's:
better return for the drawdown taken, with 2022 counting as much as CAGR.

Of the 43, four were already in the catalog and 39 are new (D8-D46). 24 ran on data already
here and were measured first. Fifteen needed data the repository did not hold; on the
owner's word the free ones were then fetched (`tools/fetch_research_inputs.py`, round 2b),
which brought four more candidates into the study (D29 geopolitical risk, D30 risk aversion
and uncertainty, D36 gold over platinum, D44 FINRA short volume) and gave D40 its published
commercial-paper spread and D46 point-in-time NFCI. Eleven remain blocked on paid data or on
help from the owner (see "Open"). The follow-up study of the two candidates this one found
worth it is [governor-votes.md](governor-votes.md).

## Answer

**No candidate is ready to change a configuration.** 28 candidates were measured (24 on
data already here, four more once the free data was fetched), in 174 forms on the Daily
Ultimate book (TQQQ, and RSP with its distances scaled), with time-shifted nulls beside them.
The two worth a study were then studied ([governor-votes.md](governor-votes.md)): as pauses
beside the risk governor, EPU (D39) carries the plain book's gain but does not replace the
governor on the reserve, the bond variance premium (D45) hurts as a pause, and the rule fixed
in advance picked arms that failed from 2022 on.

| Outcome | Candidates |
|---|---|
| **Studied** ([governor-votes.md](governor-votes.md)) | D39 EPU pause: TQQQ Calmar 1.613 to 1.901 here, ahead of 19 of 20 shifted nulls; in the follow-up, "governor or EPU" beat the governor on the plain book in most stress paths, but no arm cleared the bar. D45 bond variance premium: the only decisive screen, but neither a wider step nor a pause carried it into the book |
| **Candidates** (a gain on one fund, thin or chosen after the fact) | D11 dispersion pause (Calmar +0.26, null 0.90, -4.1 points of CAGR, fragile), D15 skewness pause (+0.15, post-hoc 1.00), D25 MAX 3-session pause (+0.35, post-hoc 0.95), D27 near-52-week-high re-entry on RSP (RSP 2022 +8.8 points, post-hoc 1.00), D30 BEX uncertainty pause (+0.37 at the 90th percentile; in-sample loadings), D44 short-volume tightening (+0.05, null 1.00) |
| **Reference only** (no measurable effect on the book) | D10, D12, D22, D23, D26, D28, D34, D40 (its OFR-proxy gain did not survive the published spread), D41, D46 (nothing on point-in-time NFCI) |
| **Rejected** (measured against on the book) | D9, D16, D18, D20, D24, D29, D32, D35, D36, D42 |

What the study shows beyond the single candidates:

- **NATR(14) on the fund's own daily range stays the regime's measure.** Every replacement
  lost heavily on TQQQ: HARQ -29.7 points of CAGR, bipower -17.2 (total 5-minute variance the
  same, so the jumps are not the issue), the two-factor range model -13.2. Intraday-only
  variance misses the overnight gaps that NATR's true range carries, and faster measures flip
  more (233 flips for HARQ against NATR's 67). Taking NATR from QQQ's bars instead of
  TQQQ's also cost (33.7% CAGR at 42.1% drawdown against 48.2% at 29.9%).
- **Re-entry filters cost TQQQ** (D9 -15.3, D18 -16.6, D24 -25.8, D32 -28.5 points of CAGR):
  every one delays re-entry after a regime exit, and the rebounds it misses are where this
  book earns. The one exception is RSP, where D27's filter kept the book out of 2022's bear
  rallies.
- **What helped was always a pause (or wider step) on the calm grid, and always in the same
  episode**: the September 2021 to April 2023 drawdown, the plain book's worst (29.9%). EPU,
  dispersion, funding stress, MAX and MOVE each cut it by 1.2 to 6.6 points. This is the risk
  governor's finding again, from different inputs: outside data helps as a pause, not as a
  veto or a re-entry gate.
- **Most levers barely touch the book.** A lever on the calm grid acts only on calm sessions,
  and most of these flags fall on turbulent ones (the FTS pause: 32 of 265 calm; the
  stock-bond rule: none of 80 on TQQQ).
- **Multiple testing.** 21 primary forms had nulls; at a null rank of 0.85 or better about 3
  would pass by chance, and 3 did (D39, D11, D40). The study cannot say these three are real;
  it can say they point the same way as the governor's measured pause, in the same episode.

## What it builds on

- **L1, L3, L7** ([lessons](README.md#what-has-been-learned)): the regime decides most of a
  book's result; gates and sizers are refinements; every regime flip costs. Most candidates
  here are refinements, three challenge the regime's measure itself (D16, D20, D35).
- **The risk governor** ([risk-governor.md](risk-governor.md)): outside data helped only as a
  4-of-5 buy pause, and as a veto on the regime or an override it cost return. Several
  candidates are single-signal pauses or vetoes; this study measures each alone.
- **Daily Ultimate** ([daily-ultimate.md](daily-ultimate.md)): the book every run trades,
  `config/daily_ultimate_tqqq.yaml`, as the paper trial runs it.
- The discovery batch ([2026-12-05-volatility-round2-review](../algorithms/discovery/2026-12-05-volatility-round2-review/README.md))
  holds the triage of all 43 leads and the citation checks.

## What was built

Research code only; nothing registered, no live config touched.

| Piece | What it does |
|---|---|
| `market_state_signals.py` | Every candidate's daily reading, causal by construction (trailing windows; thresholds from the sessions before the reading), the 5-minute measures (RV, RQ, bipower, jumps, realized skewness, closing-window moves, semibeta sums), HAR/HARQ forecasts, the two-factor range model, the option-expiration calendar, and `build_regime`, which reproduces the book's own NATR regime date for date and adds four modifiers (re-entry condition, veto, flip veto, re-entry run) |
| `daily_ultimate_forms.py` | `DailyUltimateForms`, Daily Ultimate with three date-keyed levers on the calm grid: a lot multiplier, a buy-step multiplier, and a profit-only target tightening (sales stay profit-target sales, checked by the no-loss guard). With no maps it is Daily Ultimate (tested) |
| `market_state_screens.py` | Each candidate's information as an exposure for `tools/algo_eval.py` |
| `tools/build_market_state_inputs.py` | The daily series the screens read, derived from warehouse minute bars, into `data/derived/market_state/` (git-ignored) |
| `tools/probe_market_state_signals.py` | The engine study: stages `base`, `forms`, `null`, and the report |
| `research/tests/test_market_state_signals.py` | 72 tests: every screened rule unchanged when later rows are removed, the regime builder equal to `IncrementalNatrRegime`, the levers acting on their sessions only and never selling below cost |

## How it was measured

**The engine study (the result that decides).** Every run is the Daily Ultimate book measured
as [Measuring](README.md#measuring) and `tools/probe_daily_ultimate.py` measure one: the real
engine, causal intrabar fills, dynamic slippage (0.5 bp + 0.3 x the bar's range), no cash
yield, warehouse minute bars from 2016-01-04, scored from 2017-01-03, 2017-2021 and 2022 on
reported apart. TQQQ trades `config/daily_ultimate_tqqq.yaml` exactly; RSP trades the same
design with every price distance scaled by RSP's daily volatility over TQQQ's (0.269), as the
Daily Ultimate study's `funds` stage scaled a fund. (The live RSP book is `ultimate_rsp`, a
different, exposure-based strategy; these RSP runs ask whether a signal helps a grid on RSP.)

- `base` (5 runs): each fund's plain book; the regime rebuilt by `build_regime` and injected
  (it reproduces the plain book exactly, CAGR and drawdown to the cent); and for TQQQ the
  regime computed from QQQ's bars instead of TQQQ's.
- `forms` (144 runs): 24 candidates x 3 forms x 2 funds. Each candidate's primary form and two
  variants were fixed before any run, from the candidate list's own baseline and variants;
  each eval folder's README is the pre-registration.
- `null` (840 runs): every primary form that is not a regime replacement, run again 20 times
  with its signal moved round its own calendar by a random offset of at least a year: the same
  number of flagged sessions, the wrong dates. The null rank is the share of those 20 whose
  Calmar the real signal beats.
- `nullx` (120 runs, post hoc): the same null for the six best variants, chosen after the
  forms stage and marked * wherever quoted.
- Round 2b, once the data was fetched: `forms` for D29, D30, D36 and D44 and the added forms
  of D40 (c) and D46 (c, d) (30 runs); `null` for the four new primaries (160); `null2b` for
  D40 c and D46 c, which replace their primaries' data (80). 1,379 engine runs in all.

Market-state inputs are QQQ's, the same for both funds (the candidates were specified on
QQQ); a regime replacement reads the traded fund's own bars, like the NATR it replaces.

**The screens (the information, isolated).** `tools/algo_eval.py`, one folder per candidate in
`docs/algorithms/evals/`: each form read as an exposure on daily closes (a risk-off flag is
cash, a multiplier is the exposure, a re-entry condition is long-or-cash, a regime measure is
long below its 100-session median), against 200 exposure-matched circular shifts, on TQQQ,
RSP and the core six (QQQ SPY IWM TLT GLD AAPL), next-close execution, 5 bps a unit of
turnover. A causality audit truncates every input at many points. An independent judge
subagent, reading only each folder, set each tier.

## Results

### The baselines

| Run | CAGR | Max DD | Calmar | 2017-21 CAGR | 2022 on CAGR | 2022 |
|---|---:|---:|---:|---:|---:|---:|
| TQQQ, plain book | 48.23% | 29.89% | 1.613 | 73.84% | 26.18% | -12.26% |
| TQQQ, regime rebuilt and injected | 48.23% | 29.89% | 1.613 | 73.84% | 26.18% | -12.26% |
| TQQQ, regime from QQQ's bars | 33.66% | 42.06% | 0.800 | 56.76% | 13.74% | -31.92% |
| RSP, plain book | 5.52% | 21.02% | 0.263 | 8.65% | 2.45% | -10.24% |
| RSP, regime rebuilt and injected | 5.52% | 21.02% | 0.263 | 8.65% | 2.45% | -10.24% |

The injected replica equals the plain book to the cent on both funds, so every regime form below is measured against the same regime code. RSP's scaled book (5.5% CAGR at 21.0%) trails RSP's buy-and-hold over the window; it is a test bed for the signals, not a recommendation for RSP.
### Every candidate

| ID | Candidate | Screen tier (skill) | Best form on TQQQ (ΔCalmar) | Best form on RSP (ΔCalmar) | Verdict |
|---|---|---|---|---|---|
| D9 | [VVIX Volatility-of-Volatility Gate](../algorithms/vvix-volatility-of-volatility-gate.md) | marginal (+34) | p (-0.095) | p (-0.012) | rejected |
| D10 | [Higher-Moment Tail-Risk Sizer](../algorithms/higher-moment-tail-risk-sizer.md) | marginal (+22) | p (+0.016) | a (+0.005) | reference_only |
| D11 | [Cross-Sectional Return Dispersion Gate](../algorithms/cross-sectional-return-dispersion-gate.md) | marginal (+14) | p (+0.259) | b (+0.004) | candidate |
| D12 | [Overnight-Daytime Tug of War](../algorithms/overnight-daytime-tug-of-war.md) | moderate (+46) | b (+0.137) | a (-0.000) | reference_only |
| D15 | [Intraday Realized Skewness](../algorithms/intraday-realized-skewness.md) | harmful (-25) | b (+0.145) | b (+0.015) | candidate |
| D16 | [HARQ Realized-Volatility Regime](../algorithms/harq-realized-volatility-regime.md) | harmful (-36) | b (-0.100) | b (-0.031) | rejected |
| D18 | [Variance Risk Premium Timing](../algorithms/variance-risk-premium-timing.md) | harmful (-94) | b (-0.020) | b (+0.001) | rejected |
| D20 | [Bipower Continuous-Volatility Regime](../algorithms/bipower-continuous-volatility-regime.md) | negligible (-22) | b (-0.774) | a (-0.002) | rejected |
| D22 | [Option-Expiration Calendar](../algorithms/option-expiration-calendar.md) | harmful (-48) | p (+0.005) | a (+0.003) | reference_only |
| D23 | [Volume-Return Autocorrelation (c2)](../algorithms/volume-return-autocorrelation-c2.md) | harmful (-85) | p (+0.009) | p (+0.000) | reference_only |
| D24 | [High-Volume Return Premium](../algorithms/high-volume-return-premium.md) | harmful (-40) | a (-0.009) | a (+0.000) | rejected |
| D25 | [MAX Lottery-Return Gate](../algorithms/max-lottery-return-gate.md) | negligible (+0) | b (+0.351) | p (+0.011) | candidate |
| D26 | [Closing-Auction Deviation Reversion](../algorithms/closing-auction-deviation-reversion.md) | harmful (-36) | a (+0.000) | a (-0.000) | reference_only |
| D27 | [Dual Anchor: 52-Week and Historical High](../algorithms/dual-anchor-52-week-and-historical-high.md) | moderate (+59) | b (-0.050) | a (+0.055) | candidate |
| D28 | [News-Conditioned Selloff Triage](../algorithms/news-conditioned-selloff-triage.md) | negligible (-18) | b (+0.007) | a (+0.000) | reference_only |
| D32 | [Realized Semibeta Reentry](../algorithms/realized-semibeta-reentry.md) | harmful (-84) | b (-0.031) | b (+0.001) | rejected |
| D34 | [Flight-to-Safety Regime](../algorithms/flight-to-safety-regime.md) | moderate (+52) | p (+0.017) | p (-0.005) | reference_only |
| D35 | [Two-Factor Range Volatility Regime](../algorithms/two-factor-range-volatility-regime.md) | negligible (+26) | a (-0.000) | p (+0.019) | rejected |
| D39 | [Economic Policy Uncertainty Gate](../algorithms/economic-policy-uncertainty-gate.md) | moderate (+32) | a (+0.354) | p (-0.001) | worth_testing |
| D40 | [Funding-Liquidity Spread Gate](../algorithms/funding-liquidity-spread-gate.md) | moderate (+32) | p (+0.203) | p (+0.006) | reference_only |
| D41 | [Stock-Bond Correlation Regime](../algorithms/stock-bond-correlation-regime.md) | harmful (-60) | a (-0.000) | a (+0.001) | reference_only |
| D42 | [Yield-Curve Inversion Conditioning](../algorithms/yield-curve-inversion-conditioning.md) | harmful (-27) | b (-0.022) | b (+0.004) | rejected |
| D45 | [Bond Variance Risk Premium Gate](../algorithms/bond-variance-risk-premium-gate.md) | decisive (+94) | b (+0.101) | b (+0.002) | worth_testing |
| D46 | [NFCI Growth-at-Risk Gate](../algorithms/nfci-growth-at-risk-gate.md) | marginal (+30) | a (+0.038) | a (+0.005) | reference_only |
| D29 | [Geopolitical Risk Gate](../algorithms/geopolitical-risk-gate.md) | harmful (-80) | a (+0.138) | a (+0.014) | rejected |
| D30 | [Risk Aversion versus Uncertainty Triage](../algorithms/risk-aversion-versus-uncertainty-triage.md) | marginal (+34) | a (+0.373) | a (+0.004) | candidate |
| D36 | [Gold-to-Platinum Ratio](../algorithms/gold-to-platinum-ratio.md) | harmful (-56) | p (-0.078) | b (-0.002) | rejected |
| D44 | [Short-Sale Volume Ratio](../algorithms/short-sale-volume-ratio.md) | moderate (+49) | p (+0.046) | b (+0.015) | candidate |

The screen tier is the independent judge's, on the primary form's information (each page has the per-form table). "Best form" is the form with the highest ΔCalmar on that fund.
### Every form on TQQQ, ranked by ΔCalmar

Against the plain book (CAGR 48.23%, max drawdown 29.89%, Calmar 1.613, 2022 -12.26%). Flagged (calm): sessions the lever was set, and how many of them the book was calm on, the only sessions a calm-grid lever can act on; for a regime form, the sessions it was calm. Null rank: the share of 20 time-shifted copies whose Calmar the real signal beats (* = post-hoc null, run after the forms stage for its best variants).

| Rank | Candidate | Form | Lever | Flagged (calm) | ΔCAGR | ΔMax DD | ΔCalmar | Δ2022 | Δ 2022-on CAGR | Null rank |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | a: pause while uncertainty > 90th pct | pause | 343 | -0.02 | -5.62 | +0.373 | +7.37 | +2.09 | - |
| 2 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | a: pause: EPU EMA(5) > 85th pct | pause | 363 (110) | -0.33 | -5.54 | +0.354 | +7.44 | +1.18 | 0.90 * |
| 3 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | b: pause 3 sessions after MAX(21) > 85th pct | pause | 543 (98) | -2.36 | -6.55 | +0.351 | +8.95 | +0.24 | 0.95 * |
| 4 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | p: pause: EPU EMA(5) > 90th pct | pause | 238 (57) | +0.86 | -4.08 | +0.288 | +5.34 | +0.19 | 0.95 |
| 5 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | p: pause: CSRD(21) > 80th pct | pause | 703 (149) | -4.06 | -6.30 | +0.259 | +8.80 | -1.60 | 0.90 |
| 6 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | p: pause: OFR funding stress > 85th pct and rising | pause | 406 (72) | +0.80 | -2.90 | +0.203 | +0.03 | +0.88 | 0.85 |
| 7 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | b: pause: RSK(5d) > 90th pct | pause | 272 (118) | +0.65 | -2.09 | +0.145 | -0.02 | +1.64 | 1.00 * |
| 8 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | a: pause 3 sessions after total GPR > 95th pct | pause | 393 | -2.11 | -3.56 | +0.138 | -0.08 | -2.43 | - |
| 9 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | b: re-entry only while ABNR(21) > median | reentry | 976 calm | -8.79 | -7.36 | +0.137 | +8.18 | -5.78 | 0.55 * |
| 10 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | b: step x1.25: MOVE > 85th pct | step | 534 (137) | +0.94 | -1.21 | +0.101 | +0.11 | +1.33 | 1.00 * |
| 11 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | multi | 771 | -3.99 | -3.45 | +0.059 | +8.57 | +0.17 | 0.90 |
| 12 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | p: tighten 25% after a heavy-shorting up day | tighten | 96 | +0.17 | -0.73 | +0.046 | +0.02 | -0.11 | 1.00 |
| 13 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | b: pause 2 sessions after a heavy-shorting up day | pause | 188 | -0.78 | -1.19 | +0.040 | -0.02 | -0.74 | - |
| 14 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | a: step x1.25: NFCI > 80th pct of 52 weeks | step | 594 (83) | +0.41 | -0.45 | +0.038 | +0.09 | +0.50 | - |
| 15 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | p: pause 5 sessions after an FTS day | pause | 265 (32) | +0.50 | -0.00 | +0.017 | +0.00 | +0.86 | 0.65 |
| 16 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | p: lot x0.75: SKEW > 75th pct | lot | 904 (607) | -0.13 | -0.37 | +0.016 | -0.02 | +0.12 | 0.40 |
| 17 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | p: step x1.25: bond VRP > 85th pct | step | 539 (271) | +0.46 | +0.00 | +0.015 | +0.00 | +0.79 | 0.55 |
| 18 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | p: pause: c2>0 on a high-volume down day (63) | pause | 110 (27) | +0.25 | -0.01 | +0.009 | +0.00 | +0.31 | 0.60 |
| 19 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | pause | 325 | -0.88 | -0.68 | +0.007 | -0.03 | -0.66 | 0.60 |
| 20 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | step | 486 | +0.26 | +0.03 | +0.007 | +0.09 | +0.30 | - |
| 21 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | p: tighten 25%: MAX(21) > 85th pct | tighten | 504 (90) | +0.16 | -0.03 | +0.007 | +0.01 | +0.05 | 0.50 |
| 22 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | b: step x1.5 for 5 sessions after a news-day selloff | step | 181 (41) | +0.20 | +0.00 | +0.007 | +0.00 | +0.34 | - |
| 23 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | a: lot x0.5: SKEW > 75th pct | lot | 904 (607) | -1.29 | -0.91 | +0.006 | -0.10 | -0.30 | - |
| 24 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | p: step x1.25 the session after monthly OpEx | step | 131 (59) | +0.03 | -0.08 | +0.005 | +0.00 | +0.01 | 0.55 |
| 25 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | b: tighten 20%: EPU EMA(5) > 90th pct | tighten | 238 (57) | +0.02 | -0.03 | +0.002 | +0.01 | -0.20 | - |
| 26 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | p: step x1.5 the session after a news-day selloff | step | 39 (10) | +0.03 | +0.00 | +0.001 | +0.00 | +0.05 | 0.50 |
| 27 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | b: step x1.25 the session after quarterly OpEx | step | 43 (17) | +0.02 | +0.00 | +0.001 | +0.00 | +0.04 | - |
| 28 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | b: no re-entry for 10 sessions after an FTS cluster | reentry | 1183 calm | +0.28 | +0.17 | +0.000 | -0.05 | +1.78 | - |
| 29 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | a: lot x1.25 next session after a down close spike (0.3%) | lot | 15 (2) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 30 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | a: flip veto on jump-dominated days (JV/RV > 0.4) | keepcalm | 1192 calm | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 31 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | p: re-entry only while VRP > 0 | reentry | 1192 calm | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.10 |
| 32 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | a: re-entry only while near52 > 0.85 | reentry | 1192 calm | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 33 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | p: take profits next session after an up close spike (0.3%) | tighten | 9 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.75 |
| 34 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | b: take profits next session after an up close spike (0.5%) | tighten | 2 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 35 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | p: step x1.25: NFCI > 0 and rising over 4 weeks | step | 29 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.10 |
| 36 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | step | 80 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.25 |
| 37 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | b: step x1.25: ANFCI > 0 and rising | step | 29 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 38 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | c: step x1.25: point-in-time NFCI > 0 and rising | step | 9 | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.30 |
| 39 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | step | 136 (1) | -0.00 | +0.00 | -0.000 | +0.00 | -0.00 | - |
| 40 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | b: re-entry only while rho(63) < 0 or TLT rising | reentry | 1144 calm | -0.02 | -0.01 | -0.000 | +0.00 | -0.08 | - |
| 41 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | a: lot x1.25 on a transient range spike | lot | 88 (4) | -0.01 | +0.00 | -0.000 | +0.00 | -0.02 | - |
| 42 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | a: lot x1.25 the session after a quiet-day selloff | lot | 159 (24) | -0.07 | +0.00 | -0.002 | +0.00 | -0.09 | - |
| 43 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | a: tighten 25% after an up day with the 5-day EMA of shorting high | tighten | 69 | -0.11 | -0.02 | -0.003 | -0.02 | +0.39 | - |
| 44 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | p: lot x1.25: ABNR(21) > 75th pct | lot | 463 (190) | +0.01 | +0.09 | -0.004 | +0.00 | +0.01 | 0.60 |
| 45 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | a: pause: c2>0 on a high-volume down day (126) | pause | 112 (16) | -0.15 | +0.00 | -0.005 | +0.00 | -0.26 | - |
| 46 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | b: lot x1.25: c2<0 on a high-volume down day | lot | 198 (38) | -0.17 | +0.04 | -0.008 | -0.01 | -0.19 | - |
| 47 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | b: pause 3 sessions after GPR threats > 90th pct | pause | 731 | -4.83 | -2.87 | -0.008 | -0.81 | -5.14 | - |
| 48 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | a: lot x1.25 after a high-volume down day | lot | 245 (55) | -0.20 | +0.04 | -0.009 | +0.00 | -0.30 | - |
| 49 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | p: tighten 25%: RSK(5d) > 85th pct | tighten | 397 (166) | -0.29 | +0.01 | -0.010 | -0.03 | +0.22 | 0.35 |
| 50 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | a: tighten 20% on OpEx day | tighten | 131 (60) | -0.35 | -0.02 | -0.010 | -0.01 | -0.51 | - |
| 51 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | b: step x1.25: CSRD(21) > 80th pct | step | 703 (149) | -0.33 | +0.00 | -0.011 | +0.02 | -0.34 | - |
| 52 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | a: tighten 25%: MAX3(21) > 85th pct | tighten | 476 (70) | -0.34 | +0.04 | -0.014 | -0.01 | -0.26 | - |
| 53 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | a: tighten 25%: RSK(1d) > 85th pct | tighten | 391 (201) | -0.34 | +0.16 | -0.020 | -0.06 | +0.93 | - |
| 54 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | b: lot x1.25: VRP > 75th pct | lot | 584 (87) | -0.45 | +0.09 | -0.020 | -0.03 | -0.05 | - |
| 55 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | b: step x1.25 while 10y-2y < 0 | step | 546 (199) | -0.57 | +0.05 | -0.022 | +0.00 | -0.98 | - |
| 56 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | a: lot x1.25: ABNR(10) > 75th pct | lot | 399 (188) | -0.16 | +0.43 | -0.028 | +0.00 | -0.29 | - |
| 57 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | b: lot x1.25: beta_N(21) > 75th pct | lot | 652 (263) | -0.37 | +0.36 | -0.031 | +0.02 | -1.04 | - |
| 58 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | p: pause 3 sessions after GPR threats > 95th pct | pause | 426 | -2.89 | -1.21 | -0.033 | -0.09 | -3.10 | 0.40 |
| 59 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | p: step x1.25 while 10y-3m < 0 | step | 741 (340) | -1.03 | +0.03 | -0.036 | +0.01 | -1.93 | 0.05 |
| 60 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | b: tighten 20% when nearhist > 0.98 | tighten | 1158 (836) | -0.98 | +0.34 | -0.050 | -0.17 | +0.50 | - |
| 61 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | b: tighten 20%: SKEW > 75th pct | tighten | 904 (607) | -1.49 | +0.08 | -0.054 | -0.04 | -1.45 | - |
| 62 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | a: pause: SOFR - 3m bill > 85th pct and rising | pause | 266 (136) | -1.76 | +0.11 | -0.064 | -0.26 | -0.53 | - |
| 63 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | p: lot x1.25 while GLD/PPLT z > +0.5 | lot | 1689 | -0.86 | +0.96 | -0.078 | -0.65 | -1.21 | 0.30 |
| 64 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | b: lot x1.25 while gold/platinum futures z > +0.5 | lot | 1534 | -0.90 | +0.94 | -0.079 | -0.63 | -1.26 | - |
| 65 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | b: re-entry only while uncertainty is not rising (20 sessions) | reentry | 1141 calm | -2.95 | -0.23 | -0.087 | -0.61 | -1.25 | - |
| 66 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | p: lot x1.25 in recovery + tighten 20% near the high | multi | 1690 (967) | -1.11 | +1.12 | -0.094 | -1.18 | +0.28 | 0.00 |
| 67 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | p: pause: VVIX > 80th pct (252) | pause | 601 (138) | -2.34 | +0.32 | -0.095 | -0.20 | -1.73 | 0.45 |
| 68 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | b: flip veto on high-quarticity days | keepcalm | 1197 calm | -1.72 | +0.83 | -0.100 | -0.57 | +0.75 | - |
| 69 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | a: 5 calm readings to re-enter while 10y-3m < 0 | run | 1147 calm | -1.96 | +0.78 | -0.105 | -0.07 | -1.79 | - |
| 70 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | a: re-entry only while bond VRP < 75th pct | reentry | 970 calm | -3.77 | +0.00 | -0.126 | +0.00 | -6.39 | - |
| 71 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | a: regime exit (veto) after an FTS day | veto | 1164 calm | -3.17 | +2.12 | -0.206 | -1.72 | +1.87 | - |
| 72 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | b: re-entry only while funding stress < median | reentry | 986 calm | -7.82 | -0.64 | -0.232 | +7.57 | -0.54 | - |
| 73 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | a: re-entry only while beta_N(5) > median | reentry | 1037 calm | -7.92 | -0.59 | -0.238 | -2.44 | -3.08 | - |
| 74 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | a: pause: CSRD(63) > 80th pct | pause | 764 (229) | -11.81 | +3.66 | -0.528 | +7.63 | -7.97 | - |
| 75 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | a: re-entry only while GLD/PPLT z > +0.5 | reentry | 973 calm | -10.62 | +8.87 | -0.643 | -3.09 | -5.04 | - |
| 76 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | a: re-entry only while VRP > median | reentry | 833 calm | -16.57 | +6.39 | -0.741 | -2.93 | -16.01 | - |
| 77 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | b: re-entry only while VVIX < median (252) | reentry | 967 calm | -15.25 | +8.13 | -0.746 | -6.90 | -0.05 | - |
| 78 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | p: regime on the persistent range factor | regime | 1208 calm | -13.20 | +11.43 | -0.766 | -19.09 | -6.50 | - |
| 79 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | b: regime on 10-day mean sqrt(RV) (control) | regime | 1161 calm | -16.92 | +7.40 | -0.774 | -20.10 | -12.86 | - |
| 80 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | p: regime on 10-day mean sqrt(BV) | regime | 1152 calm | -17.17 | +7.41 | -0.781 | -19.74 | -14.78 | - |
| 81 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | a: pause: VVIX/VIX > median (252) | pause | 883 (486) | -19.39 | +5.31 | -0.794 | -8.06 | -4.92 | - |
| 82 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | a: regime on sqrt(HAR forecast) | regime | 1161 calm | -23.35 | +8.06 | -0.958 | -11.60 | -22.34 | - |
| 83 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | p: re-entry only after an up-day volume shock (10 sessions) | reentry | 541 calm | -25.81 | +4.44 | -0.960 | +1.11 | -12.54 | 0.10 |
| 84 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | b: regime on the persistent factor, 252-session fit | regime | 1174 calm | -22.72 | +14.06 | -1.033 | +0.24 | -13.32 | - |
| 85 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | p: re-entry only while beta_N(21) > median | reentry | 818 calm | -28.54 | +7.88 | -1.092 | -9.11 | -18.74 | 0.00 |
| 86 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | p: regime on sqrt(HARQ forecast) | regime | 1155 calm | -29.69 | +8.01 | -1.124 | -2.33 | -23.94 | - |
| 87 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | b: re-entry only after a 5-day volume shock (10 sessions) | reentry | 297 calm | -33.23 | +5.94 | -1.195 | -4.98 | -16.72 | - |

The top of the table is pauses and wider steps that cut the 2021-2023 drawdown; the bottom is the regime replacements and re-entry filters. Fifteen forms left Calmar within 0.001 of the plain book, because they barely acted: their flags fell on turbulent sessions (D41), fired a handful of times (D26, D46, D28, D22), or never changed a regime decision (D18, D20, D27 on TQQQ).
### Every form on RSP, ranked by ΔCalmar

Against the plain book (CAGR 5.52%, max drawdown 21.02%, Calmar 0.263, 2022 -10.24%).

| Rank | Candidate | Form | Lever | Flagged (calm) | ΔCAGR | ΔMax DD | ΔCalmar | Δ2022 | Δ 2022-on CAGR | Null rank |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | a: re-entry only while near52 > 0.85 | reentry | 1330 calm | +1.16 | +0.00 | +0.055 | +8.79 | +2.29 | 1.00 * |
| 2 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | p: regime on the persistent range factor | regime | 1375 calm | +0.93 | +1.85 | +0.019 | -2.98 | +1.27 | - |
| 3 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | b: pause: RSK(5d) > 90th pct | pause | 272 (150) | +0.33 | +0.08 | +0.015 | +2.99 | +0.88 | - |
| 4 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | b: pause 2 sessions after a heavy-shorting up day | pause | 188 | +0.26 | -0.17 | +0.015 | -0.08 | +0.21 | - |
| 5 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | a: pause 3 sessions after total GPR > 95th pct | pause | 393 | +0.22 | -0.31 | +0.014 | +0.00 | +0.07 | - |
| 6 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | p: tighten 25%: MAX(21) > 85th pct | tighten | 504 (134) | +0.19 | -0.11 | +0.011 | -0.16 | +0.22 | 0.95 |
| 7 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | p: pause 3 sessions after GPR threats > 95th pct | pause | 426 | +0.08 | -0.45 | +0.010 | +0.01 | +0.07 | 0.75 |
| 8 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | a: tighten 25%: RSK(1d) > 85th pct | tighten | 391 (237) | +0.12 | -0.19 | +0.008 | +0.07 | -0.02 | - |
| 9 | [D15](../algorithms/intraday-realized-skewness.md) Intraday Realized Skewness | p: tighten 25%: RSK(5d) > 85th pct | tighten | 397 (206) | +0.11 | -0.12 | +0.007 | -0.08 | +0.01 | 0.75 |
| 10 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | p: pause: OFR funding stress > 85th pct and rising | pause | 406 (84) | +0.13 | -0.00 | +0.006 | +0.00 | -0.31 | 0.85 |
| 11 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | p: tighten 25% after a heavy-shorting up day | tighten | 96 | +0.08 | -0.11 | +0.005 | -0.06 | +0.01 | 0.75 |
| 12 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | a: lot x0.5: SKEW > 75th pct | lot | 904 (644) | +0.08 | -0.09 | +0.005 | +0.02 | +0.23 | - |
| 13 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | a: step x1.25: NFCI > 80th pct of 52 weeks | step | 594 (145) | +0.09 | -0.02 | +0.005 | +0.03 | +0.01 | - |
| 14 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | a: pause while uncertainty > 90th pct | pause | 343 | +0.18 | +0.35 | +0.004 | +1.65 | +0.66 | - |
| 15 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | b: step x1.25 while 10y-2y < 0 | step | 546 (375) | +0.08 | +0.00 | +0.004 | -0.01 | +0.16 | - |
| 16 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | p: lot x0.75: SKEW > 75th pct | lot | 904 (644) | +0.05 | -0.09 | +0.004 | +0.00 | +0.11 | 0.60 |
| 17 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | b: step x1.25: CSRD(21) > 80th pct | step | 703 (164) | +0.07 | -0.02 | +0.004 | +0.02 | +0.04 | - |
| 18 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | b: tighten 20% when nearhist > 0.98 | tighten | 1158 (840) | +0.03 | -0.13 | +0.003 | +0.01 | +0.14 | - |
| 19 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | p: step x1.25 while 10y-3m < 0 | step | 741 (463) | +0.07 | +0.01 | +0.003 | -0.03 | +0.14 | 0.40 |
| 20 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | step | 486 | +0.06 | -0.01 | +0.003 | +0.03 | +0.01 | - |
| 21 | [D27](../algorithms/dual-anchor-52-week-and-historical-high.md) Dual Anchor: 52-Week and Historical High | p: lot x1.25 in recovery + tighten 20% near the high | multi | 1690 (1050) | +0.03 | -0.12 | +0.003 | -0.01 | +0.14 | 0.75 |
| 22 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | a: tighten 20% on OpEx day | tighten | 131 (67) | +0.04 | -0.06 | +0.003 | +0.00 | +0.02 | - |
| 23 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | a: tighten 25%: MAX3(21) > 85th pct | tighten | 476 (91) | +0.05 | +0.00 | +0.002 | -0.13 | +0.10 | - |
| 24 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | b: step x1.25: MOVE > 85th pct | step | 534 (177) | +0.05 | +0.01 | +0.002 | +0.02 | +0.01 | - |
| 25 | [D44](../algorithms/short-sale-volume-ratio.md) Short-Sale Volume Ratio | a: tighten 25% after an up day with the 5-day EMA of shorting high | tighten | 69 | +0.03 | -0.06 | +0.002 | -0.19 | -0.15 | - |
| 26 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | p: step x1.25 the session after monthly OpEx | step | 131 (67) | +0.02 | -0.02 | +0.001 | +0.03 | +0.00 | 0.65 |
| 27 | [D10](../algorithms/higher-moment-tail-risk-sizer.md) Higher-Moment Tail-Risk Sizer | b: tighten 20%: SKEW > 75th pct | tighten | 904 (644) | -0.01 | -0.11 | +0.001 | +0.01 | -0.10 | - |
| 28 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | b: lot x1.25: beta_N(21) > 75th pct | lot | 652 (462) | +0.01 | -0.01 | +0.001 | +0.01 | +0.01 | - |
| 29 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | step | 136 (66) | +0.01 | +0.00 | +0.001 | -0.01 | +0.02 | - |
| 30 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | step | 80 (54) | +0.01 | +0.00 | +0.001 | -0.01 | +0.02 | 0.55 |
| 31 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | b: lot x1.25: VRP > 75th pct | lot | 584 (93) | +0.01 | -0.00 | +0.001 | +0.00 | +0.00 | - |
| 32 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | p: pause: c2>0 on a high-volume down day (63) | pause | 110 (56) | +0.01 | -0.00 | +0.000 | +0.01 | +0.00 | 0.35 |
| 33 | [D22](../algorithms/option-expiration-calendar.md) Option-Expiration Calendar | b: step x1.25 the session after quarterly OpEx | step | 43 (22) | +0.01 | -0.01 | +0.000 | -0.01 | +0.00 | - |
| 34 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | p: step x1.25: bond VRP > 85th pct | step | 539 (290) | +0.01 | +0.00 | +0.000 | +0.00 | +0.01 | 0.00 |
| 35 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | a: lot x1.25 the session after a quiet-day selloff | lot | 159 (49) | +0.00 | -0.00 | +0.000 | +0.01 | +0.00 | - |
| 36 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | a: lot x1.25 after a high-volume down day | lot | 245 (95) | +0.00 | -0.00 | +0.000 | +0.00 | -0.00 | - |
| 37 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | a: pause: c2>0 on a high-volume down day (126) | pause | 112 (41) | +0.00 | +0.00 | +0.000 | +0.00 | -0.01 | - |
| 38 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | p: re-entry only while VRP > 0 | reentry | 1464 calm | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.15 |
| 39 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | p: take profits next session after an up close spike (0.3%) | tighten | 9 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.65 |
| 40 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | p: step x1.5 the session after a news-day selloff | step | 39 (13) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.20 |
| 41 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | b: take profits next session after an up close spike (0.5%) | tighten | 2 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 42 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | p: step x1.25: NFCI > 0 and rising over 4 weeks | step | 29 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.10 |
| 43 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | b: step x1.25: ANFCI > 0 and rising | step | 29 (0) | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | - |
| 44 | [D46](../algorithms/nfci-growth-at-risk-gate.md) NFCI Growth-at-Risk Gate | c: step x1.25: point-in-time NFCI > 0 and rising | step | 9 | +0.00 | +0.00 | +0.000 | +0.00 | +0.00 | 0.10 |
| 45 | [D23](../algorithms/volume-return-autocorrelation-c2.md) Volume-Return Autocorrelation (c2) | b: lot x1.25: c2<0 on a high-volume down day | lot | 198 (56) | +0.00 | +0.00 | -0.000 | +0.00 | -0.00 | - |
| 46 | [D26](../algorithms/closing-auction-deviation-reversion.md) Closing-Auction Deviation Reversion | a: lot x1.25 next session after a down close spike (0.3%) | lot | 15 (4) | -0.00 | +0.00 | -0.000 | +0.00 | -0.00 | - |
| 47 | [D28](../algorithms/news-conditioned-selloff-triage.md) News-Conditioned Selloff Triage | b: step x1.5 for 5 sessions after a news-day selloff | step | 181 (49) | -0.00 | +0.00 | -0.000 | +0.00 | -0.00 | - |
| 48 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | a: lot x1.25: ABNR(10) > 75th pct | lot | 399 (263) | -0.01 | +0.00 | -0.000 | +0.01 | +0.00 | - |
| 49 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | a: lot x1.25 on a transient range spike | lot | 62 (26) | -0.01 | +0.01 | -0.001 | -0.01 | -0.02 | - |
| 50 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | p: pause: EPU EMA(5) > 90th pct | pause | 238 (52) | -0.03 | -0.00 | -0.001 | +0.00 | -0.11 | 0.80 |
| 51 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | p: lot x1.25: ABNR(21) > 75th pct | lot | 463 (269) | -0.02 | +0.07 | -0.002 | -0.02 | -0.05 | 0.05 |
| 52 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | b: tighten 20%: EPU EMA(5) > 90th pct | tighten | 238 (52) | -0.04 | +0.00 | -0.002 | +0.01 | -0.06 | - |
| 53 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | b: lot x1.25 while gold/platinum futures z > +0.5 | lot | 1534 | -0.04 | +0.02 | -0.002 | +0.00 | -0.09 | - |
| 54 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | a: flip veto on jump-dominated days (JV/RV > 0.4) | keepcalm | 1465 calm | -0.05 | +0.00 | -0.002 | +0.03 | +0.01 | - |
| 55 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | p: lot x1.25 while GLD/PPLT z > +0.5 | lot | 1689 | -0.04 | +0.04 | -0.003 | +0.00 | -0.08 | 0.55 |
| 56 | [D25](../algorithms/max-lottery-return-gate.md) MAX Lottery-Return Gate | b: pause 3 sessions after MAX(21) > 85th pct | pause | 543 (152) | +0.08 | +0.59 | -0.003 | +4.47 | +0.78 | - |
| 57 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | p: pause 5 sessions after an FTS day | pause | 265 (41) | -0.11 | +0.00 | -0.005 | +0.00 | -0.21 | 0.45 |
| 58 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | p: pause: VVIX > 80th pct (252) | pause | 601 (151) | -0.18 | +0.25 | -0.012 | +0.03 | -0.31 | 0.45 |
| 59 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | pause | 325 | -0.20 | +0.17 | -0.012 | -0.81 | -0.31 | 0.35 |
| 60 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | b: no re-entry for 10 sessions after an FTS cluster | reentry | 1447 calm | -0.29 | +0.20 | -0.016 | +0.01 | -0.37 | - |
| 61 | [D34](../algorithms/flight-to-safety-regime.md) Flight-to-Safety Regime | a: regime exit (veto) after an FTS day | veto | 1431 calm | -0.36 | -0.09 | -0.016 | +0.00 | -0.82 | - |
| 62 | [D35](../algorithms/two-factor-range-volatility-regime.md) Two-Factor Range Volatility Regime | b: regime on the persistent factor, 252-session fit | regime | 1379 calm | -0.60 | -0.96 | -0.017 | +3.95 | -0.63 | - |
| 63 | [D42](../algorithms/yield-curve-inversion-conditioning.md) Yield-Curve Inversion Conditioning | a: 5 calm readings to re-enter while 10y-3m < 0 | run | 1424 calm | -0.35 | +0.11 | -0.018 | -1.15 | -0.57 | - |
| 64 | [D39](../algorithms/economic-policy-uncertainty-gate.md) Economic Policy Uncertainty Gate | a: pause: EPU EMA(5) > 85th pct | pause | 363 (98) | -0.34 | +0.21 | -0.018 | +0.01 | -0.45 | - |
| 65 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | b: regime on 10-day mean sqrt(RV) (control) | regime | 1408 calm | -0.83 | -1.48 | -0.023 | -0.59 | -1.68 | - |
| 66 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | b: flip veto on high-quarticity days | keepcalm | 1478 calm | -0.50 | +0.68 | -0.031 | +0.09 | -0.02 | - |
| 67 | [D29](../algorithms/geopolitical-risk-gate.md) Geopolitical Risk Gate | b: pause 3 sessions after GPR threats > 90th pct | pause | 731 | -0.67 | +0.02 | -0.032 | +0.07 | -0.38 | - |
| 68 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | a: pause: SOFR - 3m bill > 85th pct and rising | pause | 266 (139) | -0.47 | +1.09 | -0.034 | +0.05 | -0.38 | - |
| 69 | [D20](../algorithms/bipower-continuous-volatility-regime.md) Bipower Continuous-Volatility Regime | p: regime on 10-day mean sqrt(BV) | regime | 1408 calm | -0.82 | -0.26 | -0.036 | -1.28 | -2.39 | - |
| 70 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | p: regime on sqrt(HARQ forecast) | regime | 1286 calm | +0.07 | +4.02 | -0.040 | -1.89 | +1.82 | - |
| 71 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | multi | 771 | +0.02 | +3.83 | -0.040 | +8.39 | +1.97 | 0.65 |
| 72 | [D41](../algorithms/stock-bond-correlation-regime.md) Stock-Bond Correlation Regime | b: re-entry only while rho(63) < 0 or TLT rising | reentry | 1412 calm | -0.98 | +0.00 | -0.047 | -0.01 | -1.04 | - |
| 73 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | a: re-entry only while beta_N(5) > median | reentry | 1358 calm | -0.61 | +1.84 | -0.048 | +0.80 | +1.33 | - |
| 74 | [D45](../algorithms/bond-variance-risk-premium-gate.md) Bond Variance Risk Premium Gate | a: re-entry only while bond VRP < 75th pct | reentry | 1193 calm | -1.27 | +0.00 | -0.060 | +0.00 | -2.47 | - |
| 75 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | b: re-entry only while VVIX < median (252) | reentry | 1279 calm | -1.29 | -0.07 | -0.061 | +0.08 | -1.29 | - |
| 76 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | a: pause: CSRD(63) > 80th pct | pause | 764 (246) | -1.16 | +0.77 | -0.063 | -0.70 | -1.27 | - |
| 77 | [D11](../algorithms/cross-sectional-return-dispersion-gate.md) Cross-Sectional Return Dispersion Gate | p: pause: CSRD(21) > 80th pct | pause | 703 (164) | -1.57 | -0.15 | -0.073 | +0.04 | -2.25 | 0.25 |
| 78 | [D40](../algorithms/funding-liquidity-spread-gate.md) Funding-Liquidity Spread Gate | b: re-entry only while funding stress < median | reentry | 1229 calm | -1.30 | +2.93 | -0.086 | +2.49 | -0.43 | - |
| 79 | [D9](../algorithms/vvix-volatility-of-volatility-gate.md) VVIX Volatility-of-Volatility Gate | a: pause: VVIX/VIX > median (252) | pause | 883 (520) | -1.97 | +0.02 | -0.094 | +0.18 | +0.07 | - |
| 80 | [D30](../algorithms/risk-aversion-versus-uncertainty-triage.md) Risk Aversion versus Uncertainty Triage | b: re-entry only while uncertainty is not rising (20 sessions) | reentry | 1380 calm | -1.67 | +1.87 | -0.094 | -0.78 | -1.66 | - |
| 81 | [D18](../algorithms/variance-risk-premium-timing.md) Variance Risk Premium Timing | a: re-entry only while VRP > median | reentry | 1095 calm | -2.39 | +0.18 | -0.115 | -1.65 | -2.00 | - |
| 82 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | b: re-entry only after a 5-day volume shock (10 sessions) | reentry | 509 calm | -3.21 | +1.50 | -0.160 | +13.86 | -2.51 | - |
| 83 | [D16](../algorithms/harq-realized-volatility-regime.md) HARQ Realized-Volatility Regime | a: regime on sqrt(HAR forecast) | regime | 1335 calm | -3.41 | +2.68 | -0.174 | -5.83 | -3.08 | - |
| 84 | [D24](../algorithms/high-volume-return-premium.md) High-Volume Return Premium | p: re-entry only after an up-day volume shock (10 sessions) | reentry | 730 calm | -3.55 | +2.23 | -0.178 | +12.07 | -2.32 | 0.25 |
| 85 | [D32](../algorithms/realized-semibeta-reentry.md) Realized Semibeta Reentry | p: re-entry only while beta_N(21) > median | reentry | 1127 calm | -3.47 | +3.60 | -0.179 | -2.12 | -2.92 | 0.00 |
| 86 | [D36](../algorithms/gold-to-platinum-ratio.md) Gold-to-Platinum Ratio | a: re-entry only while GLD/PPLT z > +0.5 | reentry | 1157 calm | -3.34 | +5.62 | -0.181 | +1.46 | -3.07 | - |
| 87 | [D12](../algorithms/overnight-daytime-tug-of-war.md) Overnight-Daytime Tug of War | b: re-entry only while ABNR(21) > median | reentry | 1149 calm | -3.16 | +8.28 | -0.182 | +4.96 | -0.97 | - |

RSP's effects are an order of magnitude smaller: its book holds little in calm stretches, so calm-grid levers have little to act on. The one large gain is D27's re-entry filter.
## Robustness

- **Halves.** D39's pause gained in both halves (2017-21 CAGR +1.8 points, 2022 on +0.2);
  D40's too (+0.7, +0.9). D11's and D25's pauses cost 7.2 and 5.7 points in 2017-21 and only
  broke even after: their gain is drawdown, bought with return. D15's and D45's gains are in
  2022 on.
- **Neighbouring settings.** D39 at the 85th percentile gave Calmar +0.354 (post-hoc null
  0.90): a plateau, not a spike. D11 at 63 sessions instead of 21 lost 11.8 points: a spike.
  D40 on SOFR minus the bill instead of OFR's index lost 1.8 points: the signal depends on the
  series.
- **The other fund.** No TQQQ gain carried to RSP (D39 -0.03 points, D11 -1.57, D40 +0.13,
  D25 +0.08, D15 +0.33, D45 +0.05); D27's RSP gain did not carry to TQQQ, where the filter
  never bound.
- **Not measured here**: higher slippage, the stress paths, fresh accounts at the worst
  moments, and walk-forward selection. A study of D39 should run them
  (`tools/probe_risk_governor.py`'s `stress` stage is the template).

## Caveats

- **One history.** 2017-2026 holds one fast crash (2020) and one slow bear (2022). A null
  rank from 20 shifts resolves effects of roughly a tenth of the spread of outcomes; a rank of
  0.8-0.9 is suggestive, not proof.
- **Proxies.** D10 uses Cboe SKEW for option-implied kurtosis, D40 OFR's funding index for the
  commercial-paper spread, D45 MOVE and TLT for the bond variance premium, D28 FOMC and
  earnings days for "public news" (no historical CPI or payroll calendar here), D32 QQQ-on-SPY
  semibetas for constituent semibetas. A null result tests the proxy, not the paper.
- **The calm grid only.** Pause, step, lot and tighten forms act on the calm grid; the
  turbulent mode's reversal lots and the regime exit are untouched. A signal whose flag falls
  mostly in turbulent sessions (high VVIX, wide dispersion, FTS days) has little to act on.
- **Revised series.** The Chicago Fed re-estimates NFCI's whole history every week: as
  published each week (ALFRED's 623 vintages since 2015) NFCI differs from today's file by 0.16
  on average and correlates with it at only 0.78, and on that point-in-time data D46's rules do
  nothing. OFR's stress indices are model-built and may be revised too (not checked); D40's
  OFR-based gain did not reproduce on the published commercial-paper spread. BEX (D30) uses the
  paper's in-sample loadings. EPU and the market series are not known to be revised (not
  checked for EPU).
- **Two funds, one design.** RSP's book is TQQQ's design scaled, not RSP's own strategy.
- **Trials.** 144 forms were measured; the best of them would look good by chance. Only a form
  that also ranks high against its own null, on both funds or in both halves, is worth a
  study.

## Open

- **Done: D39 and D45 as governor votes** ([governor-votes.md](governor-votes.md)). Its open
  item is a pre-registered test of its two promising arms on unseen bears, which STQQQ (the
  simulated TQQQ from 1999, `tools/build_stqqq.py`) makes possible.
- **D27 on RSP's live book**: whether a near-52-week-high condition adds anything to
  `ultimate_rsp`'s trend votes.
- **The 11 candidates still without data** (D8, D13, D14, D17, D19, D21, D31, D33, D37, D38,
  D43): option chains, TAQ, ETF flows, a stock universe, short interest across members, the
  PLS sentiment index after 2014, and SEC insider filings (which need a contact the owner
  gives); the batch README lists each.
- **A historical CPI, PPI and payroll calendar** would let RK211's announcement-day extension
  and D28's news flag be measured properly.

## Reproducing it

```bash
.venv/bin/python tools/build_market_state_inputs.py           # the derived daily series
.venv/bin/python tools/probe_market_state_signals.py --stage all --out output/market_state --jobs 40
.venv/bin/python tools/probe_market_state_signals.py --report output/market_state
# a screen (each eval folder's run.json holds its exact command):
.venv/bin/python tools/algo_eval.py run --signal docs/algorithms/evals/<slug>/signal.py:signal \
    --assets TQQQ RSP QQQ SPY IWM TLT GLD AAPL --bars data/external --extra ... --params form=p ...
```

```bash
PYTHONPATH=<a dir with xlrd> .venv/bin/python tools/fetch_research_inputs.py   # round 2b's data
.venv/bin/python tools/probe_market_state_signals.py --stage null2b --out output/market_state --jobs 40
```

The 1,379 engine runs took about an hour on 40 processes; the 28 screens about an hour.
