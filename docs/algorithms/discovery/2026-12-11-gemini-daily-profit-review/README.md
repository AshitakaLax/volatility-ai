# Discovery batch 2026-12-11-gemini-daily-profit-review

Run with the [algo-discovery](../../../../.claude/skills/algo-discovery/SKILL.md) skill on
2026-12-11. Ledger entries: [§8D](../../../algorithm_ledger.md#8d-discovery-batches).

## The question

**Aspect:** exit (with regime and re-entry, and idle cash, as the outside report ranked them)

The owner gave an outside research report ("Quantitative Research Brief: Improving a
Daily-Profit Long-Only TQQQ Grid Book", produced by Google Gemini from a prompt written in
this repository). It ranks the books' nine components and proposes ten algorithms. The
question: would building any of the ten add to the TQQQ book's banked return per session,
or cut its downturn drawdown, beyond what is already built or measured here?

## Already in the catalog

| Lead | Catalog entry | New evidence found? |
|---|---|---|
| Average constituent correlation re-entry filter (Pollet & Wilson 2010; report #5) | D4 (mean-correlation alternative); COR1M/COR3M already outside series in the risk-governor study | yes: Bollerslev, Li & Tang 2026 (below) |
| Downside VRP / RIX re-entry gate (Feunou et al.; Gao, Lu & Song; report #4) | D6 (left jump tail, same options input), D18 (VRP re-entry, measured ❌), D10 (SKEW proxy) | yes: two papers, below |
| Closing-auction and LETF rebalancing harvest (report #7) | D26 (measured: 9 events, no effect), C-MS6 | yes: Shum et al. (below) |
| Pagan-Sossounov bear lockout (report #8) | X10's bear filter; the Lunde-Timmermann form was recorded by the [tail-risk batch](../2026-12-04-tail-risk-review/README.md) | Pagan & Sossounov verified; no new finding |
| Stock-bond comovement gate (Baele et al. 2010; report #9) | D41 (measured: no effect; all 80 flagged sessions already turbulent) | no |
| T-bill cash sleeve (report #9) | the engine's `execution.cash_yield_pct` (default: the historical money-market rate) | not an algorithm; see "Corrections" |
| Half-hour seasonality (Heston, Korajczyk & Sadka 2010; report #10) | V9 (time-of-day scaling), C-E4 (lists Heston et al.) | no |
| Dynamic grid trading, OU double stopping, overnight drift, Nagel liquidity provision (report's dropped list) | C-G4, RK75, RK154 and RK79, C-MR1 | no |

## Summary

Of the report's ten candidates, seven are entries already here, and four of those
have been measured: re-entry filters cost the grid its rebounds (D18 cost 16.6 points of
CAGR), the stock-bond gate never bound outside turbulence (D41), and the closing-auction
window had nine events (D26). The three that are new are all exits, the aspect the report
ranked first and the books' thinnest. Two are briefed: a target that shrinks as the
NATR regime nears its threshold (D56, from Eloe et al. 2008), and a target lowered by the
leveraged fund's volatility drag (D57, from Avellaneda & Zhang 2010). The third, GLFT's
limit-order liquidation (D58), is already built as the `inventory_pressure` sell policy,
which has never been measured. Two more go in the ledger: the opening-window buy pause (D59,
reference only) and value averaging (D60, ❌). Neither exit candidate has an empirical test
in the literature. The cheapest useful step is the composition matrix run of the
sell policies that already exist.

## Candidates

| ID | Candidate | Source | Outcome | Proposed fit | Why |
|---|---|---|---|---|---|
| D56 | [Regime-switching optimal selling rule](regime-switching-optimal-selling-rule.md) | Eloe et al. 2008 | brief | worth_testing | banks calm lots before the regime exit sells them; the report's own form is a no-op and is corrected |
| D57 | [Variance-drag-adjusted profit target](variance-drag-adjusted-profit-target.md) | Avellaneda & Zhang 2010; Lu, Wang & Zhang 2012 | brief | worth_testing | rescues lots stranded by 3x drag in chop; `age_decay` is a ready null |
| D58 | Optimal portfolio liquidation with limit orders | Guéant, Lehalle & Fernandez-Tapia 2012 | ledger only | reference_only | its long-only form is the built, unmeasured `inventory_pressure` sell policy |
| D59 | Opening-price inflation buy pause | Berkman et al. 2012; Lachance 2021 | ledger only | reference_only | the sell half is already what resting targets do; the buy half is a gate (L3: about ±0.5 points) |
| D60 | Value averaging | Edleson 1991; Hayley 2014 | ledger only | not_useful | its edge is a dollar-weighted-return artefact; the grid already buys more on falls |
| - | Downside VRP / RIX re-entry gate | Feunou et al. 2017; Gao, Lu & Song 2018 | evidence for D6, D18 | - | the same channel D18 measured (re-entry cost 16.6 points) and D6's options input |
| - | Average correlation re-entry filter | Pollet & Wilson 2010 | evidence for D4 | - | already recorded by the tail-risk batch |
| - | Closing-auction / LETF rebalancing window | Bogousslavsky & Muravyev 2023; Shum et al. 2015 | evidence for D26, C-MS6 | - | D26 measured it; Ivanov & Lenkey 2018 already recorded as C-MS6's critique |
| - | Bear lockout at −20% / +20% | Pagan & Sossounov 2003; Lunde & Timmermann 2004 | evidence for X10 | - | the entry level is about what is built; the trough exit was already recommended |
| - | Stock-bond comovement gate | Baele, Bekaert & Inghelbrecht 2010 | evidence for D41 | - | measured: no effect |
| - | T-bill cash sleeve | the report | not an algorithm | - | already modelled and already the deployment's cash sweep |
| - | Half-hour seasonality tilt | Heston, Korajczyk & Sadka 2010 | evidence for V9 / C-E4 | - | a cross-sectional stock result; V9 is built |

## Research order

0. **Measure what is built first.** `age_decay` and `inventory_pressure` are in
   `research/composition/exit_library.py` and have never been measured (the composition
   matrix run is pending, [research README](../../../research/README.md)). One run of each
   with Daily Ultimate's buys and regime exit answers D58 and gives D57 its null.
1. **D57**: the mechanism is an exact formula, the rule is one line, and `age_decay` is a
   matched null. Try the underlying-move form (target on QQQ's move) beside it.
2. **D56**: first check, on NATR history alone, how often the ratio passes 0.8 inside
   calm without a flip. If most such passes revert, the rule mostly cuts targets for
   nothing and should stop there.

## New evidence for existing entries

* **D4**: Bollerslev, T., Li, S. Z., Tang, Y. (2026). "Forecasting and Managing Correlation
  Risks." *Management Science*. <https://doi.org/10.1287/mnsc.2024.08294>
  [checked: summary (the record only)] -- the outside report says it finds out-of-sample
  gains from average-correlation risk targeting; not read here.
* **D6, D18**: Feunou, B., Jahan-Parvar, M. R., Okou, C. (2017). "Downside Variance Risk
  Premium." *Journal of Financial Econometrics*. <https://doi.org/10.1093/jjfinec/nbx020>
  [checked: summary (the record only)] -- splits the variance premium into downside and
  upside parts and reports that the downside part drives predictability. It needs option
  prices by strike, as D6 does. As a re-entry gate it is the D18 channel, which cost the
  TQQQ book 16.6 points of CAGR.
* **D6**: Gao, G. P., Lu, X., Song, Z. (2018). "Tail Risk Concerns Everywhere." *Management
  Science*. <https://doi.org/10.1287/mnsc.2017.2949> [checked: summary (the record only)] --
  RIX, a model-free rare-disaster concern index from out-of-the-money puts. Same input class
  as D6.
* **C-MS6, D26**: Shum, P., Hejazi, W., Haryanto, E., Rodier, A. (2015). "Intraday Share
  Price Volatility and Leveraged ETF Rebalancing." *Review of Finance*.
  <https://doi.org/10.1093/rof/rfv061> [checked: summary (the record only)] -- end-of-day
  volatility from leveraged-ETF rebalancing, against which Ivanov & Lenkey (2018, already
  C-MS6's critique) find fund flows offset most of the effect.
* **X10**: Pagan, A. R., Sossounov, K. A. (2003). "A simple framework for analysing bull and
  bear markets." *Journal of Applied Econometrics* 18(1), 23-46.
  <https://doi.org/10.1002/jae.664> [checked: summary (the record only)] -- the dating rule
  the tail-risk batch's Kole & van Dijk comparison already covers.

## Corrections to the report

* **The bear filter is on the fund, not QQQ.** The report says the filter "allows calm
  re-entry all the way down to −50% on QQQ (~−85% on TQQQ)". `build_regime` in
  `research/strategies/market_state_signals.py` tests the fund's own close against 50% of
  its 250-session high. For TQQQ that is a QQQ drawdown of roughly 20%, which is about the
  report's proposed lockout level. What the Lunde-Timmermann / Pagan-Sossounov form would
  change is the exit: re-entry on a rally from the trough. The tail-risk batch already
  recommended sweeping that.
* **Candidate 1's formula does nothing to calm lots.** It compresses targets only when the
  NATR percentile is above 0.5. The built regime calls that turbulent, and the regime exit
  has already sold the calm lots by then. D56 moves the compression to the calm side.
* **The cash sleeve is already modelled and deployed.** `execution.cash_yield_pct` defaults
  to the historical money-market rate (an EFFR proxy for SPAXX,
  `research/optimization/money_market_yield.py`), and the deployment's Fidelity cash sweep is
  SPAXX. The studies after Daily Ultimate set it to 0 to isolate trading. So the published
  per-session figures leave out the yield; they do not forgo it. An SGOV or BIL sleeve
  would add the gap between T-bill and money-market yields, minus trading it in and out of
  a one-symbol engine. Simple arithmetic puts a 4.5% yield on fully idle cash at about
  0.018% of equity a session. That is worth showing beside each book's trading figure, but
  it is a reporting change, not an algorithm.
* **Citations.** All 21 DOIs in the report resolve (OpenAlex), including the 2026
  *Management Science* paper. Several were written as Google-search links rather than DOIs.
  Some years are the print year where OpenAlex gives the online year: Feunou et al. 2017,
  Shum et al. 2015, Pagan & Sossounov 2002, Lachance 2020. The "2026 pre-registered
  replication of Baltussen, Da & Soebhag" was not searched here and is unverified.
* **"Distinct" claims.** Candidate 2 is distinct from C-MM2 as a paper, but its allowed form
  is `inventory_pressure`. Candidate 5 is distinct from RK87 and the absorption ratio's PCA
  form, but D4 already records Pollet & Wilson as its mean-correlation alternative.

## Data questions

| Input | Key | Needed by | Options |
|---|---|---|---|
| TQQQ and QQQ daily and minute bars | `ohlcv_daily`, `ohlcv_intraday` | D56, D57 | on the owner's machine (warehouse, minute bars from 2016); absent in this cloud checkout. Nothing new to obtain |

Neither brief needs data the project lacks. The options-based leads (DVRP, RIX) need option
prices by strike, the same open question as D6: the Fidelity bridge's daily TQQQ chain
captures, once months of them exist, or a vendor.

## Dropped

* The report's step widening by (1 + 3σ²₂₀ × 21) (inside candidate 3): C-G3's
  volatility-scaled step, already in the catalog.
* The report's opening-window sell (inside candidate 6): resting targets already fill
  whenever the open crosses them.

## Search log

| Date | Source | Query | Looked at | Kept |
|---|---|---|---|---|
| 2026-12-11 | outside report | the uploaded Gemini report (10 candidates, 6 dropped leads) | all 16 | D56-D60 and the evidence above |
| 2026-12-11 | catalog (`discovery.py dedupe`) | "portfolio liquidation", "limit orders", "optimal liquidation"; Guéant, Lehalle | C-MM2, RK246, RK276, RK368 | D58 as distinct paper, built form |
| 2026-12-11 | catalog | "opening price inflation", "buying at the open", "overnight returns", "paying attention"; Berkman, Lachance | D12, RK154 | D59 |
| 2026-12-11 | catalog | "optimal selling", "regime switching", "selling rule"; Eloe, Yin | RK102, RK131, RK103, RK104 | D56 |
| 2026-12-11 | catalog | "variance drag", "volatility decay", "path dependence", "leveraged etf"; Avellaneda | RK319, C-MS6, two concept pages | D57 |
| 2026-12-11 | catalog | "bull and bear", "turning point", "Bry-Boschan"; Pagan, Sossounov | tail-risk batch, RK102, RK106 | X10 evidence |
| 2026-12-11 | catalog (grep) | Feunou, "Tail Risk Concerns", Shum, Baele, "value averaging", Edleson, Baltussen, Heston | Baele on D41's page; Heston in C-E4; the rest absent | D60; evidence |
| 2026-12-11 | OpenAlex `resolve_references` | the report's 21 DOIs and the Eloe title | 21 exact matches | citations above |
| 2026-12-11 | OpenAlex `list_citations` | works citing Eloe et al. 2008 | 15 of 35 | none empirical |
| 2026-12-11 | OpenAlex `search_works` | `leveraged ETF volatility decay holding period return path dependence empirical` | 0 results | none |
| 2026-12-11 | OpenAlex `get_work` | Eloe et al. 2008; Avellaneda & Zhang 2010; Lu, Wang & Zhang 2012 | 3 abstracts | D56, D57 |
