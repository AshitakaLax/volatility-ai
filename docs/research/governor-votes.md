# Governor votes: do EPU and the bond variance premium improve the risk governor's pause?

2026-12-05 · Measured · `tools/probe_governor_votes.py`, `research/strategies/market_state_signals.py`

## The ask

The market-state study ([market-state-signals.md](market-state-signals.md)) left two signals
worth a study: **D39**, a pause on new buys while daily economic policy uncertainty (EPU)
spikes, which lifted the TQQQ Daily Ultimate book's Calmar from 1.61 to 1.90 ahead of 19 of
20 time-shifted nulls; and **D45**, a bond variance-risk-premium proxy, the only screen
judged decisive, whose pre-registered engine lever (a wider buy step) barely acted. The
owner asked for the follow-up study. The question: as pauses, alone or as votes beside the
risk governor's five ([risk-governor.md](risk-governor.md)), do they improve the books the
governor guards, robustly enough to change a configuration? The bar: a better Calmar and
2022 than the incumbent governor (A1) without costing more than a point of CAGR, in the
walk-forward split, ranked high against a null that moves only the new votes, and no worse
under the stress paths and higher slippage.

## Pre-registration

Written before any run of this study; `tools/probe_governor_votes.py`'s docstring holds the
same definitions.

**Books.** `plain`: `config/daily_ultimate_tqqq.yaml`, the paper trial's book. `reserve`: the
Daily Ultimate reserve (`tools/probe_daily_reserve.CHOSEN`), the book the governor was
measured on. `rsp`: the plain design scaled to RSP's volatility. Measured as every Daily
Ultimate run here: real engine, causal intrabar fills, dynamic slippage, no cash yield,
warehouse minute bars from 2016-01-04, scored from 2017-01-03.

**Arms.** A paused session's calm grid buys nothing (`caution_by_date`); nothing is sold.

| Arm | Pause when |
|---|---|
| A0 | never (no governor) |
| A1 | 4 of the governor's 5 core votes (the measured incumbent) |
| A2 | D39: EPU's 5-session EMA above its trailing 90th percentile |
| A3 | D45 as a pause: the bond VRP proxy above its trailing 85th percentile |
| A4 | D39 or D45 |
| A5 | A1 or D39 |
| A6 | A1 or D45 |
| A7 | 4 of 7 votes: the core five, D39, D45 |
| A8 | 3 of the same 7 |
| A9 | 4 of the wide set: the 7, D40 (OFR funding stress), D11 (sector dispersion), and any round-2b candidate that passes the market-state study's bar (TQQQ ΔCalmar above zero with a null rank of 0.85 or better) |

**A9's extra votes, fixed before the arms ran**: the round-2b candidates' engine forms
(market-state study) put two over the bar on their primary forms: D30 (TQQQ ΔCalmar +0.059,
null rank 0.90; its vote is its pause half, BEX uncertainty above its 80th percentile) and D44
(+0.046, null rank 1.00; the heavy-shorting up-day flag). D29 (-0.033), D36 (-0.078), D40's
published spread (+0.007, 0.60) and D46 on point-in-time NFCI (no effect) did not pass.

**Selection.** On the plain book, the arm among A2-A9 with the highest 2017-2021 Calmar whose
2017-2021 CAGR is within one point of A1's; its 2022-on result is the walk-forward test. The
same rule is reported for the reserve.

**Stages.** `arms` (30 runs: 10 arms x 3 books); `null` (200: A2, A3, A5, A6, A7 on plain and
reserve, with the new votes moved round their calendar by 20 random offsets of at least a
year, the core votes left in place); `stress` (A0, A1, A2, A3 and the selected arm on plain
and reserve under `tools/stress_paths.py`'s four scenarios and an account opened at the 2021
top); `slip` (the same arms with slippage x4).

**What would change a configuration.** An arm that beats A1 on Calmar and on 2022 in both
books, holds in 2022 on after being chosen on 2017-2021, ranks at 0.9 or better against its
null, and is no worse than A1 in every stress scenario and at x4 slippage. Anything less
stays a research result.

## Answer

**No arm clears the pre-registered bar, and the rule chosen in advance failed out of
sample.** Nothing here should change a configuration yet.

