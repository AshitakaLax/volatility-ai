# Daily Harvest — four TQQQ books at four drawdown budgets, read from the morning forecast

Nov 30, 2026 · Built and swept; the 60% book refined Dec 1 · `daily_harvest_dd` (`research/strategies/daily_harvest_dd_sizing.py`),
`tools/probe_daily_harvest.py`, `tools/backfill_chronos_reports.py`,
`config/daily_harvest_{40,50,60,70}_dd_forecast_tqqq.yaml`,
`config/live_profiles/daily-harvest-{40,50,60,70}-dd-forecast.yaml`

## The ask

Four new algorithms, `daily-harvest-40-dd-forecast`, `-50-`, `-60-` and `-70-`, that:
1. target a **drawdown of 40%, 50%, 60% and 70%**;
2. take **daily profits** from the fund's volatility;
3. let the **forecast** change how much is bought and sold.

It also asked for an expansive search and testing, with online and local sources, and for any data
that would improve the result.

## Answer

Four profiles, each Forecast Harvest under a Grossman–Zhou drawdown floor at its budget. Forecast
Harvest here means:
- whole TQQQ shares;
- three quarters of each calm lot sold by the day, at the morning forecast's level;
- the rest sold at +20%;
- 10% × 2 capitulation lots;
- the NATR regime's exit.

| Profile | Floor | /session | CAGR | History DD | Worst fresh account | Banking |
|---|---|---|---|---|---|---|
| `daily-harvest-40-dd-forecast` | 40% at 1.6× | 0.087% | 24.5% | 21.3% | 39.4% | 33% |
| `daily-harvest-50-dd-forecast` | 50% at 1.6× | 0.116% | 33.7% | 22.1% | 49.3% | 41% |
| `daily-harvest-60-dd-forecast` | 60% at 1.64×, day parts from +0.1% | **0.142%** | **42.8%** | 23.0% | 59.7% | **50%** |
| `daily-harvest-70-dd-forecast` | 70% at 1.6× | 0.144% | 43.4% | 24.4% | 66.5% | 54% |
| TQQQ held | | 0.118% | 34.6% | 81.7% | 95.0% | |

"Banking" is the share of invested sessions that bank a profit. The worst fresh account is the
drawdown from the start of $250,000 started at the worst moments; the worst of these is a 60%
crash on a calm session (section 5).

- **In a cash account the history never comes near these budgets.** The family tops out at about
  0.15% a session with a 25–30% drawdown, and every way to spend more budget bought drawdown,
  not return (sections 1–2).
- **A fresh account in a crash is where the budgets bind, and the floor is what holds them.**
  Without it, the crash takes Forecast Harvest 67.6% from a fresh start. With it, each book
  stops at its budget, and a larger budget buys return. The step from 40% to 50% is worth 0.028%
  a session, 50% to 60% 0.026% (with the 60% book refined), and 60% to 70% only 0.002%.
- **The 60% book is the refined one (section 7) and the best balance of the four.** It earns
  within 0.002% a session of the 70% book. It banks a profit on half its invested sessions, and
  its worst case is 7 points smaller.
- **The forecast sizes the day, not the direction.** Chronos-2 has no skill at the direction
  (section 3). Its σ sets each session's day level. No book depends on the report being right:
  wrong, useless and good synthetic reports move the 60% book by at most 0.001% a session.

## The rule

For each budget B, the choice is **the highest geometric daily return among runs whose maximum
drawdown stays at or under B%.** It has to stay there on the history and also in every fresh
account (section 5): $250,000 started at the worst moments, including a 60% crash on a calm
session.
- The drawdown is the ask's first target, so it binds.
- Banking daily is preferred: where any run inside B banks a profit on at least half its invested
  sessions (Forecast Harvest's rule, `docs/research/forecast-harvest.md`), the choice is among
  those.
- Runs within 0.002% a session of the best count as a tie, because the best of hundreds of
  backtests is flattered (Bailey & López de Prado). A tie goes to the run that banks more often,
  then to the smaller worst-case drawdown.

"Invested sessions banking a profit" is the share of sessions that opened holding TQQQ and realised
a profit before the close; it is what "daily profits" means here.

Every run is measured as Forecast Harvest's were (`tools/probe_daily_ultimate.py`'s `run_one`):
- intrabar fills booked **causally**;
- dynamic slippage of 0.5 bp plus 0.3 × the bar's range;
- **no yield on idle cash**;
- $250,000, **whole shares**;
- TQQQ minute bars from 2016-01-04, scored from 2017-01-03 to 2026-11-20 (2,490 sessions).

The budget is a ceiling on the backtest's worst drawdown, not a forecast of the next one. One
path with one 2022 decides most of each number; the robustness section is there for that reason.

## What was built

`DailyHarvestDrawdownSizing` (`strategy_id: daily_harvest_dd`) is Forecast Harvest with the levers
below. Each is off at its default, and with all of them off it is Forecast Harvest exactly, blotter
for blotter (`research/tests/test_daily_harvest_dd.py`). Nothing added can sell below cost: the new
sales are profit-target sales through `engine/trading/no_loss_guard.py`, and the one loss path is
still Ultimate's regime exit behind `execution.allow_signal_exit`.

