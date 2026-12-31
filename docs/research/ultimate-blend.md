# Ultimate-Blend: which algorithm holds up when the last decade is not the only test?

2026-12-23 · Measured · `ultimate_blend` (`research/strategies/ultimate_blend_sizing.py`),
`tools/probe_ultimate_blend.py`, `tools/screen_daily_exposure.py`, `config/ultimate_blend_tqqq.yaml`

## The ask

"Run as many simulations needed to find the best trading algorithm available." The bar set before
any candidate was built: better than every book a deployment may run, on **fresh accounts opened in
every year from 1999 to 2021**, not on 2017-2026, where all of them were chosen.

## Answer

`ultimate_blend`, a new strategy. Once a session, an hour in, it moves to one number:

```
target = min(1, votes + calm) x gate
```

| Part | What it is | Where it came from |
|---|---|---|
| `votes` | Ultimate-RSP's PLUS_DM and ADOSC votes: in after weak advances and distribution | [Ultimate-RSP](ultimate-rsp.md), unchanged |
| `calm` | 1 minus the percentile rank of the fund's NATR in its own recent history | New: a rank instead of a calm/turbulent switch |
| `gate` | Full exposure near the one-year high, none deep below it, averaged over three slopes | [Ultimate-URSP](ultimate-ursp.md), averaged |

The same protocol for every book: 23 accounts of $250,000, one opened each January from 1999 to
2021, held six years and scored over the last five; causal intrabar fills, dynamic slippage, no
cash yield. TQQQ is simulated before 2016 (STQQQ) and real after.

| Book | Median CAGR | 1-in-10 bad window | Median max DD | Worst max DD | Median Sharpe |
|---|---:|---:|---:|---:|---:|
| **`ultimate_blend`** | **30.8%** | **8.3%** | 34.8% | 43.5% | **0.87** |
| `ultimate_blend`, scale 0.75 | 27.1% | 7.0% | 33.0% | 39.3% | 0.91 |
| `ultimate_blend`, scale 0.5 | 18.3% | 5.0% | 24.2% | 31.9% | 0.85 |
| `ultimate_ursp` on TQQQ | 16.2% | 4.8% | 29.7% | 35.5% | 0.71 |
| Daily Ultimate Reserve | 12.0% | 2.2% | 22.0% | 38.7% | 0.66 |
| Daily Ultimate | 16.5% | -3.2% | 41.5% | 71.2% | 0.63 |
| Forecast Harvest | 15.2% | 3.8% | 35.3% | 46.5% | 0.59 |
| Daily Harvest 60 (paper-ultimate's, outside its forecast window) | 12.6% | 3.9% | 32.1% | 39.9% | 0.55 |
| Champion grid | 9.6% | -19.4% | 49.0% | 99.9% | 0.47 |

One account held from 2000 to 2026 makes 23.4% a year with a 43.5% drawdown. Buying and holding the
same fund lost 99.97% of its value by 2002.

**What it costs.**

- **On 2017-2026 it is not the best book.** There Daily Harvest 60 makes 42% a year at a 23%
  drawdown and Daily Ultimate 48% at 30%; the blend makes 35% at 42%. The next section says why
  those two numbers should not be expected again.
- **Its drawdowns are deep**: 42-44% at scale 1. Scale 0.75 gives up about 3 points of return for 4
  of drawdown, scale 0.5 about 9 for 12.
- **A crash on a calm day hurts it most.** It is nearly fully invested when the market is calm, so
  a one-session 60% fall in TQQQ costs it 65% (scale 0.5: 37%), against 46% for Daily Harvest 60. Nothing in this
  repository sells below cost on price alone, so nothing here avoids it.

## Why the live books' record overstates them

They call the market calm when NATR(14) is under its 100-session median. Both numbers sit on a peak
of the window they were chosen on. Moving only the lookback, on 2017-2026:

| Lookback (sessions) | 60 | 80 | 90 | **100** | 110 | 120 | 150 | 200 | 250 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Daily Harvest 60, CAGR | 29.9 | 35.7 | 32.5 | **42.1** | 37.5 | 30.4 | 24.7 | 24.0 | 19.8 |
| Daily Ultimate, CAGR | 40.3 | 42.1 | 37.5 | **47.9** | 42.7 | 33.6 | 31.9 | 27.2 | 22.4 |
| Reserve, CAGR | 21.1 | 24.0 | 23.8 | **30.0** | 25.0 | 19.3 | 14.5 | 10.7 | 8.5 |
| `ultimate_blend`, CAGR | 35.8 | 35.3 | 35.3 | 36.1 | 35.9 | 35.5 | 32.9 | 32.7 | 33.2 |

Daily Harvest 60's drawdown moves with it: 23% at 100, 39% at 90. Two more checks:

- **A voted regime takes the luck out, and most of the edge.** With the same grids on a regime
  averaged over 21 settings, Daily Harvest 60 makes 22% a year on its own window instead of 42%, and
  its median Sharpe over the 23 windows is 0.43.
- **The synthetic years are a fair test of a grid.** STQQQ's minutes before 2016 are drawn, not
  recorded. Redrawing 2016-2026's minutes the same way leaves every book where it was (Daily Harvest
  60: 42.3 to 43.4% against 42.1% on the real minutes). These books' edge is in daily timing, not in
  the minutes, and that timing did not work before 2016.

