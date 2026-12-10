# Discovery batch 2026-12-05-volatility-round2-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill's
triage, from an `algo-research` request, on 2026-12-05. Ledger entries:
[§8D](../../../algorithm_ledger.md#8d-discovery-batches), D8-D46. The engine study of the
candidates that run on data already here: [market-state-signals.md](../../../research/market-state-signals.md).

## The question

**Aspect:** information

The owner uploaded a fifth outside scout, "Novel Volatility-Harvesting Strategies (Round 2)",
holding 43 candidates in eleven rounds, each "absent from `algorithm_ledger.md`", and asked to
research every one with the algo-research skill, ignore the duplicates, and then run many
simulations on TQQQ and RSP (or whichever fund a candidate needs) and document the results.
Almost all are market-state inputs (implied and realized volatility measures, calendars,
volume, cross-asset and macro series) proposed as a buy pause, a lot multiplier, a wider buy
step, a profit-only target change or a regime re-entry condition beside the NATR regime. This
is a review of a supplied list (Lead mode): the searches verified every citation and looked
for the catalog entry each lead might duplicate.

## Already in the catalog

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| Macroeconomic announcement-day premium (Savor & Wilson 2014) | RK211 (cites Savor & Wilson 2013), V6 (FOMC-day lot boost, ✅ in the champion config) | yes: the A-day set adds CPI, PPI and payroll days; their historical release dates are not in the repository (`engine/data/macro_calendar.py` starts 2026-12) |
| Close-high-low bid-ask spread (Abdi & Ranaldo 2017) | C-MS5 (built: `research/strategies/microstructure.py` `abdi_ranaldo`) | no |
| Mega-cap earnings-announcement premium (Frazzini & Lamont 2007; Barber et al. 2013) | V6 (earnings-day boost for the top holdings, ✅ in the champion config) | yes: Barber, De George, Lehavy & Trueman (2013), see below |
| Institutional month-end "dash for cash" (Etula et al. 2020) | RK153 (turn of the month) | yes: the mechanism, see below |
| The list's own "in_ledger" table (C-RJ1, C-S5, C-S6, RK21, RK87, RK59, RK154, RK79, RK149, RK114, pairs, ORB, RSI-2, VPIN) | as named | no |
| The list's "previously reported" items (HF tail risk premium, 0DTE VRP+, Lunde-Timmermann, LJV, average correlation, EBP) | D5, D3, X10, D6, D4, D7 | no: reviewed 2026-12-04 in [2026-12-04-tail-risk-review](../2026-12-04-tail-risk-review/README.md) |

## Summary

43 candidates screened. Four were already in the catalog (RK211 and V6, C-MS5, V6, RK153), and
39 are new: D8-D46 in the ledger. 24 ran on data already here; after the owner asked for the
missing data, the free series were fetched and four more were measured (round 2b: D29, D30,
D36, D44), with D40's published spread and D46's point-in-time NFCI. 28 got a page, a screen
and the engine study ([market-state-signals.md](../../../research/market-state-signals.md)) on
the Daily Ultimate book on TQQQ and RSP, with time-shifted nulls; eleven stay in the ledger
only, blocked on paid data or the owner's help.

Two are worth a study. **D39**, a pause on new buys while daily economic policy uncertainty
spikes, raised the TQQQ book's CAGR 0.9 points and cut its max drawdown from 29.9% to 25.8%,
ahead of 19 of 20 nulls; the gain is the 2022 bear's, and RSP did not move. **D45**, a bond
variance-risk-premium proxy, is the only screen the judge rated decisive, but its
pre-registered lever (a wider buy step) barely acted on the book; a pause is the test to run.
Six are candidates on thinner or after-the-fact evidence (D11, D15, D25, D27 on RSP, D30,
D44). Ten are reference only (D40's gain did not survive its published spread) and ten
rejected: in particular, every intraday or range-based replacement
for NATR (D16, D20, D35) and most re-entry filters cost TQQQ heavily. Several of the list's
evidence ratings rest on cross-sectional stock results; see "Corrections".

## Candidates

Every lead considered, in the list's order.

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D8 | SVIX² equity-premium lower bound (Martin) | Martin 2017 | ledger only | reference_only | needs index option chains |
| D9 | [VVIX Volatility-of-Volatility Gate](../../vvix-volatility-of-volatility-gate.md) | Huang et al. 2019 | page; screened and measured | rejected | Measured: every form lowered Calmar on TQQQ. |
| D10 | [Higher-Moment Tail-Risk Sizer](../../higher-moment-tail-risk-sizer.md) | Gormsen & Jensen | page; screened and measured | reference_only | Measured: no effect beyond noise on TQQQ or RSP. |
| D11 | [Cross-Sectional Return Dispersion Gate](../../cross-sectional-return-dispersion-gate.md) | Stivers & Sun 2010 | page; screened and measured | candidate | Measured: cut TQQQ's 2022 loss at a cost; fragile. |
| D12 | [Overnight-Daytime Tug of War](../../overnight-daytime-tug-of-war.md) | Akbas et al. 2022 | page; screened and measured | reference_only | Measured: the lot form does nothing; the re-entry form is not timing. |
| D13 | Option-to-stock volume ratio as a buy pause (Johnson & So) | Johnson & So 2012 | ledger only | reference_only | needs QQQ option volume |
| D14 | Open-buy put-call ratio (Pan & Poteshman) | Pan & Poteshman 2006 | ledger only | reference_only | needs Cboe Open-Close (paid) |
| D15 | [Intraday Realized Skewness](../../intraday-realized-skewness.md) | Amaya et al. 2015 | page; screened and measured | candidate | Measured: the pause variant helped TQQQ slightly; the screen disagrees. |
| D16 | [HARQ Realized-Volatility Regime](../../harq-realized-volatility-regime.md) | Bollerslev, Patton & Quaedvlieg 2016 | page; screened and measured | rejected | Measured: far worse than NATR as the regime's measure. |
| D17 | Aggregate short interest as a buy pause (Rapach, Ringgenberg & Zhou) | Rapach et al. 2016 | ledger only | reference_only | needs FINRA short interest across members |
| D18 | [Variance Risk Premium Timing](../../variance-risk-premium-timing.md) | Bollerslev, Tauchen & Zhou 2009 | page; screened and measured | rejected | Measured: the published sign never binds; tighter forms cost return. |
| D19 | Option volatility smirk as a buy gate (Xing, Zhang & Zhao) | Xing, Zhang & Zhao 2010 | ledger only | reference_only | needs implied volatilities by strike |
| D20 | [Bipower Continuous-Volatility Regime](../../bipower-continuous-volatility-regime.md) | Andersen, Bollerslev & Diebold 2007 | page; screened and measured | rejected | Measured: far worse than NATR; removing jumps is not the issue. |
| D21 | ETF creation-redemption flow as information (Ben-David, Franzoni & Moussawi) | Ben-David et al. 2018 | ledger only | reference_only | needs ETF flow data |
| D22 | [Option-Expiration Calendar](../../option-expiration-calendar.md) | Ni, Pearson & Poteshman 2005 | page; screened and measured | reference_only | Measured: no effect on the book; the screen reads against it. |
| D23 | [Volume-Return Autocorrelation (c2)](../../volume-return-autocorrelation-c2.md) | Llorente et al. 2002 | page; screened and measured | reference_only | Measured: no effect on the book; harmful on the screen. |
| D24 | [High-Volume Return Premium](../../high-volume-return-premium.md) | Gervais et al. 2001 | page; screened and measured | rejected | Measured: re-entry on volume confirmation cost heavily. |
| D25 | [MAX Lottery-Return Gate](../../max-lottery-return-gate.md) | Bali, Cakici & Whitelaw 2011 | page; screened and measured | candidate | Measured: the pause variant helped TQQQ; the primary did not. |
| D26 | [Closing-Auction Deviation Reversion](../../closing-auction-deviation-reversion.md) | Bogousslavsky & Muravyev 2023 | page; screened and measured | reference_only | Measured: too rare to matter (9 events in ten years). |
| D27 | [Dual Anchor: 52-Week and Historical High](../../dual-anchor-52-week-and-historical-high.md) | Li & Yu 2012 | page; screened and measured | candidate | Measured: helped RSP as a re-entry filter; nothing on TQQQ. |
| D28 | [News-Conditioned Selloff Triage](../../news-conditioned-selloff-triage.md) | Tetlock 2010 | page; screened and measured | reference_only | Measured: no measurable effect; the news calendar is a proxy. |
| D29 | [Geopolitical Risk Gate](../../geopolitical-risk-gate.md) | Caldara & Iacoviello 2022 | page; screened and measured | rejected | Measured: the pause cost TQQQ return; weekly lag. |
| D30 | [Risk Aversion versus Uncertainty Triage](../../risk-aversion-versus-uncertainty-triage.md) | Bekaert, Engstrom & Xu 2022 | page; screened and measured | candidate | Measured: the uncertainty pause lifted TQQQ's Calmar. |
| D31 | Retail order imbalance, midpoint-signed (Boehmer et al.; Barber et al.) | Boehmer et al. 2021; Barber et al. 2024 | ledger only | reference_only | needs TAQ with NBBO (paid) |
| D32 | [Realized Semibeta Reentry](../../realized-semibeta-reentry.md) | Bollerslev, Patton & Quaedvlieg 2022 | page; screened and measured | rejected | Measured: the re-entry filter cost heavily on both funds. |
| D33 | Cross-sectional Hill tail risk (Kelly & Jiang) | Kelly & Jiang 2014 | ledger only | reference_only | needs a stock universe |
| D34 | [Flight-to-Safety Regime](../../flight-to-safety-regime.md) | Baele et al. 2020 | page; screened and measured | reference_only | Measured: the pause is neutral; the exit form costs. |
| D35 | [Two-Factor Range Volatility Regime](../../two-factor-range-volatility-regime.md) | Alizadeh, Brandt & Diebold 2002 | page; screened and measured | rejected | Measured: far worse than NATR as the regime's measure. |
| D36 | [Gold-to-Platinum Ratio](../../gold-to-platinum-ratio.md) | Huang & Kilic 2019 | page; screened and measured | rejected | Measured: worse on TQQQ in every form. |
| D37 | PLS-aligned investor sentiment (Huang, Jiang, Tu & Zhou) | Huang, Jiang, Tu & Zhou 2015 | ledger only | reference_only | monthly index or proxies not here |
| D38 | Aggregate insider net purchases (Seyhun; Lakonishok & Lee) | Seyhun; Lakonishok & Lee | ledger only | reference_only | needs Form 4 counts (EDGAR) |
| D39 | [Economic Policy Uncertainty Gate](../../economic-policy-uncertainty-gate.md) | Baker, Bloom & Davis 2016 | page; screened and measured | worth_testing | Measured: lifted TQQQ's Calmar, beating 19 of 20 nulls. |
| D40 | [Funding-Liquidity Spread Gate](../../funding-liquidity-spread-gate.md) | Brunnermeier & Pedersen 2009 | page; screened and measured | reference_only | Measured: the proxy's gain did not hold on the published spread. |
| D41 | [Stock-Bond Correlation Regime](../../stock-bond-correlation-regime.md) | Baele, Bekaert & Inghelbrecht 2010 | page; screened and measured | reference_only | Measured: no effect; the calm grid is rarely running then. |
| D42 | [Yield-Curve Inversion Conditioning](../../yield-curve-inversion-conditioning.md) | Estrella & Mishkin 1998 | page; screened and measured | rejected | Measured: costs return through 2022-24's long inversion. |
| D43 | Put-call parity implied-volatility spread (Cremers & Weinbaum) | Cremers & Weinbaum 2010 | ledger only | reference_only | needs matched implied volatilities |
| D44 | [Short-Sale Volume Ratio](../../short-sale-volume-ratio.md) | Diether, Lee & Werner 2009 | page; screened and measured | candidate | Measured: a small TQQQ gain that beat all 20 nulls. |
| D45 | [Bond Variance Risk Premium Gate](../../bond-variance-risk-premium-gate.md) | Choi, Mueller & Vedolin 2017 | page; screened and measured | worth_testing | Measured: strongest screen of the 24; its engine step barely acts. |
| D46 | [NFCI Growth-at-Risk Gate](../../nfci-growth-at-risk-gate.md) | Adrian, Boyarchenko & Giannone 2019 | page; screened and measured | reference_only | Measured: the published condition barely fires; no effect. |
| - | Macroeconomic announcement-day premium | Savor & Wilson 2014 | evidence for RK211, V6 | - | already in the catalog |
| - | Close-high-low spread | Abdi & Ranaldo 2017 | evidence for C-MS5 | - | already built |
| - | Mega-cap earnings-announcement premium | Frazzini & Lamont 2007; Barber et al. 2013 | evidence for V6 | - | already in the champion configuration |
| - | Dash for cash | Etula et al. 2020 | evidence for RK153 | - | the turn of the month's mechanism |

## Research order

1. **D39** and **D45** as votes, or pauses, in the risk governor: a pre-registered study with the
   governor's null and stress stages ([risk-governor.md](../../../research/risk-governor.md)),
   carrying D40 and D11 as further candidate votes.
2. **D27** on RSP's live book (`ultimate_rsp`): does a near-52-week-high condition add to its
   trend votes?
3. Done: the free series were fetched and D29, D30, D36 and D44 measured (round 2b); the
   follow-up study of D39 and D45 is [governor-votes.md](../../../research/governor-votes.md).

## New evidence for existing entries

* **RK211, V6** (announcement days): Savor, P., Wilson, M. (2014). "Asset pricing: A tale of
  two days." *Journal of Financial Economics* 113(2), 171-201.
  https://doi.org/10.1016/j.jfineco.2014.04.005 [checked: secondary] -- the journal version
  of the Savor & Wilson 2013 working paper RK211 cites: average excess returns of 11.4 bps on
  FOMC, CPI, PPI and payroll days against 1.1 bps on other days (1958-2009), per the candidate
  list. V6 already boosts lots on FOMC days; extending it to CPI, PPI and payroll days needs
  their historical release dates, which `engine/data/macro_calendar.py` lacks before 2026-12.
* **V6** (earnings-day boost): Barber, B. M., De George, E. T., Lehavy, R., Trueman, B. (2013).
  "The earnings announcement premium around the globe." *JFE* 108(1), 118-138.
  https://doi.org/10.1016/j.jfineco.2012.10.006 [checked: secondary] -- the premium holds
  across 20 countries, strongest where idiosyncratic volatility rises most around earnings
  (per the candidate list). It supports V6's earnings-day lots for the top holdings.
* **RK153** (turn of the month): Etula, E., Rinne, K., Suominen, M., Vaittinen, L. (2020). "Dash
  for Cash: Monthly Market Impact of Institutional Liquidity Needs." *RFS* 33(1), 75-111.
  https://doi.org/10.1093/rfs/hhz054 [checked: abstract] -- the monthly payment cycle raises
  the cost of debt and equity capital temporarily around month-end cash-need dates, through
  institutions' liquidity-related trading: a mechanism for the turn-of-the-month effect. The
  candidate list's use (widen the buy step before month-end "to avoid buying early") runs
  against the paper: temporarily depressed prices before the cash date are the cheap buys.
* **C-MS5** (bar-only microstructure proxies): no new evidence; Abdi & Ranaldo (2017, *RFS*
  30(12), 4437-4480) is already built as `abdi_ranaldo`.

## Corrections to the pasted list

* **Four "absent" candidates are in the catalog**: the announcement-day premium (RK211, V6),
  the close-high-low spread (C-MS5, built), the mega-cap earnings premium (V6, in the champion
  configuration) and the dash for cash (RK153's mechanism).
* **Working-paper DOIs given as journal DOIs**: Bekaert & Hoerova's `10.3386/w18995` and Baker,
  Bloom & Davis's `10.3386/w21633` are the NBER working papers; the journal articles are
  *Journal of Econometrics* 183(2) (2014) and *QJE* 131(4) (2016). Every other DOI in the list
  resolves on Crossref to the cited title, journal, volume and pages.
* **Cross-sectional evidence presented as index timing**: ABNR, O/S, the open-buy put-call
  ratio, realized skewness, the smirk, MAX, retail imbalance, semibetas, the IV spread, the
  high-volume premium and the earnings premium are stock-ranking results; the list rates most
  of them "strong" evidence for a QQQ gate. The VVIX paper predicts delta-hedged option
  payoffs, Stivers & Sun the value and momentum premiums, and Adrian et al. GDP-growth
  quantiles (all three abstracts read): none is a test of timing the market.
* **Rules that cannot act as written**: the bond-VRP rule requires NATR to be turbulent, when the
  calm grid it widens is not running (D45 drops that condition); NFCI above zero and rising
  held on six weekly readings since 2016, all in March-April 2020 (D46); VIX^2/12 minus
  5-minute realized variance is positive almost always, so "re-enter only while VRP > 0" never
  blocked a re-entry (D18).

## Data questions

The inputs the ledger-only candidates needed. On the owner's word (2026-12-05) every free one
was fetched by `tools/fetch_research_inputs.py` into `data/external/`; the rows marked
**fetched** were measured in round 2b. The rest need paid data or the owner's help.

| Input | Key | Needed by | Options |
|---|---|---|---|
| Index option chains (QQQ or SPX), or implied volatilities by strike, open interest | `options_chain` | D8, D13, D19, D43, D22's strike form, D10's published form | a vendor (paid); the Fidelity bridge's daily TQQQ chains do not cover QQQ or SPX; document now |
| Cboe Open-Close volume (open-buy split) | `options_chain` | D14 | Cboe DataShop (paid) |
| Daily geopolitical risk index | `macro_releases` | D29 | **fetched** (`gpr_GPRD*.csv`, the authors' .xls; stamped 7 days late) |
| Daily risk-aversion and uncertainty indices | `sentiment_text` | D30 | **fetched** (`bex_RA.csv`, `bex_UNC.csv`; in-sample loadings) |
| Platinum (PPLT or platinum futures) | `commodity_prices` | D36 | **fetched** (`yahoo_PPLT.csv`, `yahoo_PLF.csv`, `yahoo_GCF.csv`) |
| FINRA Reg SHO daily short volume | `shorting_data` | D44 | **fetched** (`finra_QQQ_SHORT_RATIO.csv`, and the same for TQQQ, SPY and RSP; 2,746 sessions) |
| FINRA short interest across the index's members | `shorting_data` | D17 | FINRA (free, twice monthly) plus a constituent history |
| SEC Form 4 insider transactions | `filings_events` | D38 | EDGAR (free) or the SEC's quarterly insider data sets; the SEC requires a contact in the User-Agent, which is the owner's to give |
| PLS sentiment or its proxies (AAII, NAAIM, put-call) | `sentiment_text` | D37 | the authors' index ends in December 2014 (Mendeley mirror); rebuilding it needs the six Baker-Wurgler proxies; AAII is members-only |
| A survivorship-free daily stock universe | `stock_universe` | D33 | engine/roadmap.md §5 |
| TAQ trades with NBBO quotes | `trades_tick` | D31 | WRDS or a vendor (paid) |
| ETF shares outstanding or flows and NAV | `fund_nav` | D21 | a vendor |
| 3-month AA financial commercial paper (DCPF3M) | `rates_curve` | D40's published spread | **fetched** (`fred_DCPF3M.csv`, `fred_DTB3.csv`) |
| Historical CPI, PPI and payroll release dates | `event_calendar` | RK211's A-day extension, D28's fuller news flag | BLS release archives |

## Dropped

| Lead | Why |
|---|---|
| Liquidity shocks and stock reactions (Bali, Peng, Shen & Tang 2014) | a long/short single-stock portfolio with no index form (the list's own verdict, accepted) |
| Mutual-fund flow sentiment (Ben-Rephael, Kandel & Wohl 2012) | monthly flows reversing over 4-10 months: too slow for a daily book |
| Financial-uncertainty SVAR (Ludvigson, Ma & Ng 2021) | a macro-econometric model, not a tradable rule |
| Day-night beta asymmetry (Hendershott, Livdan & Rösch 2020) | a cross-sectional beta sort needing overnight-only holding |
| Pre-FOMC drift (Lucca & Moench 2015) | already in RK211; the list cites Kurov, Wolfe & Gilbert (2021) for its fading after 2015 (not checked) |
| Fund fire sales and flow continuation (Coval & Stafford 2007; Lou 2012) | quarterly horizons |
| Equity-to-bond momentum spillover (Gebhardt, Hvidkjaer & Swaminathan 2005) | predicts corporate bond returns, not the index |

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-05 | catalog (`discovery.py dedupe`) | 43 term sets, one per candidate: names, abbreviations and synonyms (e.g. "VVIX", "vol of vol"; "HAR-RV", "realized quarticity"; "announcement day", "FOMC"; "52-week high"; "bid-ask spread", "Abdi"; "turn of the month", "month-end"; "yield curve", "T10Y3M") | about 300 hits | RK211, V6, C-MS5, RK153 (duplicates); RK14, RK154, RK149, RK79, RK293, RK171, RK24, C-RJ6, D2-D7 (related) |
| 2026-12-05 | ledger (grep) | 52 author names and key terms (Savor, Abdi, Corwin, Stivers, Bollerslev, Andersen, Tetlock, Brunnermeier, "yield curve", "NFCI", "policy uncertainty", ...) | counts and lines | confirmed the four duplicates; no entry for the other 39 |
| 2026-12-05 | risk governor (`research/strategies/risk_governor.py`) | its signal set | 11 signals | `move_hi`, `nfci_tight`, `cor1m_hi`, `vxn_hi` related to D45, D46, D11, D9 |
| 2026-12-05 | Crossref API | the 39 DOIs in the list, and Baele, Bekaert & Inghelbrecht (2010) | 40 records, 17 with abstracts | all resolve; two are NBER working-paper DOIs; abstracts read for D9, D11, D24, D34, D35, D46 and RK153's Etula et al. |
| 2026-12-05 | repository data (`tools/algorithm_index.py inputs`, `data/external/` listing) | every candidate's inputs | 174 series, warehouse minute bars for QQQ, SPY, TQQQ, RSP | 24 candidates runnable on data here |
| 2026-12-05 | GPR, BEX, FINRA, FRED, ALFRED, Yahoo (round 2b) | the free inputs above | the GPR page's daily .xls; the BEX page's workbook; FINRA's Reg SHO daily files; FRED DCPF3M and DTB3; 623 weekly ALFRED vintages of NFCI and ANFCI; PPLT, PL=F, GC=F | D29, D30, D36, D44 measured; D40 and D46 re-measured |
| 2026-12-05 | WebSearch | `Huang Jiang Tu Zhou "investor sentiment aligned" PLS sentiment index data download` | 10 results; Mendeley mirror, Alpha Architect | the index ends 2014: D37 stays blocked |
