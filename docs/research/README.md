# Research

How this project researches a trading algorithm, what it has built and learned so far, and every
study's write-up. Start here before designing anything new.

- [Where things live](#where-things-live) · [Starting a study](#starting-a-study) ·
  [The brief](#the-brief) · [Measuring](#measuring)
- [What exists: two families](#what-exists-two-families) ·
  [What has been learned](#what-has-been-learned) ·
  [Where something different could come from](#where-something-different-could-come-from)
- [Every study](#every-study)

## Where things live

| | Holds | Add to it when |
|---|---|---|
| `docs/research/<study>.md` | One study: the question, the answer, how it was measured, its caveats | Every study, from [TEMPLATE.md](TEMPLATE.md) |
| This page | The brief, the protocol, the lessons and the index | A study finishes: its row in [Every study](#every-study), and any lesson that should outlive it |
| [`docs/algorithm_ledger.md`](../algorithm_ledger.md) | Prior art: every published algorithm considered, with its verdict under the brief | A study weighs a published algorithm the ledger does not hold |
| [`docs/algorithms/`](../algorithms/README.md) | The long form of the ledger's in-scope entries, and a list of the ones worth testing | Only for an entry a study could build |
| `research/strategies/` | The algorithm: a `SizingStrategy`, registered in `strategy_registry.py`, its parameters in `param_schema.py` | The study builds one |
| `tools/probe_<study>.py` | The study's runs: named stages, nulls, stress, the report | The study measures anything |
| `config/<study>_<fund>.yaml`, `config/live_profiles/` | The chosen configuration, and what a deployment may switch to | The study recommends one |
| [`CHANGELOG.md`](../../CHANGELOG.md) | Why the code changed | The study changes code |

Four programs older than this layout keep their own files:
[`plan.md`](../../plan.md) (the staged indicator sweep, September),
[`docs/ml_plan.md`](../ml_plan.md) (learned models, phases ML-0 to ML-4),
[`docs/daily_risk_report_plan.md`](../daily_risk_report_plan.md) (the nightly report as a session's
risk) and [`docs/sweeps.md`](../sweeps.md) (the champion grid's sweeps, and how to rerun them).

## Starting a study

1. **Write the question as the owner asked it**, and what counts as an answer: the metric, the bar
   it must clear, the window.
2. **Check what is known.** [What has been learned](#what-has-been-learned) and
   [Every study](#every-study) here; the ledger's §2 summary for published algorithms; the
   [worth-testing list](../algorithms/README.md#start-here) for leads. An idea already ruled out
   needs a reason it would come out differently this time.
3. **Copy the template:** `cp docs/research/TEMPLATE.md docs/research/<study>.md`.
4. **Build** the algorithm in `research/strategies/` ([research/CLAUDE.md](../../research/CLAUDE.md),
   "Adding a strategy"). Any buy policy pairs with any sell policy through `composed`
   ([buy × sell composition](buy-sell-composition.md)), so a new buy rule or a new sell rule need
   not be a whole new strategy.
5. **Measure** it as [Measuring](#measuring) says, from a probe with named, rerunnable stages.
   `tools/probe_daily_ultimate.py`'s `run_one` is the runner the recent studies share.
6. **Write it up**, answer first: then how it was measured, the robustness checks, the caveats, and
   how to reproduce it.
7. **Pin** the chosen configuration in `config/` and, to trade it, a profile in
   `config/live_profiles/`. Paper comes first ([DEPLOY.md](../DEPLOY.md),
   [PRE_PRODUCTION_CHECKLIST.md](../PRE_PRODUCTION_CHECKLIST.md)).
8. **Index it:** a row in [Every study](#every-study), and its lessons below.

## The brief

The owner's standing rules. Every study so far has kept them; a study that needs one changed asks
first.

| | |
|---|---|
| Objective | Better return for the drawdown taken, judged on both. How a book does in a downturn (a QQQ correction of 10% or more, and 2022) counts as much as its CAGR. Each study states its own bar. |
| Instruments | Long stocks and ETFs only. Leveraged long ETFs (TQQQ) are in. |
| Out of scope | Short selling, inverse ETFs, options, futures, volatility ETFs (VIXY, UVXY), managed-futures ETFs. |
| Selling below cost | Only through a regime exit: a strategy's `lots_to_liquidate` with `execution.allow_signal_exit`. No price stops, no end-of-day flatten. `engine/trading/no_loss_guard.py` enforces it. |
| Venues | Alpaca, paper and live, and Fidelity through the bridge. Fidelity takes fractional shares only in the regular session, and only limit orders outside it. |

## Measuring

How the recent studies measure, so that their numbers compare. A study that departs from any of
this says so in its own "How it was measured".

| | |
|---|---|
| Engine | The real one: the strategy through `OptimizationController.run_sweep`, or a probe's `run_one`. `research/run_hf_sweep.py` threads neither `allow_signal_exit` nor cash yield, so it cannot run a regime-exit strategy as researched. |
| Fills | `execution.fill_model: intrabar` with `intrabar_fill: causal`: a fill is booked at a price its bar traded, and no buy level is computed from the bar it fills on (ledger §1, "Two measurement caveats"). |
| Costs | `costs: {model_type: dynamic_slippage, base_bps: 0.5, vol_multiplier: 0.3}`. |
| Idle cash | `execution.cash_yield_pct: 0.0` from Daily Ultimate on. The Ultimate studies used the historical short rate. Say which. |
| Data | Minute bars from the warehouse (`engine/warehouse/bars.py`) from 2016-01-04, scored from 2017-01-03 after the warm-up. |
| Account | $250,000, in whole shares (`whole_shares: true`) for anything meant for a broker. Fixed-dollar lots unless compounding is the question. |
| Report | Per-session geometric return, CAGR, max drawdown and Calmar, with 2017–2021 and 2022 on apart, calendar years, and the QQQ corrections. Rank by Total Return % or Calmar, never `Capital Velocity Index`, which saturates. |
| Stress | `tools/stress_paths.py`'s three bears deeper than 2022, and fresh accounts started at the worst moments. One path with one 2022 decides most numbers. |
| Controls | A null beside every signal: the same book fed an averaged, shuffled or random version of it (the TFT's average-forecast null, plan.md's random regimes, the risk overlay's shifted schedules). |
| Selection | The best of many runs is flattered. Give the number of trials, the deflated Sharpe or PBO, and treat runs within 0.002% a session of the best as a tie. |
| Screens | Warehouse and server runs use level fills and zero costs: a screen, never a result. Re-measure finalists as above. |

## What exists: two families

Each study measured in its own window and with its own settings, so compare numbers within a
study, not across these rows. What trades where is in [DEPLOY.md](../DEPLOY.md).

**The grid family (TQQQ).** Buy a lot on each pullback, sell each lot at its own target, and let
the no-loss guard hold the rest. Every grid book since October is Ultimate plus additions:

| Algorithm | Study | What it adds | Headline |
|---|---|---|---|
| Champion grid, `hf_local_reference` | [sweeps.md](../sweeps.md), ledger V5 | Dollar lots on every 0.075% pullback from a local reference, each sold at +30% | 50.8% CAGR, 71.7% max DD (ledger batch) |
| `ultimate` | [Ultimate](ultimate-algorithm.md) | A causal NATR regime (calm or turbulent), a bear filter on calm re-entry, capitulation-close reversal lots while turbulent, calm lots sold an hour into the flip | 29.7% CAGR, 13.7% max DD, Calmar 2.16 |
| `daily_ultimate` | [Daily Ultimate](daily-ultimate.md) | Aimed at +0.1% of equity a session: 0.8% lots at each 0.2% pullback, +12% targets | 0.160% a session, 29.9% max DD; 0.099% from 2022 |
| Reserve | [Daily Ultimate Reserve](daily-ultimate-reserve.md) | 0.25% compounded lots, cash while turbulent, a pause once the session is up 0.1%, a drawdown throttle | 0.101% a session, 18.5% max DD; 0.077% from 2022 |
| Governed | [Risk governor](risk-governor.md) | A buying pause on four of five outside warnings | 0.100% a session, 18.5% max DD (0.098%, 20.6% without) |
| `forecast_harvest` | [Forecast Harvest](forecast-harvest.md) | Whole shares; ¾ of each calm lot sold by the day at a level from the report, ¼ at +20% | 0.144% a session, 24.5% max DD; banks a profit on 54% of invested sessions |
| `daily_harvest_dd` | [Daily Harvest](daily-harvest.md) | Forecast Harvest under a drawdown floor at a 40, 50, 60 or 70% budget | 60% book: 0.142% a session, 23.0% max DD on the history, 59.7% from the worst fresh start |

**The exposure-book family (RSP).** Hold a target share of equity and reset it once a session; not
a grid.

| Algorithm | Study | What it is | Headline |
|---|---|---|---|
| `ultimate_rsp` | [Ultimate-RSP](ultimate-rsp.md) | Target = the average of PLUS_DM and ADOSC "in" votes, reached an hour into the session | 11.2% CAGR, 11.9% max DD (buy-and-hold 12.0%, 39.1%) |
| `ultimate_ursp` | [Ultimate-URSP](ultimate-ursp.md) | The same votes × a bear gate graded from a 25% to a 55% drawdown, on 2× RSP simulated from 2004 | 11.7% CAGR, 28.0% max DD (buy-and-hold 11.2%, 88.5%) |
| `ultimate_blend` | [Ultimate-Blend](ultimate-blend.md) | The votes plus how calm the fund is for itself (a rank, not a switch) × that gate, on TQQQ | Median of 23 fresh accounts opened 1999–2021: 30.8% CAGR, 34.8% max DD, the best return for its drawdown of every book here |

Around them: the [buy × sell composition](buy-sell-composition.md) framework (74 buy and 14 sell
policies, any pair runnable from `cli.py matrix` or the web), 50 single-symbol `rk<N>_*` strategies
and 54 portfolio allocators built from the ledger (recorded as unmeasured in
[`implementation_status.csv`](../algorithms/implementation_status.csv)), and the learned sizers of
[`ml_plan.md`](../ml_plan.md).

## What has been learned

Each line is a measured result; follow the link for its evidence and caveats.

**What moves the result**

- **Regime on volatility's size, never its direction.** NATR regimes gating the TQQQ grid reached
  Calmar 1.30–1.40; MACD, PSAR and Heikin-Ashi regimes −0.09 to 0.26. Trend switches sell near lows
  and buy back near highs. ([Ultimate L1](ultimate-algorithm.md#lessons-learned-with-evidence);
  [plan.md](../../plan.md))
- **The regime is the drawdown control.** Gating the buying keeps a 3× fund's drawdown near 30%
  rather than 80%. ([Forecast Harvest](forecast-harvest.md#what-was-built))
- **The edge is harvesting volatility; the risk is inventory.** Under the no-loss guard every lot
  bought in a decline needs a larger recovery, and a plain grid has about zero expected value on a
  random walk. ([Ultimate L2](ultimate-algorithm.md#lessons-learned-with-evidence);
  [correction strategies, G4](correction-strategies.md))
- **Every regime flip costs.** A five-session minimum hold cut flips from 138 to 94. Selling an hour
  into the flip session instead of at its open turned the cost of detection from −8 to −10% into
  +1 to +3%. ([Ultimate L7, L14](ultimate-algorithm.md#lessons-learned-with-evidence))
- **A downturn's loss is calm re-entry inside the bear.** A bear filter on re-entry cut max drawdown
  from 22.3% to 16.5%, but it was found by studying 2022 and most of its benefit is there.
  ([Ultimate L8, L12](ultimate-algorithm.md#lessons-learned-with-evidence))
- **Capitulation-close reversal is reliable and small:** 94–100% of trades reach their target, but
  51–132 trades in ten years. It is what a book does inside a downturn, not a book.
  ([Ultimate L11, L13](ultimate-algorithm.md#lessons-learned-with-evidence))
- **Take the regime from the market, not the traded fund.** SOXL on its own NATR: Calmar 0.43–0.67;
  on TQQQ's regime: 1.06–1.16. ([Ultimate L15](ultimate-algorithm.md#lessons-learned-with-evidence))
- **The grid design is for leveraged funds.** On an unleveraged fund, gating halves return and
  drawdown together; RSP needed a design of its own. ([Ultimate L16](ultimate-algorithm.md#lessons-learned-with-evidence);
  [Ultimate-RSP](ultimate-rsp.md))
- **Cap what a book has committed, not what it holds.** A cap on market value refills as lots
  fall: the forecast book averaged a 3x fund down to −80% in 2000 and 2008 that way, and −35 to
  −46% capped on cost. In a range that stays volatile, the regime exit's sales at a loss are what
  every committed TQQQ book lost (−13 to −18% over one 95-session range).
  ([Forecast Window](forecast-window-2027.md))
- **Entry gates and lot throttles are refinements.** Gates move CAGR about half a point on most
  funds; shrinking lots in a drawdown scales return and drawdown together.
  ([Ultimate L3, L4](ultimate-algorithm.md#lessons-learned-with-evidence))
- **Fixed-dollar lots are the cheaper risk.** Compounding Daily Ultimate's lots left its return at
  0.160% a session and doubled its drawdown to 59.9%. ([Daily Ultimate](daily-ultimate.md))
- **Selling by the day costs return.** Each of Daily Ultimate's daily switches cost return per
  session, and none reached +0.1% a session after 2022. ([Daily Ultimate](daily-ultimate.md))
- **Idle cash is most of a regime book on volatile days.** A yield on it was the only slow-day
  lever that paid. ([Daily Harvest](daily-harvest.md))
- **NATR on the fund's own daily range is the regime's measure to beat.** HARQ, bipower and total
  5-minute variance cost the TQQQ Daily Ultimate book 17-30 points of CAGR (they miss the overnight
  gap and flip more), and NATR from QQQ's bars instead of TQQQ's cost 14.6 points with 12 more
  points of drawdown, so L15 does not carry to this book. ([Market-state signals](market-state-signals.md))

**What has not helped, so far**

- **The forecasts here see the spread, not the direction.** The TFT's quantiles beat a naive
  forecast by 5–6% (pinball loss), and the rank correlation of its mean with the outcome is −0.011
  to +0.011; Chronos-2 has no direction skill either. Use a forecast for levels and spacing, never to
  bet on the mean. ([TFT](tft-composite.md); [Daily Harvest](daily-harvest.md))
- **Outside data helps only as a broad buying pause:** about two points of the reserve's drawdown,
  from one episode, and nothing on Daily Ultimate. As a veto or an override of the regime it costs
  return. ([Risk governor](risk-governor.md))
- **Re-entry filters cost the grid its rebounds.** Of 24 outside signals tested alone, each of
  the nine re-entry conditions that moved the TQQQ book by more than a point cost it 3.8-33 points of
  CAGR; what helped was a pause on calm-grid
  buying, in 2022 alone (an EPU pause: Calmar 1.61 to 1.90, beating 19 of 20 shifted nulls, with
  about three such ranks expected by chance among 21). ([Market-state signals](market-state-signals.md))
- **A nightly report cannot drive a lever yet.** No proxy-driven lever passes its gate, and a report
  would have to beat the proxy by a wide margin first. Design so that a wrong report cannot hurt:
  Forecast Harvest moves by under 0.002% a session at any accuracy short of perfect.
  ([Risk overlay](risk-overlay.md); [Forecast Harvest](forecast-harvest.md))
- **More drawdown budget bought drawdown, not return,** on the history; a floor binds only for a
  fresh account in a crash. ([Daily Harvest](daily-harvest.md))
- **No indicator regime in the staged sweep beat buy-and-hold on return** (0 of 174 settings on
  TQQQ, 0 of 120 on RSP), and no learned sizer has yet cleared the ML plan's bar: beat the champion
  grid out of sample. ([plan.md](../../plan.md); [ml_plan.md](../ml_plan.md))

**How results mislead**

- **The grids' calm regime is one lucky lookback.** NATR(14) under its 100-session median is a peak of
  the window it was chosen on: at 90 sessions Daily Harvest 60's drawdown goes from 23% to 39%, at 150
  its CAGR from 42% to 25%. On a regime voted over 21 settings it makes 22%. Move every regime setting
  before believing a book, and prefer a rank or an average to a threshold.
  ([Ultimate-Blend](ultimate-blend.md#why-the-live-books-record-overstates-them))
- **One start date is one test.** On accounts opened each January from 1999 to 2021, no grid book's
  median CAGR passes 17%, against 42–48% on 2017–2026. STQQQ is a fair stage for this: redrawing
  2016–2026's minutes as its early years are drawn moves no book by more than about two points.
  ([Ultimate-Blend](ultimate-blend.md))
- **A win on Sharpe can hide the drawdown.** Two pairs from the whole library beat Ultimate-Blend on
  median Sharpe and on the bad window, and so did their neighbours. Held small enough to fall no
  further than it does, they make 16–19% a year against its 23%. Put the worst drawdown in the rule
  before the race, not after. ([Ultimate-Blend](ultimate-blend.md#results))
- **Pin the bars for the length of a study.** The nightly refresh rescales a fund's whole history after
  a dividend. Nothing about the market changes, yet one six-year account moved by up to 1.9 points of
  CAGR. `tools/probe_ultimate_blend.py` saves its bars beside its results.
  ([Ultimate-Blend](ultimate-blend.md#caveats))
- **2022 decides most numbers.** Report 2017–2021 and 2022 on apart: Daily Ultimate, the reserve,
  the governed reserve and Forecast Harvest all fall short of +0.1% a session from 2022 (0.076% to
  0.099%).
- **The best of many runs is flattered.** Ultimate's Sharpe gain has a deflated Sharpe of 0.63–0.70
  over 556 trials and a PBO of 0.76; its robust gains are the drawdown and the downturns.
  ([Ultimate](ultimate-algorithm.md#recommended-configuration-deployable-one-strategy-on-tqqq))
- **A calm-grid lever acts only on calm sessions.** Most stress flags fall on turbulent ones (a
  flight-to-safety pause: 32 of 265 paused sessions calm; a stock-bond rule: none of 80), so they
  barely touch the book. Count the calm sessions before reading a lever's result.
  ([Market-state signals](market-state-signals.md))
- **Screens are not results.** Before causal booking, 125 of 183 champion buys on a synthetic test
  were booked above their bar's high. ([Ledger §1](../algorithm_ledger.md#1-how-to-read-this-ledger))
  Level booking can also hide a strategy's edge. Forecast Window's turbulent grid sized buys at a stale
  level 16% above the market, capped itself shut and sat out weeks: +4.6% expected under level, +12.1%
  under causal. Submit browser runs with `intrabar_fill: causal`.
  ([Forecast Window](forecast-window-2027.md#browser-runs))

## Where something different could come from

Everything above trades one fund, in the regular session, almost entirely from that fund's own
bars, with a regime deciding when it may buy or hold. A study that wants a genuinely different
algorithm changes one of these, and the table says where each has been left open.

| Axis | What every book so far does | Open |
|---|---|---|
| Regime | NATR against its 100-session median on the fund's bars (RSP: PLUS_DM / ADOSC votes) | Hidden Markov (RK102), Bayesian online changepoint (RK104), an EVT tail-risk governor (RK130), GARCH bands (RK195): worth testing, unmeasured |
| Entry | Each pullback from a local reference; a reversal lot after a −8% session | Turn of the month (RK153); Connors RSI-2 (RK146) on TQQQ, though RSP rejected it standalone ([Ultimate-RSP](ultimate-rsp.md), A2); the composition library's 74 buy policies, whose matrix run is pending |
| Exit | A target per lot, a day level from the report, the regime exit | The 14 sell policies; the TFT take-profit on RSP, a lead from one window |
| Sizing | Fixed-dollar lots, a drawdown throttle or floor | Fractional Kelly (RK134); conformal risk bounds (RK127, RK132) |
| Fund | TQQQ, or RSP alone | SOXL on the market's regime (Ultimate L15); rotation and HRP books (`tools/rotation.py`, `tools/portfolio_book.py`) built, unmeasured; a portfolio-level book needs the engine to see more than one symbol. Backtests can now hold idle cash in a second fund (`cash_instrument`), the first step |
| Information | The fund's bars, outside series, the morning forecast | TQQQ's option chain (IV, skew, dealer gamma), collected each trading day by the Fidelity bridge since extension 0.8.0; testable once months of it exist ([Risk governor, Open](risk-governor.md#open)) |
| Session | The regular session | Fidelity's pre-market and after-hours, blocked on capturing its order ticket ([Fidelity extended hours](fidelity-extended-hours.md)) |

The ledger's own [next actions](../algorithm_ledger.md#11-next-actions-in-order) date from
October; check each against the studies since before starting on one.

## Every study

| Study | Date | Question | Answer | State |
|---|---|---|---|---|
| [Correction strategies](correction-strategies.md) | Oct 3 | Which published intraday algorithms could raise return over drawdown in a correction? | Not one strategy but three layers: a regime that decides when lots may be sold, a grid that slows as volatility rises, intraday momentum as a buy gate. 66 records, now the ledger's §8A | Survey |
| [Ultimate](ultimate-algorithm.md) | Oct 3–4 | The most intraday success and steady gains in downturns, from every lesson in the ledger | `ultimate`: 29.7% CAGR at 13.7% max drawdown, positive in all 42 detected downturns | Built: `config/ultimate_tqqq.yaml` |
| [Ultimate-RSP](ultimate-rsp.md) | Oct 4 | The same aims for RSP, designed from scratch | `ultimate_rsp`, a daily exposure book: 11.2% CAGR at 11.9% max drawdown, against buy-and-hold's 12.0% at 39.1% | Built: `config/ultimate_rsp.yaml` |
| [Ultimate-URSP](ultimate-ursp.md) | Oct 5 | A strategy for URSP, a 2× equal-weight fund with a year of history | Ultimate-RSP's votes under a graded bear gate: 11.7% CAGR at 28.0%, against 11.2% at 88.5% (simulated from 2004) | Built: `config/ultimate_ursp.yaml` |
| [Fidelity extended hours](fidelity-extended-hours.md) | Oct 27 | What does trading at Fidelity outside the regular session need? | What the captures show; the order ticket is not yet captured, so those windows stay off | Blocked on a capture |
| [Buy × sell composition](buy-sell-composition.md) | Oct 31 | Can any buy run with any sell, and is there a best buy, sell or pair? | 74 buy and 14 sell policies, partial-lot selling, `cli.py matrix` and the web pipeline are built; the matrix's real run is not | Built; results pending |
| [Daily Ultimate](daily-ultimate.md) | Nov 5–7 | Which fund, buy and sell make +0.1% of equity a session? | TQQQ with Ultimate's buying and regime exit: 0.160% a session at 29.9% max drawdown; 0.099% from 2022 | Built: `config/daily_ultimate_tqqq.yaml` |
| [TFT in compositions](tft-composite.md) | Nov 7 | Does a Temporal Fusion Transformer help as a buy or a sell, on TQQQ or RSP? | Not as a buy (level with its null); a small lead as an RSP sell | Measured |
| [Daily Ultimate Reserve](daily-ultimate-reserve.md) | Nov 8 | +0.1% a session at the least drawdown and the most cash, through a worse bear | 0.101% a session at 18.5%, 25% of the account in TQQQ on average; 0.077% from 2022 | Built: `config/daily_ultimate_reserve_tqqq.yaml` |
| [Risk governor](risk-governor.md) | Nov 10 | Which outside data gives the trading an advantage? | A buying pause on four of five outside warnings: two points of the reserve's drawdown, nothing on Daily Ultimate | Built: `config/daily_ultimate_governed_tqqq.yaml` |
| [Risk overlay](risk-overlay.md) ([tables](risk-overlay-results.md)) | Nov 20–23 | How much should the nightly risk report change a session's buying? | No proxy-driven lever passes its gate; reports stay advisory | Measured |
| [Forecast Harvest](forecast-harvest.md) | Nov 23 | A whole-share TQQQ book that takes mostly daily profits, its reward set by the report | 0.144% a session at 24.5% max drawdown, banking on 54% of invested sessions | Built: `config/forecast_harvest_tqqq.yaml` |
| [Daily Harvest](daily-harvest.md) | Nov 30 – Dec 1 | Four books held to 40, 50, 60 and 70% drawdowns, read from the morning forecast | Forecast Harvest under a drawdown floor; the 60% book makes 0.142% a session | Built: `config/daily_harvest_{40,50,60,70}_dd_forecast_tqqq.yaml` |
| [Market-state signals](market-state-signals.md) | Dec 5 | Do the 24 outside signals of a round-2 candidate list that run on data here improve Daily Ultimate on TQQQ or RSP? | None changes a configuration; two are worth a study: an EPU buy pause (TQQQ Calmar 1.61 to 1.90, null rank 0.95, from 2022) and a bond variance-premium signal (the only decisive screen; its wider-step lever barely acted). Intraday replacements for NATR and most re-entry filters cost heavily | Measured |
| [Ultimate-Blend](ultimate-blend.md) | Dec 23 | Which algorithm holds up on accounts opened in every year since 1999? | `ultimate_blend`, two timing signals under one gate: median 30.8% a year against 9.6–16.5% for the live books, at similar drawdowns; the live books' 2017–2026 record rests on one lookback. Of the library's 1,955 measurable configurations two beat it on Sharpe and the bad window, and both lose 58–61% at worst against its 44% | Built: `config/ultimate_blend_tqqq.yaml`; no paper trial yet |
| [Governor votes](governor-votes.md) | Dec 5 | Do EPU (D39) and the bond variance premium (D45) improve the risk governor's buy pause? | Not past the bar: the rule's picks failed from 2022 on; "governor or EPU" and a wide 4-of-11 vote led on the plain book and in most stress paths, chosen after the fact; nothing moves RSP | Measured |
| [Forecast Window](forecast-window-2027.md) | Dec 12 | The most profit from the Dec 12, 2026 forecast (Dec 14 2026 – Apr 30 2027), from the existing strategies | `forecast_window`: Daily Harvest capped by the forecast's branch and level (committed cost, trimmed in profit): +11.1% expected over the window on fresh draws of its four branches against −2 to +1% for every committed book; trails Ultimate on real corrections (+17 vs +22%) and loses 39–46% in busts past the forecast's floor | Measured |
| [STQQQ pick replays](stqqq-pick-replays.md) | Dec 10 | How do the 904 TQQQ engine picks do on a simulated TQQQ back to 1999 (STQQQ)? | Median max drawdown 30% against 1.7% on TQQQ; 179 picks pass 90%; only regime-exit books (Ultimate, Daily Harvest DD) avoid wipe-outs; TQQQ and STQQQ CAGR ranks correlate about 0.25 | Measured |