| What | Result |
|---|---|
| The rule's pick | A4 (EPU or bond VRP) on the plain book, A3 (bond VRP) on the reserve: chosen on 2017-2021, where the bond VRP pause rarely fires, then cost about 10 points of CAGR from 2022 (plain 17.5% against the governor's 28.4%; reserve 13.6% against 20.8%) |
| D39, EPU alone (A2) | plain book Calmar 1.902 against the governor's 1.617 (null rank 0.80), but on the reserve 1.344 against 1.523: it does not replace the governor |
| D45 as a pause (A3) | worse than no governor on both books (plain 1.428, reserve 1.332): the decisive screen does not carry into the book in either form tried |
| Governor or EPU (A5) | plain 1.881 (+0.264 over the governor), reserve 1.534 (+0.011); better than the governor in every stress path but `twice` and at x4 slippage on both books; null rank 0.80 and 0.70 |
| The wide vote (A9, 4 of 11) | plain 2.080, the best of all, with 2022 at -3.2% and 2022-on CAGR 29.5%; best Calmar in four of five stress paths and at x4 slippage; but 2.6 points less CAGR in 2017-2021 (so the rule could not pick it), slightly worse than the governor on the reserve (1.503); its null, run after the fact with all six non-core votes moved, ranks it 0.90 on both books |
| RSP | no arm moves it (the governor 0.267, A5 0.266, A9 0.246) |

What the study shows:

- **The governor itself does nothing for the plain Daily Ultimate book** (A1 1.617 against no
  governor's 1.613), as the risk-governor study found; it helps the reserve (1.523 against
  1.331).
- **EPU is the vote that carries the plain book's gain**, and it adds almost nothing to the
  reserve, whose governor already pauses in the same stretches.
- **The bond variance premium hurts as a pause.** It fires mostly from 2022 on (rate
  volatility) and pauses through the recovery; its strong screen reads its information as
  cash on the asset, which the grid book does not reproduce.
- **The promising arms (A5, A9) were not the rule's selection**, A5's null stops at 0.80 and
  A9's 0.90 comes from a null run after the fact. They are worth one more pre-registered test, on data the selection never saw: the
  2008 and 2011 bears, which STQQQ (the simulated TQQQ back to 1999) now makes possible.


## Results

The selection rule picked **A4** on the plain book and **A3** on the
reserve. Null rank: the share of 20 copies, with the new votes moved in time and the core
votes in place, whose Calmar the real arm beats (* = A9's null, added after the arms stage,
moves all six of its non-core votes).

### Plain book (TQQQ, `config/daily_ultimate_tqqq.yaml`)

| Arm | Pauses | Paused sessions | CAGR | Max DD | Calmar | 2022 | 2017-21 CAGR | 2017-21 Calmar | 2022 on CAGR | 2022 on max DD | ΔCalmar vs A1 | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A0 | off | 0 | 48.23% | 29.89% | 1.613 | -12.26% | 73.84% | 3.605 | 26.18% | 22.15% | -0.003 | - |
| A1 | core 4 of 5 | 381 | 48.65% | 30.09% | 1.617 | -12.32% | 71.85% | 3.457 | 28.39% | 19.41% | +0.000 | - |
| A2 | D39 EPU | 238 | 49.09% | 25.81% | 1.902 | -6.92% | 75.58% | 3.747 | 26.37% | 21.15% | +0.285 | 0.80 |
| A3 | D45 bond VRP | 539 | 42.69% | 29.89% | 1.428 | -12.26% | 73.84% | 3.605 | 16.84% | 19.31% | -0.189 | 0.85 |
| A4 (selected) | D39 or D45 | 683 | 43.78% | 25.81% | 1.696 | -6.92% | 75.58% | 3.747 | 17.46% | 12.75% | +0.079 | - |
| A5 | A1 or D39 | 537 | 49.40% | 26.26% | 1.881 | -7.33% | 73.56% | 3.583 | 28.40% | 15.10% | +0.265 | 0.80 |
| A6 | A1 or D45 | 827 | 42.06% | 30.09% | 1.398 | -12.32% | 71.85% | 3.457 | 17.17% | 19.41% | -0.219 | 0.70 |
| A7 | 4 of 7 | 463 | 48.71% | 30.10% | 1.618 | -12.32% | 71.79% | 3.454 | 28.53% | 19.41% | +0.002 | 0.65 |
| A8 | 3 of 7 | 835 | 46.70% | 30.81% | 1.516 | -13.02% | 70.72% | 3.383 | 25.85% | 18.40% | -0.101 | - |
| A9 | 4 of the wide 11 | 738 | 48.10% | 23.12% | 2.080 | -3.20% | 69.21% | 3.288 | 29.45% | 16.23% | +0.464 | 0.90 * |