| Lever | What it does | Source |
|---|---|---|
| **Calm core** (`calm_core`, `core_*`) | Holds a share of equity in TQQQ while the regime is calm, bought in pieces from the session's first minutes and topped up when short. Each core lot sells at its own target, and the core goes with the calm lots at the regime exit. Nothing is bought for it in turbulence. | This search (the frontier, below); regime timing of leveraged funds: Gayed & Bilello |
| **Forecast-managed core** (`core_vol_target`, `core_trim`) | The core's weight is scaled by the target ÷ the morning report's one-day σ, and only ever shrunk. When the core is over its weight, lots in profit are trimmed at the market. | Moreira & Muir; the forecaster's record, below |
| **Drawdown budget** (`dd_budget`, `dd_multiplier`, `dd_tail_k`) | No buy may take exposure above a multiple of the cushion over (1 − B) × the peak. The multiple can come from the report's 5% tail. The budget only stops buying; it never sells. | Grossman & Zhou; CPPI (Black & Perold); Busseti, Ryu & Boyd |
| **Buy floor** (`buy_floor_k`) | No grid buy fills below the previous close × (1 + k × the session's 5% quantile), from the morning report or the fund's own volatility. On a day falling past the forecast's tail, the grid stops catching the knife. It only skips buys. | Black & Perold (gap risk); this search's calm-session crash |
| Turbulent grid (`turbulent_grid_scale`, `turbulent_step_scale`) | Keeps the grid buying in turbulence at a fraction of the size and a multiple of the step. | — |
| Regime exit (`regime_exit`) | At the flip, `all` (Ultimate's exit), `profitable` (sell only lots in profit) or `none`. | — |
| Forecast volatility target (`forecast_vol_target`) | Scales grid lots by the target ÷ the report's σ. | Moreira & Muir |
| Banking (`bank_sigma_ratio`, `bank_z`) | Sells winners whole at minute 30 of a session the report expects to be wide or down. | — |
| Day-fraction tilt (`day_fraction_tilt`) | Sells more of each new lot by the day when the report leans down. | — |

Forecast Harvest's own forecast levers (the day level at `day_k` × the report's p75, and the lot
tilt) stay.

A live trader starts cold each session, so it rebuilds this state by replaying history.
- A core lot carries `Lot.entry_tag: core`, so `resume()` knows it whatever its target.
- A core book must name `swing_target`, so a resumed day part never takes a core lot's target as its
  own.
- A core buy counts toward the core for up to five bars until its fill is seen, so a late live fill
  is not bought twice.

## Results

### 1. The grid's own levers add drawdown, not return (the frontier, 55 runs)

The frontier tried every way the grid could hold more and so spend a bigger budget. It crossed
three lot sizes, fixed or compounding lots, three regime exits, and three turbulent books. All of
them read the causal proxy reports.

| Run (lot, sizing, regime exit, turbulent book) | /session | CAGR | Max DD | Invested sessions banking |
|---|---|---|---|---|
| **Forecast Harvest** (0.8%, fixed, all, reversal 10% × 2) | **0.143%** | 43.4% | **24.4%** | **54%** |
| same, reversal lots 20% × 4 | 0.146% | 44.2% | 24.8% | 55% |
| same, a turbulent grid beside 10% × 2 | 0.140% | 42.2% | 26.1% | 60% |
| 1.6% lots | 0.148% | 44.9% | 27.8% | 44% |
| 3.2% lots | 0.142% | 42.7% | 32.4% | 41% |
| 0.8% lots, compounding | 0.139% | 41.8% | 42.8% | 35% |
| calm lots kept through the flip (`none`) | 0.146% | 44.4% | 58.8% | 38% |
| only calm lots in profit sold at the flip (`profitable`) | 0.118% | 34.5% | 68.5% | 40% |
| best of all 55: 1.6%, fixed, all, 20% × 4 | 0.151% | 46.1% | 28.2% | 45% |
| TQQQ held | 0.118% | 34.6% | 81.7% | |

**The best of 55 runs earns 0.008% a session more than Forecast Harvest at 4 points more
drawdown, and it banks fewer sessions.**
- **Bigger or compounding lots** spend cash faster on the same dips. They take the drawdown to
  32–61% and add nothing: the grid's edge is where it buys, not how much.
- **Keeping calm lots through a turbulent spell** earns more in 2017–21 (0.24% against 0.21% a
  session). It then gives all of that back in 2022, when the lots ride an 80% fall.
- **The regime exit** realises $2.5 million of losses over the decade, on a book that grows from
  $250,000 to $9.0 million. It is still the cheapest drawdown control in the search: every
  alternative to it costs more return than those losses.

### 2. A calm-regime core: the same return by another route, and no room for both (43 runs)

TQQQ held only while the regime is calm, and sold at the first turbulent session, needs no grid.
It gives:
- 0.152% a session at a 37.8% drawdown, from daily bars;
- **0.148% at 37.4%** in the engine (`calm_core: 1`).

That is the grid's return on a different path. Daily bars suggested that a core beside the grid
would add most of the core's return: 0.18–0.27% a session at a 32–51% drawdown. **That estimate
assumed money the account does not have.**

| Core (share of equity, while calm) | /session | Max DD | Invested sessions banking | Average exposure |
|---|---|---|---|---|
| none (Forecast Harvest) | 0.143% | 24.4% | 54% | 35% |
| 25% | 0.149% | 28.0% | 47% | 40% |
| 40%, sized by Chronos-2's σ (3% target), trimmed in profit | 0.150% | 29.9% | 48% | 42% |
| 55%, sized by the proxy's σ (3% target) | 0.150% | 30.4% | 40% | 44% |
| 70% | 0.148% | 34.1% | 39% | 46% |
| 85% | 0.147% | 36.7% | 38% | 48% |
| 100% (no grid left) | 0.148% | 37.4% | 24% | 48% |

- **The calm grid already holds most of the cash.** The book's average exposure is 35% only
  because it is in cash for the turbulent half of the decade. While calm it buys every 0.2%
  pullback and keeps the swing parts, so a core takes cash the grid would have spent on its best
  buys, the deep calm dips.
- **Every core is worth about 0.005% a session**, for 4–13 points more drawdown and fewer sessions
  banked. No core keeps half the invested sessions banking. A core the forecast lets grow past
  its weight (`grow1.5`) takes the cash first and banks even less.
- **Sizing the core by the forecast** (`core_vol_target`, the volatility-managed portfolio) and
  trimming it in profit move results by about 0.001%. That is less than the gap between two
  plain cores.

**What would spend a bigger budget is leverage while calm, and it is not available here:**
- **The engine models a cash account.** Buying power is cash.
- **Margin on a 3× fund is rationed.** FINRA sets a leveraged fund's maintenance margin at the
  usual 25% times its leverage, 75% for TQQQ ([Regulatory Notice 09-53](https://www.finra.org/rules-guidance/notices/09-53)).
  That allows about a third more than the cash, and a modest fall then forces a sale.
- **A forced sale is a loss through a path the owner's rule does not allow.**

The same family on SOXL tops out lower: 0.120% a session at a 62% drawdown
(`docs/research/daily-ultimate.md`).

### 3. The forecaster's record: Chronos-2 calls the size of a day, not its direction

`tools/backfill_chronos_reports.py` ran the morning forecast service's own generator (Chronos-2,
zero-shot) for every session from 2017-01-03 to 2026-11-20. Each report used only the data before
its session, as the service makes it at 08:00 ET. All 2,490 reports were made. Each report's next
session is scored against TQQQ's close, beside the causal proxy (VXN with realised volatility)
and a 10-session realised volatility:

| Source | Period | ρ(median, return) | z std | ρ(σ, \|return\|) | Inside 50% | Inside 90% |
|---|---|---|---|---|---|---|
| **Chronos-2** | 2017–21 | 0.106 | 1.17 | 0.540 | 45% | 87% |
| | 2022–24 | −0.043 | 1.20 | 0.328 | 44% | 84% |
| | 2025 | −0.109 | 1.23 | 0.414 | 48% | 85% |
| | 2026 | −0.051 | 1.27 | 0.319 | 43% | 85% |
| | **all** | **0.024** | 1.19 | **0.463** | 45% | **86%** |
| Proxy (VXN + RV) | all | — (median 0) | **0.99** | **0.464** | 52% | **90%** |
| 10-session RV | all | — (median 0) | 1.23 | 0.422 | 51% | 87% |

- **No direction.** The median's correlation with the close is 0.02 over the decade (t = 1.2).
  It is negative in every period from 2022 on. Sorted into fifths by its median, the highest fifth
  of sessions returned 0.17% and the lowest 0.27%. That agrees with the foundation-model studies
  under Sources.
- **Volatility, yes.** Its σ ranks the size of the coming day as well as the proxy does (0.46)
  and better than realised volatility alone (0.42).
- **Too narrow.** Its 90% range held 86% of closes, and its errors are 19% wider than its σ. A
  lever that reads Chronos-2's σ as given buys about a fifth too much.

So in this search the forecast sets **how much** (sizes, the budget's multiple, the day part's
level). It does not set **which way**: the levers that read the median (`forecast_tilt`,
`day_fraction_tilt`, `bank_z`) are measured below as checks, not expected to pay.

### 4. Bears deeper than 2022 do not reach the budgets: the regime exit is out first

A budget the history cannot test was tested on `tools/stress_paths.py`'s three bears deeper than
2022. Each ran with no report, since the stressed bars are not the days any report was made for:
- **deeper:** 2022 made half again as violent, −92%;
- **grind:** 2022 sliding on to −95% with each bar's own range unchanged;
- **fast:** the 2020 crash made −83.5% in a month.

The budget stage crossed the capitulation bet with a floor at each budget. The bets are reversal
lots of 10% × 2, 20% × 4 or 30% × 3. The floor is either 2.5× the cushion or a multiple set by the
forecast's 5% tail.

| Design | /session | History DD | deeper | grind | fast | Banking |
|---|---|---|---|---|---|---|
| reversal 10% × 2, no floor (Forecast Harvest) | 0.144% | 24.4% | 26.6% | 17.9% | 28.0% | 54% |
| reversal 20% × 4, no floor | 0.146% | 24.8% | 27.6% | 17.9% | 29.0% | 54% |
| reversal 30% × 3, no floor | 0.146% | 25.7% | 27.9% | 18.2% | 30.6% | 50% |
| 30% × 3, 40% floor from the forecast's tail | 0.144% | 25.2% | 22.5% | 20.5% | 26.3% | 53% |
| 10% × 2, 40% floor at 2.5× | 0.139% | 22.5% | 24.6% | 19.0% | 25.1% | 49% |

**No design falls more than 31% on any of them.** The regime exit sells the calm book an hour
into the first turbulent session, and from then on the only exposure is two to four reversal lots.
A deeper bear after that point costs those lots, not the book. So the drawdown-budget floors never
bind at 50–70%. At 40% they trim a few points off the deeper bears and cost 0.002–0.005% a
session. On these paths alone, all four budgets would choose the same book.

### 5. A fresh account is where the budget binds: the calm-session crash and the capitulation bet

**A full-history run understates the risk to an account started today.** Its lots are a fixed
0.8% of the *starting* $250,000. By the time the bears come, the account has grown many times
over (20× by 2024), so each lot is a sliver of it. A $250,000 account started now has lots that
are 0.8% of what it has.

So each design was also started fresh, with $250,000, at the worst moments (the `fresh` stage):
- **at the 2022 bear's peak** (2021-11-19), on the real path and on the deeper and grind paths;
- **at the 2020 crash's peak**, made fast;
- **on the eve of a calm-session crash**, and three months before it.

The crash is `tools/stress_paths.py`'s new `crash` shock: a 1987 on a 3× fund. 2024-12-18 is a
calm session. Its own bars are kept, with an extra fall spread over the day so it slides steadily
from the open to close 60% down. That is what the index's 20% circuit-breaker day would do to
TQQQ. The regime reads volatility at the close, so it cannot turn until the next session.

| Design | 2021 peak | … deeper | … grind | 2020 peak, fast | Crash eve | Crash, 3 months in | Worst | /session | Banking |
|---|---|---|---|---|---|---|---|---|---|
| Forecast Harvest (10% × 2, no floor) | 36.0% | 38.9% | 36.4% | 39.9% | **67.6%** | **66.8%** | 67.6% | 0.144% | 54% |
| + a buy floor at 2× the forecast's 5% quantile | 36.3% | 38.9% | 36.4% | 39.9% | 67.6% | 66.8% | 67.6% | 0.143% | 53% |
| 30% × 3, no floor | 76.6% | 84.4% | **89.3%** | 62.7% | 71.2% | 68.9% | 89.3% | 0.146% | 50% |
| 30% × 3, 40% floor from the forecast's tail | 58.3% | 51.1% | 65.1% | 50.7% | 59.8% | 60.5% | 65.1% | 0.144% | 53% |
| 30% × 3, 40% floor at 1/0.6 | 48.3% | 54.0% | 57.3% | 47.7% | 39.7% | 40.2% | 57.3% | 0.098% | 36% |
| **10% × 2, 40% floor at 1/0.6** | 24.9% | 28.7% | 23.4% | 27.4% | 39.7% | 40.2% | **40.2%** | 0.091% | 35% |

Drawdowns are measured from the start, and the return and banking columns are from the history.

- **The calm-session crash is Forecast Harvest's worst case: 67% from the start.** The calm grid
  buys every 0.2% pullback down a day the regime cannot see. That day is a Fed day, so the
  event-day boost makes each lot 2.5× the usual: the fresh account put about three quarters of its
  cash into 37 buys in the first 10% of the fall.
- **A buy floor from the forecast does not stop that.** No grid buy below the previous close less
  2× the morning report's 5% quantile, here −9.6%, did not help: the grid was already full above
  it. A floor near enough to matter would block every ordinary down day.
- **What holds is a cap on what the book may hold: the drawdown budget's floor at 1/0.6 of the
  cushion.** It is Black & Perold's multiple for a 60% gap, so a 60% day cannot take the book past
  its budget (40.2% at a 40% budget). It costs return in calm markets too, because it stops the
  buying in ordinary dips once the book is down.
- **Capitulation lots have no exit until their target.** At 30% × 3 they ride a grinding bear
  to 89% from a fresh start. A 40% floor still lets them reach 57–65%, because it stops new buys
  and never sells what is held. 10% × 2 rides the same bears to 36–40%. **On a fresh account the
  bigger capitulation bet is a risk the budget has to pay for, not a way to spend it.**

### 6. The four books: Forecast Harvest under a crash-proof floor at each budget

The budget stage's choice at every budget is the same book, Forecast Harvest with reversal lots of
10% × 2, under the floor at 1.6× the cushion over (1 − B) × the peak. That multiple survives a
62.5% day, a little past the crash, so each lands inside its budget. (Section 7 refines the 60%
book.)

| Profile | Floor | Worst fresh account | 2021 peak | … deeper | … grind | 2020, fast | Crash eve | Crash, 3 months in | /session | CAGR | History DD | Banking |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `daily-harvest-70-dd-forecast` | 70% at 1.6× | **66.5%** | 35.9% | 38.4% | 36.2% | 39.3% | 66.4% | 66.5% | **0.144%** | 43.4% | 24.4% | 54% |
| `daily-harvest-60-dd-forecast` | 60% at 1.6× | **59.2%** | 32.4% | 36.0% | 33.1% | 36.1% | 58.9% | 59.2% | **0.138%** | 41.6% | 23.5% | 48% |
| `daily-harvest-50-dd-forecast` | 50% at 1.6× | **49.3%** | 27.4% | 32.1% | 27.6% | 31.5% | 49.1% | 49.3% | **0.116%** | 33.7% | 22.1% | 41% |
| `daily-harvest-40-dd-forecast` | 40% at 1.6× | **39.4%** | 24.5% | 28.1% | 23.2% | 26.9% | 39.3% | 39.4% | **0.087%** | 24.5% | 21.3% | 33% |
| TQQQ held | | 95.0% | 81.7% | 92.2% | 95.0% | 83.5% | 80.9% | 81.2% | 0.118% | 34.6% | 81.7% | |

**This is where the budget finally buys return.** Each 10 points of budget lets the floor hold
more in calm markets:
- 40 → 50 buys 0.028% a session (9 points of CAGR);
- 50 → 60 buys 0.023% (8 points);
- 60 → 70 buys 0.005% (2 points).

Past about 65% the floor stops binding, and the 70% book is Forecast Harvest itself. Banking
falls with the budget: 54% of invested sessions at 70%, 33% at 40%. A tighter floor holds less,
so fewer lots reach their day level.

### 7. The 60% book, refined: the floor at 1.64× and day parts sold from +0.1% (Dec 1)

The owner then asked for the best configuration for the 60% book. The `refine` stage
(`--stage refine --budget 60`) changes the budget stage's 60% book one thing at a time, in three
rounds. Every design is measured on the history and in all six fresh accounts, so the forecast
levers are judged in their own fresh accounts here, not their parent's. Every run is scored to
2026-11-27, like the stages before it (the probe pins that end now that the warehouse gains a
session a day).

**Round 1, one change at a time:**

| Change to the 60% book | /session | CAGR | History DD | Banking | Worst fresh account |
|---|---|---|---|---|---|
| None (the budget stage's: floor 1.6×, day parts from +0.2%) | 0.138% | 41.6% | 23.5% | 48% | 59.2% |
| Floor 1.62× | 0.139% | 42.0% | 23.6% | 49% | 59.5% |
| Floor 1.64× | 0.141% | 42.3% | 23.5% | 49% | 59.7% |
| Day part 60% of a lot | 0.143% | 43.1% | 24.6% | 39% | 59.3% |
| Day part half a lot | 0.144% | 43.6% | 25.4% | 35% | 59.3% |
| Calm lots of 1.2% | 0.139% | 41.7% | 25.0% | 42% | 59.2% |
| Calm lots of 1.6% | 0.138% | 41.4% | 26.4% | 37% | 59.2% |
| Capitulation lots of 20% × 4 | 0.141% | 42.5% | 24.0% | 50% | **76.9%** (the 2021 peak, as a grind) |
| The forecast's day-fraction tilt | 0.141% | 42.4% | 24.2% | 40% | 59.2% |
| The forecast's volatility target | 0.139% | 41.7% | 25.0% | 39% | 59.2% |

**Round 2, what banks more under the floor:**

| Change to the 60% book | /session | CAGR | History DD | Banking | Worst fresh account |
|---|---|---|---|---|---|
| Day parts from +0.1% | 0.140% | 42.1% | 22.9% | 49.5% | 59.2% |
| **Floor 1.64×, day parts from +0.1%** | **0.142%** | **42.8%** | **23.0%** | **50.4%** | **59.7%** |
| Floor 1.64×, day part 60% of a lot | 0.146% | 44.5% | 24.6% | 43% | 59.7% |
| Calm lots of 0.6% | 0.134% | 40.2% | 22.2% | 52% | 59.3% |
| Floor 1.64×, calm lots of 0.6% | 0.136% | 40.8% | 22.0% | 51% | 59.7% |
| Day part 85% of a lot | 0.127% | 37.8% | 23.0% | 47% | 59.3% |
| Floor 1.64×, day part 85% | 0.129% | 38.3% | 23.0% | 48% | 59.7% |
| Day part 90% of a lot | 0.119% | 34.7% | 22.8% | 55% | 59.1% |

**Round 3, the choice's neighbours.** A neighbour is not a candidate. It would replace the choice
only by beating it by more than 0.002% a session inside 60%, at the same banking preference. None
does:

| Neighbour of the choice | /session | Against the choice | History DD | Banking | Worst fresh account |
|---|---|---|---|---|---|
| With a 70% day part | 0.145% | +0.0035% | 23.3% | 48% | 59.7% |
| At 1.6×, with a 70% day part | 0.143% | +0.0011% | 23.4% | 47% | 59.3% |
| Day parts from +0.05% | 0.142% | +0.0005% | 23.1% | 50.5% | 59.7% |
| The closing sale from minute 360 | 0.142% | 0.0000% | 23.2% | 50.5% | 59.7% |
| Day parts from +0.15% | 0.141% | −0.0007% | 23.2% | 49.7% | 59.7% |
| Floor 1.62× | 0.141% | −0.0009% | 23.0% | 49.9% | 59.5% |

- **The floor's multiple buys a little of everything, up to the crash.** Each 0.02 above 1.6 adds
  about 0.001% a session and half a point of banking, and costs about a quarter point of the
  crash's drawdown. 1.64 survives a 61% day and leaves 0.3 points of the budget in the
  calm-session crash; 1/0.6 = 1.67 crosses it (60.4%, section 5).
- **Day parts sold from +0.1% instead of +0.2% help on all three counts:** about +0.0013% a
  session at either multiple, a point more banking, half a point less history drawdown. A day
  part sold sooner hands its cash back to the grid for the next dip, which the floor otherwise
  rations. Going lower (+0.05%, two cents at $41) adds 0.0005%, which a fill model on minute bars
  cannot vouch for.
- **The day part's share is the dial between return and daily profit.** A smaller day part
  leaves more of each lot riding to +20%: up to 0.0055% a session more, mostly in strong years
  (2017, 2019, 2023). But banking falls from 48% to 35–39% of invested sessions, and the worst
  day deepens from −7.9% to −10.6% (60%) and −12.3% (half). A larger day part banks more and
  earns much less. The rule takes daily banking first where a book inside the budget offers it,
  and one does.
- **Lot size, the forecast's levers and the bigger capitulation bet buy nothing inside 60%.**
  Bigger lots reach the floor sooner and bank less; smaller ones bank more and earn less. The
  day-fraction tilt is a smaller average day part in disguise (Chronos-2 leans up most days), and
  volatility targeting is noise. 20% × 4 rides the 2021 peak's grind to 77%.

**The choice is the floor at 1.64× with day parts sold from +0.1%:**
- 0.142% a session (42.8% CAGR), 0.003% above the budget stage's 60% book;
- a history drawdown of 23.0%, half a point lower;
- worst fresh account 59.7%;
- 50.4% of invested sessions bank a profit. It is the only design inside 60% near the best
  return that banks on at least half its invested sessions.

**Robustness** (the `robust` stage, `--budget 60`):

| Test | /session | History DD | Banking |
|---|---|---|---|
| Chronos-2's reports (as deployed) | 0.142% | 23.0% | 50% |
| Synthetic reports, ρ −0.3 (wrong) | 0.142% | 23.2% | 50% |
| … ρ 0 (useless) | 0.142% | 23.2% | 50% |
| … ρ 0.3 | 0.141% | 23.3% | 50% |
| … ρ 0.6 | 0.143% | 22.7% | 51% |
| Under paper-ultimate's own drawdown throttle | 0.132% | 19.0% | 47% |

| $250,000 started at the close 43% below the high | Low | Max DD | After 1 year | After 2 years | To 2026-11-27 |
|---|---|---|---|---|---|
| 2018-12-17 | 0.99× | 27.1% | 1.89× | 4.52× | 16.79× |
| 2020-03-09 | 0.97× | 32.2% | 2.40× | 2.67× | 6.72× |
| 2022-02-18 | 0.84× | 32.8% | 0.88× | 2.01× | 2.72× |
| 2025-04-03 | 0.98× | 33.1% | 1.32× | 1.44× | 1.44× |

- **The report does not carry it.** With reports that are wrong, useless or good, the book earns
  0.141–0.143%, as Forecast Harvest found. The forecast moves the day level, not the outcome.
- **paper-ultimate's throttle** holds buys back from a 5% drawdown (to 10% of size at 20%), so
  that deployment would trade this book at 0.132% with a 19% drawdown and never approach the
  budget. Widening the throttle for this profile is the owner's call.
- **The two later starts' worst drawdowns are this autumn's.** The 2022 and 2025 starts fell 33%
  from their peaks (June and October 2026) to 2026-11-05. The two earlier starts' worst was
  2021–2023.

The 40%, 50% and 70% books keep the budget stage's design (section 6). The 60% refinement was
measured at 60% only.

## Data that would improve it

| Data | What it would settle |
|---|---|
| **FOMC and earnings calendars past July 2026** (the lists in `engine/data/`, which this study could not read) | Event-day lots are sized 2.5× (FOMC) and 1.5× (earnings). After July the books treat those days as ordinary, live and in the backtest. |
| **TQQQ quotes or trades below a minute** (bid/ask, or a tick tape, for a few months) | Whether a day part's limit at +0.1% fills when a minute bar's high only touches it, and how far the slippage model is from the real spread. The 60% book leans on this more than the others. |
| **QQQ or NDX minute bars before 2016** (2008–2015, to build a 3× fund through 2008 and 2011) | More bears for the fresh accounts. One 2022 decides too much of every number here. |
| **Intraday data for a real crash day** (2020-03-16, or 1987's S&P futures) | Replace the synthetic crash's steady slide with a real day's shape: how much the grid buys before the floor stops it, and what the next session's regime exit sells at. The floor's bound depends on the day's size, not its shape. |
| **QQQ options implied volatility and skew history** | A floor multiple set by the tail the market prices that day, instead of a fixed 60% crash. Chronos-2's σ runs too narrow to set it, and VXN alone has no skew. |

## Caveats

- **The best of 633 backtests is flattered** (Bailey & López de Prado). The rule treats runs
  within 0.002% a session as a tie for that reason. The 60% refinement beat its parent by
  0.003%, close to that line. Its neighbours land within 0.0035% of it, so it is a plateau, not
  a peak.
- **One history, with one 2022.** The fresh accounts and the stress paths widen it, but they are
  this study's constructions: the bears deeper than 2022, and the crash.
- **The crash is synthetic and its size is a choice.** It is a 60% fall spread steadily through a
  calm session (2024-12-18). Each floor survives a given one-session fall, and a deeper day
  breaches the budget:

  | Floor | One-session fall it survives |
  |---|---|
  | 1.6× (the 40%, 50% and 70% books) | 62.5% |
  | 1.64× (the 60% book) | 61% |

  For scale, 1987's −20.5% on the S&P 500 is about −61.5% on a 3× fund. The bound holds for
  any shape of the day, a gap or a slide. What matters is the total fall from a buy before the
  next session's regime exit sells it.
- **A spent budget is a stop.** After a crash takes a book to its floor, the floor leaves almost
  no room to buy: the book holds its cash, neither losing nor recovering (the fresh accounts end
  at 0.41–0.54× the start). It trades again only after an operator resumes with
  `reset_drawdown_baseline`, which starts a new budget from there.
- **The budget is measured from the deployment's own peak.** A profile switched in on a ledger
  already in a drawdown starts with less room.
- **Fixed-dollar lots.** Lots are 0.8% of the starting capital. On the full history they are a
  sliver of the grown account, so its drawdown understates a fresh account's; the fresh accounts
  are the measure.
- **Chronos-2 may have seen these years.** Its pretraining corpus may include them, so the
  backfilled reports are in-sample. They are built from adjusted Yahoo data, with no pre-market
  snapshot. The synthetic-report test is the guard: the books do not need the report to be
  right.
- **Fills.** Dynamic slippage on minute bars, with limit sales filled when the bar's high
  reaches the level. A day part sold at +0.1% (4 cents at $41) leans on that assumption more
  than one sold at +0.2%, and whole-cent prices are not modelled. No yield on idle cash, which
  would add to every book (the slow-day finding).
- **The event calendars end in July 2026.** The FOMC and earnings lists that size event-day lots
  stop then (`engine/data/`, which this study could not read). Later event days are sized as
  ordinary ones.
- **paper-ultimate's own throttle stays.** On that deployment the 60% book would trade at
  0.132% a session with a 19% drawdown, and never approach its budget. Widening the throttle is
  the owner's call.
- **Cash only.** Margin was not modelled. FINRA sets a 3× fund's maintenance margin at 75%
  (Regulatory Notice 09-53), which caps leverage near 1.33× and forces sales the no-loss policy
  forbids.

## Sources

### Online

- Grossman & Zhou, [*Optimal investment strategies for controlling drawdowns*](https://doi.org/10.1111/j.1467-9965.1993.tb00044.x), Mathematical Finance 3(3), 1993. Under a drawdown constraint, the optimal policy holds risk in proportion to the surplus over a floor that rises with the peak. This is `dd_budget`.
- Black & Perold, [*Theory of constant proportion portfolio insurance*](https://doi.org/10.1016/0165-1889(92)90043-E), Journal of Economic Dynamics and Control 16, 1992. Exposure is a multiple of the cushion, and the multiple is the inverse of the worst move the cushion must absorb. This is `dd_tail_k`.
- Busseti, Ryu & Boyd, [*Risk-Constrained Kelly Gambling*](https://arxiv.org/abs/1603.06183), 2016. Growth-optimal sizing under a drawdown-probability constraint is a fractional Kelly bet.
- Moreira & Muir, [*Volatility-Managed Portfolios*](https://doi.org/10.1111/jofi.12513), Journal of Finance 72(4), 2017: holding less when volatility is high raises the Sharpe ratio. Cederburg, O'Doherty, Wang & Yan, [*On the performance of volatility-managed portfolios*](https://doi.org/10.1016/j.jfineco.2020.04.015), Journal of Financial Economics 138(1), 2020, find the gain fragile out of sample. Both are why `core_vol_target` is measured, not assumed.
- Gayed & Bilello, [*Leverage for the Long Run*](https://docs.cmtassociation.org/dow-award/2016-gayed-bilello.pdf), 2016 (Dow Award): leveraged index exposure held only in calm, trending markets beats holding it.
- Cheng & Madhavan, [*The Dynamics of Leveraged and Inverse Exchange-Traded Funds*](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1393995), 2009, and Avellaneda & Zhang, [*Path-dependence of leveraged ETF returns*](https://doi.org/10.1137/090760805), SIAM Journal on Financial Mathematics 1, 2010: a daily-reset fund decays in proportion to variance. That is why turbulent spells cost a held 3× fund, and why the core sits them out.
- Baltussen, Da, Lammers & Martens, [*Hedging demand and market intraday momentum*](https://doi.org/10.1016/j.jfineco.2021.04.029), Journal of Financial Economics 142(1), 2021: leveraged-ETF rebalancing and option hedging push the last half hour the way the day went, more on down days. Gao, Han, Li & Zhou, [*Market intraday momentum*](https://doi.org/10.1016/j.jfineco.2018.05.009), Journal of Financial Economics 129(2), 2018. Together they are why day parts are sold before the close (minute 375) rather than carried.
- Lou, Polk & Skouras, [*A tug of war: Overnight versus intraday expected returns*](https://doi.org/10.1016/j.jfineco.2019.03.011), Journal of Financial Economics 134(1), 2019. Much of the equity premium is earned overnight, which a book that banks by day gives up; the swing parts and the core keep some of it.
- Taranto & Khan, [*Application of Bi-Directional Grid Constrained Stochastic Processes to Algorithmic Trading*](https://doi.org/10.3844/jmssp.2021.22.29), Journal of Mathematics and Statistics 17(1), 2021, on the grid trading problem: fast profits and sudden ruin. Chen, Chen & Jang, [*Dynamic Grid Trading Strategy: From Zero Expectation to Market Outperformance*](https://arxiv.org/abs/2506.11921), 2025: a fixed grid on a driftless random walk has zero expectation. A grid's edge is the trend it holds, which is the frontier's finding below.
- Ansari et al., [*Chronos-2: From Univariate to Universal Forecasting*](https://arxiv.org/abs/2510.15821), 2025: the model the forecast service runs.
- [*Pretrained Time-Series Foundation Models for Financial Return Forecasting*](https://arxiv.org/abs/2606.27100), 2026: these models are practical starting points but do not reliably give statistically robust alpha. Rahimikia, Ni & Wang, [*Re(Visiting) Time Series Foundation Models in Finance*](https://arxiv.org/abs/2511.18578), 2025: out-of-sample R² below zero and directional accuracy near 51%. [*Do Time-Series Foundation Models Forecast Index-Futures Returns?*](https://arxiv.org/abs/2611.12141), 2026, is a preregistered evaluation of the same question. The backfill below agrees with them.
- Corsi, [*A Simple Approximate Long-Memory Model of Realized Volatility*](https://doi.org/10.1093/jjfinec/nbp001), Journal of Financial Econometrics 7(2), 2009 (HAR-RV). With implied volatility, it is the benchmark a volatility forecast has to beat. The causal proxy (VXN with realised volatility) is that kind of forecast.
- Bailey & López de Prado, [*The Deflated Sharpe Ratio*](https://doi.org/10.3905/jpm.2014.40.5.094), Journal of Portfolio Management 40(5), 2014: picking the best of many backtests overstates it. The caveats and the robustness stage are for that.

### Local

- `docs/research/forecast-harvest.md`: the base book, its rule, the synthetic-report ruler and the entry tests. It found the report changes the book by under 0.002% a session.
- `docs/research/ultimate-algorithm.md` and `docs/research/daily-ultimate.md` (and `CHANGELOG.md`): the NATR regime and its exit as the drawdown control, and fixed-dollar lots.
- `research/strategies/natr_regime.py`: the causal (lag-1) regime the core is timed by.
- `research/risk_overlay/proxy.py` and `tools/build_proxy_reports.py`: the causal proxy reports.
- `research/forecast_generator/`: the production Chronos-2 path, run for every past session by `tools/backfill_chronos_reports.py`.
- `tools/stress_paths.py`: the three bears deeper than 2022.
- The slow-day finding (Nov 27): idle cash is most of what a regime book holds on volatile days, and a yield on it was the only slow-day lever that paid.

## Reproducing it

```bash
export VAI_WAREHOUSE_DIR=<main>/warehouse VAI_EXTERNAL_DIR=<main>/data/external
python tools/build_proxy_reports.py --symbol TQQQ --out OUT/proxy
# Chronos-2 for every past session, in the forecast image (its docstring has the docker lines):
python tools/backfill_chronos_reports.py fetch OUT/chronos
python tools/backfill_chronos_reports.py run   OUT/chronos --part i/n
python tools/probe_daily_harvest.py --stage frontier --out OUT/runs --proxy OUT/proxy --jobs 28
python tools/probe_daily_harvest.py --stage core     --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --jobs 28
python tools/probe_daily_harvest.py --stage budget   --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --jobs 28
python tools/probe_daily_harvest.py --stage fresh    --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --jobs 28
python tools/probe_daily_harvest.py --stage forecast --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --jobs 28
python tools/probe_daily_harvest.py --stage refine   --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --budget 60 --jobs 48
python tools/probe_daily_harvest.py --stage robust   --out OUT/runs --proxy OUT/proxy --chronos OUT/chronos --budget 60 --jobs 48
python tools/probe_daily_harvest.py --report OUT/runs
```

Every run is scored to 2026-11-27 (`END` in the probe), whatever the warehouse holds by then.

633 runs took 82 CPU-hours: the budget stage 35, the frontier 15, the refine stage 12.5, and the
rest under 7 each. On the 64-thread server that is about 2–3 hours of wall clock, plus about 3.5
hours for the Chronos-2 backfill in the forecast image.