## Results

**Neighbouring settings** (one account, 1999-2026; the blend itself: 23.4%, 43.5%, Calmar 0.54). Of
20 settings moved one at a time, 16 stay between 21.8 and 25.2% a year. The four that do not: no gate
(the account falls 99.85%), a gate that shuts sooner, a two-year bear window, and trading at the
session's first minute.

| Setting | CAGR | Max DD | Setting | CAGR | Max DD |
|---|---:|---:|---|---:|---:|
| Band 0.05 / 0.2 / 0.3 | 23.6 / 23.5 / 21.9 | 44 / 44 / 44 | Gate 0.2/0.5 / 0.4/0.7 | 20.1 / 25.2 | 49 / 53 |
| Minute 0 / 180 / 380 | 19.4 / 23.4 / 22.7 | 46 / 43 / 44 | Bear window 125 / 500 | 22.9 / 17.3 | 64 / 42 |
| Calm lookback 60 / 250 / 500 | 23.2 / 22.7 / 21.8 | 47 / 44 / 43 | PLUS_DM / ADOSC votes only | 22.6 / 22.4 | 44 / 46 |

**Other funds, nothing retuned.** The blend has the best return on all eight funds in the warehouse:
QQQ 19.4% (max DD 22%), SPY 15.1% (19%), RSP 13.5% (13%), SOXL 42.2% (60%), IWM 6.5% (36%), EEM 8.9%
(27%), XBI 7.0% (60%), simulated URSP from 2003 14.7% (42%).

**RSP.** Against RSP's own books, one account from 2016 (scored from 2017) and six fresh ones opened
2016-2021:

| Book | CAGR | Max DD | Sharpe | Fresh accounts, CAGR | Fresh, max DD |
|---|---:|---:|---:|---:|---:|
| `ultimate_blend` | 13.5% | 13.1% | 1.08 | 10.6 to 16.9% | 12 to 13% |
| `ultimate_blend`, scale 0.75 | 12.1% | 12.2% | 1.10 | 9.4 to 15.0% | 11 to 12% |
| `ultimate_rsp` | 9.8% | 11.9% | 1.01 | 8.6 to 11.7% | 11 to 12% |
| `hf_entry_gated`, the RSP live profile | 8.9% | 20.8% | 0.79 | 6.8 to 13.4% | 21 to 29% |
| Holding RSP | 11.4% | 40.0% | | | |

The blend beats the live profile on return and drawdown in all six. The profile's own evidence says
15.0% at 23.1%: a level-fill, zero-cost screen. The trade is that the profile never sells below cost,
and the blend's cuts may. Against `ultimate_rsp` its Sharpe is about the same: there it earns more by
holding more, not by timing RSP better.

**Is the timing skill?** Each signal was run against 400 shifted copies of itself, the gate kept
real, in a close-only form on simulated 3x funds of eight indices (20 fund-windows from 1985). The
combined signal beats its copies at a mean rank of 0.69 on Sharpe and 0.72 on Calmar, ahead of the
median copy in 15 of 20. That is a real edge and a modest one. The gate has none on Sharpe (0.44): it
is insurance against 2000 and 2008, and it costs return in other years. Against simply holding the
same simulated fund, the rule cut the drawdown in all 20 windows and had the better Sharpe in 9.

**Costs.** The book turns over about six times a year. At 20 bps a side it makes 22.3% instead of
23.4%. Interest on idle cash adds 0.6 points, against 1.2 for Daily Harvest 60, which holds more of it.

**Selection.** 229 daily-exposure configurations are in the screen this one came from. Its deflated
Sharpe against them is 0.999, which flatters it: they are near copies of each other, so luck had less
room than the count suggests. Picking the best of them on half the history would have been a mistake
(PBO 0.56). The blend's own out-of-sample rank has a median of 0.96 and a tenth percentile of 0.76
over 12,870 splits: it was chosen for being an average, not for being first.