### Reserve book (TQQQ, the Daily Ultimate reserve)

| Arm | Pauses | Paused sessions | CAGR | Max DD | Calmar | 2022 | 2017-21 CAGR | 2017-21 Calmar | 2022 on CAGR | 2022 on max DD | ΔCalmar vs A1 | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A0 | off | 0 | 27.78% | 20.87% | 1.331 | -3.20% | 36.66% | 1.980 | 19.40% | 20.87% | -0.192 | - |
| A1 | core 4 of 5 | 381 | 28.20% | 18.52% | 1.523 | -3.20% | 35.98% | 1.943 | 20.80% | 15.94% | +0.000 | - |
| A2 | D39 EPU | 238 | 28.05% | 20.87% | 1.344 | -3.56% | 36.62% | 1.978 | 19.95% | 20.87% | -0.179 | 0.85 |
| A3 (selected) | D45 bond VRP | 539 | 24.66% | 18.52% | 1.332 | -3.20% | 36.66% | 1.980 | 13.61% | 10.07% | -0.191 | 0.90 |
| A4 | D39 or D45 | 683 | 24.24% | 18.52% | 1.309 | -3.56% | 36.62% | 1.978 | 12.87% | 10.01% | -0.214 | - |
| A5 | A1 or D39 | 537 | 28.40% | 18.52% | 1.534 | -3.56% | 35.79% | 1.933 | 21.36% | 15.37% | +0.011 | 0.70 |
| A6 | A1 or D45 | 827 | 24.35% | 18.52% | 1.315 | -3.20% | 35.98% | 1.943 | 13.60% | 10.07% | -0.208 | 0.75 |
| A7 | 4 of 7 | 463 | 28.17% | 18.52% | 1.521 | -3.20% | 35.92% | 1.940 | 20.80% | 15.94% | -0.002 | 0.65 |
| A8 | 3 of 7 | 835 | 27.39% | 18.52% | 1.479 | -3.15% | 34.02% | 1.837 | 21.04% | 13.74% | -0.044 | - |
| A9 | 4 of the wide 11 | 738 | 27.84% | 18.52% | 1.503 | 0.00% | 34.28% | 1.851 | 21.67% | 15.40% | -0.019 | 0.90 * |

### RSP (the plain design scaled to RSP)

| Arm | Pauses | Paused sessions | CAGR | Max DD | Calmar | 2022 | 2017-21 CAGR | 2017-21 Calmar | 2022 on CAGR | 2022 on max DD | ΔCalmar vs A1 | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A0 | off | 0 | 5.52% | 21.02% | 0.263 | -10.24% | 8.65% | 0.411 | 2.45% | 17.93% | -0.005 | - |
| A1 | core 4 of 5 | 381 | 5.62% | 21.02% | 0.267 | -8.52% | 8.65% | 0.411 | 2.65% | 17.93% | +0.000 | - |
| A2 | D39 EPU | 238 | 5.49% | 21.02% | 0.261 | -10.24% | 8.69% | 0.413 | 2.35% | 17.94% | -0.006 | - |
| A3 | D45 bond VRP | 539 | 4.20% | 21.02% | 0.200 | -10.24% | 8.65% | 0.411 | -0.13% | 17.93% | -0.068 | - |
| A4 (selected) | D39 or D45 | 683 | 4.22% | 21.02% | 0.201 | -10.24% | 8.69% | 0.413 | -0.13% | 17.94% | -0.067 | - |
| A5 | A1 or D39 | 537 | 5.58% | 21.02% | 0.266 | -8.54% | 8.69% | 0.413 | 2.53% | 17.94% | -0.002 | - |
| A6 | A1 or D45 | 827 | 4.40% | 21.02% | 0.209 | -8.52% | 8.65% | 0.411 | 0.26% | 17.93% | -0.058 | - |
| A7 | 4 of 7 | 463 | 5.62% | 21.02% | 0.267 | -8.52% | 8.65% | 0.411 | 2.64% | 17.93% | -0.000 | - |
| A8 | 3 of 7 | 835 | 4.97% | 21.09% | 0.235 | -12.85% | 8.65% | 0.410 | 1.37% | 17.92% | -0.032 | - |
| A9 | 4 of the wide 11 | 738 | 5.20% | 21.15% | 0.246 | -11.28% | 8.53% | 0.404 | 1.92% | 17.92% | -0.022 | - |