**The whole library.** 2,797 configurations were tried on the same accounts and 1,955 could be
measured: every sizing strategy and exposure book that runs here, and 57 buy rules crossed with 16 sell
rules, on two grids. A first round of three
hard windows (accounts opened in 1999, 2006 and 2016) kept 728: whatever came within 0.15 of the blend's
Sharpe, or ran out of time. The second gave those all 23 windows and stopped each one once it could no
longer win. The
rule was fixed before either round: beat the blend on median Sharpe **and** on the one-in-ten bad
window. Two did, both Ultimate-URSP's buying with another way of selling. The race's own bars were
since rescaled by a dividend, so these are reruns on one saved copy of the bars, the blend's included:

| Book | Median Sharpe | 1-in-10 bad window | Median CAGR | Median max DD | Worst max DD | Median Calmar |
|---|---:|---:|---:|---:|---:|---:|
| `ultimate_blend` | 0.875 | 8.3% | 30.5% | 36.9% | 43.5% | 0.79 |
| `ultimate_ursp` x `signal_take_profit` | 0.905 | 12.2% | 30.4% | 40.3% | 60.5% | 0.55 |
| `ultimate_ursp` x `regime_exit_partial` | 0.894 | 11.5% | 30.3% | 43.7% | 58.4% | 0.61 |