Reading the tables: A0 and A1 are the baselines. A7 (4 of 7) is the governor almost
exactly: the two new votes rarely make the fourth. Paused sessions differ by book only in
which sessions are scored.

## Robustness

### Stress paths (the fund's bars stressed; the outside series history's)

Plain book:

| Scenario | A0 Calmar (max DD) | A1 Calmar (max DD) | A2 Calmar (max DD) | A3 Calmar (max DD) | A4 Calmar (max DD) | A5 Calmar (max DD) | A9 Calmar (max DD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| deeper | 1.322 (33.8%) | 1.308 (34.4%) | 1.443 (31.6%) | 1.177 (33.8%) | 1.287 (31.6%) | 1.401 (32.6%) | 2.162 (21.1%) |
| grind | 1.898 (24.3%) | 2.141 (21.6%) | 1.978 (23.6%) | 1.920 (21.3%) | 1.927 (21.6%) | 2.137 (22.0%) | 2.016 (22.0%) |
| twice | 1.346 (31.5%) | 1.293 (31.8%) | 1.602 (26.9%) | 1.035 (31.5%) | 1.176 (28.9%) | 1.526 (27.6%) | 1.606 (24.9%) |
| fast | 1.175 (33.7%) | 1.174 (34.2%) | 1.274 (31.9%) | 1.049 (33.7%) | 1.128 (31.9%) | 1.259 (32.6%) | 1.553 (26.4%) |
| top | 0.301 (57.6%) | 0.371 (57.6%) | 0.325 (56.6%) | 0.243 (57.6%) | 0.251 (56.6%) | 0.396 (56.6%) | 0.441 (52.6%) |

Reserve:

| Scenario | A0 Calmar (max DD) | A1 Calmar (max DD) | A2 Calmar (max DD) | A3 Calmar (max DD) | A4 Calmar (max DD) | A5 Calmar (max DD) | A9 Calmar (max DD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| deeper | 1.249 (20.9%) | 1.431 (18.5%) | 1.280 (20.9%) | 1.242 (18.5%) | 1.230 (18.7%) | 1.450 (18.7%) | 1.455 (18.5%) |
| grind | 1.288 (20.9%) | 1.475 (18.5%) | 1.320 (20.9%) | 1.285 (18.5%) | 1.283 (18.5%) | 1.507 (18.5%) | 1.414 (18.5%) |
| twice | 1.225 (20.6%) | 1.197 (20.6%) | 1.136 (20.6%) | 0.866 (20.6%) | 0.843 (20.6%) | 1.138 (20.6%) | 1.136 (20.6%) |
| fast | 1.079 (20.9%) | 1.238 (18.5%) | 1.092 (20.9%) | 1.055 (18.5%) | 1.034 (18.5%) | 1.250 (18.5%) | 1.226 (18.5%) |
| top | 0.967 (20.9%) | 1.352 (15.9%) | 0.981 (20.9%) | 1.439 (10.1%) | 1.353 (10.0%) | 1.422 (15.4%) | 1.414 (15.4%) |

### Slippage x4

| Book | Arm | CAGR | Max DD | Calmar |
|---|---|---:|---:|---:|
| plain | A0 off | 41.60% | 33.40% | 1.246 |
| plain | A1 core 4 of 5 | 42.11% | 33.86% | 1.244 |
| plain | A2 D39 EPU | 43.04% | 29.54% | 1.457 |
| plain | A3 D45 bond VRP | 37.82% | 33.40% | 1.132 |
| plain | A4 D39 or D45 | 39.20% | 29.54% | 1.327 |
| plain | A5 A1 or D39 | 43.52% | 30.22% | 1.440 |
| plain | A9 4 of the wide 11 | 42.11% | 26.23% | 1.605 |
| reserve | A0 off | 22.40% | 20.89% | 1.072 |
| reserve | A1 core 4 of 5 | 22.78% | 19.50% | 1.169 |
| reserve | A2 D39 EPU | 23.52% | 20.89% | 1.126 |
| reserve | A3 D45 bond VRP | 20.73% | 19.50% | 1.063 |
| reserve | A4 D39 or D45 | 21.21% | 19.26% | 1.101 |
| reserve | A5 A1 or D39 | 23.86% | 19.26% | 1.238 |
| reserve | A9 4 of the wide 11 | 24.19% | 18.85% | 1.283 |

- **Stress paths.** On the plain book A9 has the best Calmar in `deeper` (2.162 against the
  governor's 1.308), `fast` (1.553 against 1.174), `twice` (1.606 against 1.293) and `top`
  (0.441 against 0.371), and A5 beats the governor in all but `twice`; both lose `grind`
  narrowly (2.016 and 2.137 against 2.141). On the reserve, A5 and A9 are within 0.03 of the
  governor in every path, above it in most. The bond-VRP arms (A3, A4) are the worst on both
  books in nearly every path.
- **Slippage x4.** Plain: A9 1.605, A2 1.457, A5 1.440 against the governor's 1.244.
  Reserve: A9 1.283, A5 1.238 against 1.169. The ordering survives four times the costs.
- **The null.** Moving only the new votes in time: A2 and A5 rank 0.80 on the plain book, A2
  0.85 and A3 0.90 on the reserve (A3's real Calmar is low, its shifted copies lower still).
  None of the pre-registered arms reaches the 0.9 the bar asks for on the plain book; A9's post-hoc
  null ranks it 0.90 on both books (all six non-core votes moved).

## Caveats

- **One episode again.** The arms that help do it in 2022; 2017-2021 holds no bear of that
  kind, which is why a rule chosen on it picked the wrong arm.
- **Post hoc.** A5 and A9 were added to the stress and slippage stages, and A9's null run,
  after the arms stage; they are labelled so and cannot pass the bar by construction.
- **Revised and model-built inputs.** The wide arm reads OFR's funding index (possibly
  revised) and BEX uncertainty (in-sample loadings, a monthly file); EPU is posted two days
  late and stamped so.
- **The stressed bars are the fund's, the outside series history's**, as in the
  risk-governor study: a stress path shows the pause does no harm on a worse path, not what
  EPU would have read there.

## Open

- **A test on unseen bears.** STQQQ (`tools/build_stqqq.py`, the simulated TQQQ from 1999)
  lets A1, A5 and A9 be pre-registered and run on 2000-2015, where none was chosen; EPU's
  daily index reaches back to 1985, the governor's inputs mostly to 2005.
- **EPU as a sixth governor vote with the core threshold kept at 4 of 6** was not run; A5 (an
  OR) and A7 (4 of 7) bracket it.
- **D45's information**: neither a wider step nor a pause carried the screen's result into
  the book; a lot-size cut is the remaining lever.

## Reproducing it

```bash
.venv/bin/python tools/probe_governor_votes.py --stage arms   --out output/governor_votes --jobs 40
.venv/bin/python tools/probe_governor_votes.py --stage null   --out output/governor_votes --jobs 40
.venv/bin/python tools/probe_governor_votes.py --stage nullx  --out output/governor_votes --jobs 40
.venv/bin/python tools/probe_governor_votes.py --stage stress --out output/governor_votes --jobs 40
.venv/bin/python tools/probe_governor_votes.py --stage slip   --out output/governor_votes --jobs 40
.venv/bin/python tools/probe_governor_votes.py --report output/governor_votes
```

It reads the market-state study's signals (`tools/probe_market_state_signals.py`) and the round-2b
inputs (`tools/fetch_research_inputs.py`). 354 engine runs.