They are not flukes of one setting. A second rule, fixed after the race and before this ran, asked
whether each one's neighbours (one setting moved at a time) beat the blend's neighbours on the same
two numbers. They do: 0.902 and 11.8% for the first, 0.883 and 11.4% for the second, 0.879 and 6.9%
for the blend. On ten rescaled copies of the fund ([caveats](#caveats)) the first keeps its lead on
Sharpe in all ten and the second in nine. Over 23 windows the first has the better Sharpe in 17 and the second in 15, mostly
accounts opened from 1999 to 2010.

**The blend stays the pick, for the drawdown.** Neither rule looked at it, and the
[brief](README.md#the-brief) asks for return against the drawdown taken. This reading was made after
seeing the results, so it is a judgement and not a test passed:

- **At the same worst drawdown they earn less.** From 1999 to 2026 the blend makes 23.3% a year at
  43.5%. Held at the 63% and 67% of an account that keep their worst fall to that, the other two make
  16.3% and 18.5%.
- **The damage is two episodes.** Both were still fully invested on Christmas Eve 2018, 58% down; the
  blend was about a quarter invested through that December and lost 37%. The first also held about a
  quarter of its account through the autumn of 2008, having never sold below cost, and ended 60% down;
  the blend was in cash by then, 42% down at its worst.
- **No setting fixes it.** None of their 49 neighbours has a median Calmar as good as the blend's or a
  worst drawdown as shallow.
- **They are particular to TQQQ.** On the eight other funds the blend has the better Sharpe on seven.
  On RSP their drawdowns are 38% and 33% against its 13%, on simulated URSP 81% and 64% against 42%.
- **A slow decline hurts the first badly:** 15% a year at a 72% drawdown in the grinding stress path,
  the blend 30% at 42%.

What speaks for them: over the whole history they have the better Sharpe (0.82 and 0.83 against 0.75),
and the first never realised a loss in 27 years, which the blend does on 2.4% of days. An owner who
can sit through a 60% fall could reasonably choose it.

**A rerun changes the winners, not the pick.** The same finalists as [browser runs](#reproducing-it), on
the wholly simulated fund and without trading costs: neither winner beats the blend there, and three
other pairs do.

| Pair | Sharpe, 1-in-10 bad window: study | The same, browser | Worst drawdown, browser |
|---|---:|---:|---:|
| `ultimate_blend` | 0.87, 8.3% | 0.91, 8.5% | 47.7% |
| `ultimate_ursp` x `signal_take_profit` | **0.90, 12.2%** | 0.83, 10.6% | 60.7% |
| `ultimate_ursp` x `regime_exit_partial` | **0.89, 11.5%** | 0.88, 11.9% | 59.5% |
| `ultimate_ursp` x `daily_ultimate_exit` | 0.79, 15.1% | **0.92, 16.5%** | 57.1% |
| `daily_ultimate` x `ursp_rebalance` | 0.79, 10.3% | **0.92, 13.2%** | 37.4% |
| `rk115_ema_pullback` x `regime_exit` | 0.89, 7.7% | **0.94, 12.0%** | 63.2% |

No pair beats the blend in both, so what separates the leaders is smaller than what the setting moves.
Between the simulated and the real fund over the same five years (seven windows from 2016), the
blend's yearly return moves by 2.5 points on average and the first winner's by 6.7. Of the three,
`daily_ultimate` x `ursp_rebalance` is the lead worth keeping: its drawdown is shallower than the
blend's in all 23 windows, for about 9 points less return, and trading costs take its Sharpe lead away.

What could not be measured: twenty of the 77 buy rules and one of the 17 sell rules. Twelve machine-learning rules each take a model of
one fund and there is none for TQQQ here, `ml_tft` and `tft_take_profit` have no trained model either, and seven signals read
outside series the warehouse does not hold. Six pairs of `bayesian_dual_scale` with a
retargeting sell are refused by design, since those sells replace the target it estimates.

**No third signal earned a place.** Seventeen were tried beside the two (VIX level, term structure
and skew, credit and high-yield spreads, financial conditions, policy uncertainty, news sentiment,
yields, the dollar, gold, semiconductors' and small caps' relative strength, the turn of the month, a
two-day dip, momentum), each turned the way its reasoning says beforehand. One was to be accepted if it
beat 95% of its own shifted copies in both eras and improved the whole. None did. Several
(tightening credit, small caps leading, falling gold) passed in one era alone, which is what a search
without that rule would have reported.

## What it builds on

- [Ultimate-RSP](ultimate-rsp.md)'s votes and its once-a-session book, and
  [Ultimate-URSP](ultimate-ursp.md)'s graded gate.
- "Regime on volatility's size, never its direction" ([README](README.md#what-has-been-learned)):
  kept, as a rank. The two signals are in the market at different times: books on each alone
  correlate about 0.4.

## Caveats

- **Expect less than the table.** A block bootstrap of its own daily returns puts ten-year results
  between 6% and 48% a year, with a median worst drawdown of 50%.
- **Sixteen of the 27 years are a simulated fund.** Its daily prices follow QQQ's real ones, with
  costs calibrated on 2016-2026.
- **The windows overlap**, so 23 is not 23 independent tests. 2000-2002 and 2008 are two bears.
- **In a long bull market it does not beat holding.** On NDX 1987-1999, in close-only form and at 3x,
  it made 23% a year at a 52% drawdown against 41% at 85%, a lower Sharpe (0.69 against 0.85).
- **The bars move under a study.** The nightly refresh rescales a fund's whole history when it pays a
  dividend, as TQQQ did on 2026-12-23 (x0.996, rounded to a tenth of a cent). Books that trade on
  thresholds then trade slightly differently: over ten made-up rescales one window's CAGR moved by up
  to 1.9 points, a book's median Sharpe by up to 0.025. Smaller gaps than that are noise. The
  probe now saves its bars with its results. Only the library race's tables come from saved bars; the
  others predate the rescale, which is why the blend reads 30.8% in one and 30.5% in the other.
- **The browser's figures differ a little.** [Run History](#reproducing-it)'s copy of the study has no
  trading costs, starts with $100,000 and uses the simulated fund to 2026: 24.5% a year at a 47.7%
  drawdown for the blend over the whole history. Free trading flatters the books that trade most: the
  champion grid's median gains 4 points and Aggressive Forecast Harvest's 3. Compare books by this page.
- **Drawdowns here are at daily closes; the browser's are minute by minute.** On the same prices the
  blend's worst fall in 2011-2015 is 34.7% at the close and 43.3% during August 24, 2015, whose low is
  real and whose minutes are simulated.
  Its median over the 23 windows is 36.9% here and 43.3% there.
- **Selling below cost.** Every cut is a signal exit and may realise a loss, as `ultimate_rsp`'s do.

## Open

- **A paper trial.** Nothing trades it. It needs an image with this strategy, then a profile in
  `config/live_profiles/` and the owner's switch.
- **A mix with the grids.** Three quarters blend and one quarter Daily Ultimate Reserve had the best
  median Sharpe of any mix (0.96, worst drawdown 38%). It needs two books in one account.

## Reproducing it

```bash
.venv/bin/python tools/probe_ultimate_blend.py --stage windows full neighbours lookback voted \
    synthetic stress funds rsp --out output/ultimate_blend --jobs 50
# the whole library, then the winners' neighbours and the rescaled copies (about 12,000 runs, a day)
.venv/bin/python tools/probe_ultimate_blend.py --stage library finalists nearby rescaled \
    --out output/ultimate_blend --jobs 50
.venv/bin/python tools/probe_ultimate_blend.py --stage report --out output/ultimate_blend
# the daily screen, the selection statistics, the shifted copies and the third signals (about a minute)
.venv/bin/python tools/screen_daily_exposure.py --stage screen selection skill third
```

To see it on the backtest page, queue it on the server; the runs are named "blend study | ...", and one
window ("STQQQ 2007-2011") ranks the algorithms on it:

```bash
.venv/bin/python tools/queue_ultimate_blend.py                  # the books and the race's finalists
.venv/bin/python tools/queue_ultimate_blend.py --round library  # everything else that can be measured
```

The bars are the warehouse's to 2026-12-22, and to 2026-12-23 for the library race's reruns. The first
command is about 1,100 runs.
