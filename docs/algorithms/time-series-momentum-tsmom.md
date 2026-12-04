---
name: time-series-momentum-tsmom
title: Time-Series Momentum (TSMOM)
description: >-
  Long an asset while its own trailing 12-month (excess) return is positive, short or cash
  otherwise, each position sized to a volatility target (Moskowitz, Ooi & Pedersen). Here
  only the long-or-cash form fits; reach for it as a slow re-entry permission on top of the
  volatility regime, not as the grid's exit: it turns late, most of its published edge is
  the volatility scaling and the short side, and direction regimes measured poorly on TQQQ.
  Needs daily closes; a T-bill series for the hurdle.
kind: algorithm
id: RK1
rank: 1
family: Trend / momentum
roles: [regime_filter, signal, entry_gate]
inputs: [ohlcv_daily, risk_free_rate, realized_volatility]
timeframe: monthly
asset_classes: [futures, fx, index_etfs, leveraged_etfs, bond_etfs, commodity_etfs, currency_etfs, sector_etfs, crypto]
project_fit: candidate
implemented: partial
strategy_ids: [catalog_exposure:tsmom]
code: [research.catalog.trend_following:tsmom_weights, research.strategies.catalog_exposure_sizing:CatalogExposureSizing, tools/rotation.py]
related: [RK2, RK3, RK17, RK62, RK78, X7, X3, V16, Q1, Q5, Q8]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Time-Series Momentum (TSMOM)

**Ledger ID RK1** · rank 1 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Hold each asset long while its own return over the past year is positive and short (or
flat) while it is negative, sized so every asset contributes the same volatility. It is
the strategy behind most managed-futures funds and has the longest evidence record of any
trend rule: positive for each of 58 futures markets, and in every decade since 1880 in a
blended form. It needs only daily closes (plus a T-bill series for an excess-return
hurdle) and works wherever trends persist for months: futures, FX, index, bond and
commodity markets. Two facts decide its use here. **Most of the published edge comes from
the volatility scaling and the short side** (Kim, Tse & Wald 2016; Hamill et al. 2016),
which this project treats separately (RK2, S4) or excludes. And **direction regimes on the
TQQQ grid have measured poorly** (Calmar 0.06–0.63 against 1.30–1.40 for the NATR
regime, ultimate-algorithm.md L1), while a slow trend condition on calm *re-entry* helped
(L12). The long-or-cash form is runnable today as `catalog_exposure` with
`catalog_signal: tsmom`, unmeasured. Verdict: candidate, as a re-entry permission rather
than an exit; the single caveat is the lag, paid at 3× on a leveraged fund.

## The rule

### As published (Moskowitz, Ooi & Pedersen 2012)

For each instrument *s* at the end of month *t*:

1. **Signal.** The sign of its excess return over the past 12 months,
   `sign(r[t-12, t])`. The paper studies lookbacks *k* of 1–48 months and holding
   periods *h* of 1–48 months; *k* = 12, *h* = 1 is the headline strategy.
2. **Size.** Position = signal × 40% / σ_t, where σ_t is the ex-ante annualised
   volatility: an exponentially weighted variance of daily returns about their
   exponentially weighted mean, with centre of mass δ/(1 − δ) = 60 days, annualised
   with 261 days.
3. **Portfolio.** Average the positions across instruments (58 liquid futures and
   forwards: equity indices, currencies, commodities, government bonds); rebalance
   monthly.

The repository has this rule as research code (ledger X7), abridged:

```text
# research/catalog/trend_following.py
def tsmom_weights(daily_returns, lookback=252, vol_target=0.40, com=60.0, annualize=261):
    past  = (1 + r).rolling(lookback).apply(np.prod) - 1          # trailing 12-month return
    sigma = sqrt(EWM variance about EWM mean, centre of mass 60) * sqrt(261)
    return (sign(past) * vol_target / sigma).shift(1)             # known at t-1
```

### The long-or-cash form ("absolute momentum")

Antonacci's name for the same signal without a short side: hold the asset while its
trailing 12-month return beats T-bills', hold T-bills otherwise (Antonacci 2013). It is
the only form the owner's rules allow.

* **Built as an exposure book:** `catalog_exposure` with `catalog_signal: tsmom`
  (`research/strategies/catalog_exposure_sizing.py`) holds
  `min(max_exposure, 40% / σ)` of equity while the trailing 252-session return is
  positive and 0 otherwise (negative weights are clipped to cash), on Ultimate-RSP's daily
  exposure book. The target for session D comes from sessions before D; exits are signal
  exits. The hurdle is zero, not T-bills.
* **Not built as a regime:** there is no `tsmom` entry in `trend_regimes.TREND_METHODS`,
  so it cannot yet gate the grid through `tools/leverage_stepdown.py --regime`. A sketch in
  that module's shape:

```python
def tsmom_risk_on(daily: pd.DataFrame, lookback: int = 252,
                  hurdle: pd.Series | None = None) -> pd.Series:
    """Risk-on while the trailing `lookback`-session return beats `hurdle`
    (the T-bill return over the same window; zero if None). Same-session
    flag; risk_on_by_date applies it to the NEXT session."""
    close = daily["close"].astype(float)
    past = close / close.shift(lookback) - 1.0
    bar = 0.0 if hurdle is None else hurdle.reindex(past.index).ffill()
    return (past > bar).iloc[lookback:]
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Blended horizons | Equal-weight the 1-, 3- and 12-month signals; smoother, fewer whipsaws | Hurst, Ooi & Pedersen 2017 |
| Continuous signal | A trend-strength value in [−1, 1] instead of ±1; cuts turnover | Baltas & Kosowski |
| Moving-average crossover | Equivalent in its general form: any linear filter of past prices is a weighted sum of TSMOM signals | Levine & Pedersen 2016 |
| Excess vs total return | MOP use excess returns; the long-or-cash form uses a T-bill hurdle | MOP 2012; Antonacci 2013 |
| Turning-point blend | Mix a slow and a fast signal when they disagree, because trend breaks are what hurt | Goulding, Harvey & Mazzoleni 2023; Garg et al. 2024 |
| Multi-horizon agreement | Long only when 1-, 3- and 12-month signs agree (RK78) | `catalog_exposure:multi_timeframe` |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily closes of the traded asset | `ohlcv_daily` | the signal (required) | known after the close; act next session | present (warehouse; `data/external/yahoo_*.csv`) | — |
| T-bill rate | `risk_free_rate` | the excess-return hurdle (optional; zero hurdle without it) | daily FRED print, lag one day | present (`fred_DGS3MO.csv`) | `tools/fetch_market_inputs.py` |
| Realized volatility | `realized_volatility` | the 40%/σ sizing (optional for long-or-cash; required as published) | EWM of past returns | present (computed from bars) | — |
| The market's closes | `benchmark_closes` | the signal computed on QQQ rather than TQQQ (optional, L15) | as daily closes | present | — |
| A futures panel | `futures_curve` | the published 58-market portfolio | — | missing; out of scope | not pursued (roadmap §13) |

The long-or-cash form runs on what is here. This documentation pass asked the user
nothing; an evaluation needs no new data.

## How it influences the outcome

* **Channel:** exposure timing (`regime_filter`, `signal`), and as published also size (the
  volatility scaling). As an `entry_gate` it would pause the grid's buys while the trend is
  negative.
* **Return:** in a long-or-cash form it gives up the first leg of every recovery (a 12-month
  signal turns positive months after a bottom) and avoids the middle of long bears.
* **Drawdown:** cuts the depth of slow bears (2000–02, 2008, 2022); does nothing in a fast
  crash (it is still long) and can add a whipsaw loss near zero.
* **Turnover:** low (a few flips a year at a monthly check), higher on daily checks.
* **With the grid and the no-loss guard:** a flip to "off" used as a regime exit liquidates
  lots through `lots_to_liquidate` + `allow_signal_exit`, realising losses near the lows
  (L1, L7). As a gate it never sells: it only stops new lots, so the grid's inventory from
  before the flip waits for its targets. As a *re-entry permission* after the volatility
  regime exits, it delays buying back into a bear, which is what helped in L12.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-or-cash exposure book on one ETF | `strategy_id: catalog_exposure`, `catalog_signal: tsmom`, `catalog_params: "lookback=252;vol_target=0.4;com=60"` | allowed | built, unmeasured |
| Regime for the champion grid | a `tsmom` entry in `trend_regimes.TREND_METHODS`, then `--regime tsmom` | allowed, but each "off" liquidates lots | not built |
| Re-entry permission (Ultimate bear filter) | replace the 50%-of-one-year-high condition with "252-session return > 0" in `ultimate_sizing.py` | allowed | not built; the most promising use |
| Buy gate on the grid | an `rk1_tsmom` gate in `signal_library.py` on `hf_entry_gated` | allowed | not built |
| Cash rule of a rotation | `tools/rotation.py --mode relative_strength` (X3): cash when even the best asset's trailing return is negative | allowed | built (zero hurdle), unmeasured |
| Published long/short futures portfolio | `tsmom_weights` on a futures panel | excluded: shorts, futures (X7) | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `futures` | yes | published (MOP 2012; Hurst et al. 2017) | the literature's home; out of scope |
| `fx` | yes | published (MOP 2012) | out of scope; `currency_etfs` are the in-scope route |
| `index_etfs` | yes | published (equity-index futures in MOP; Antonacci 2013) | in scope |
| `leveraged_etfs` | partly | mechanism; measured for related direction regimes (L1) | in scope; the lag is paid at 3×, and TQQQ's own trailing return can be negative while QQQ's is positive |
| `bond_etfs` | yes | published (bond futures in MOP) | in scope |
| `commodity_etfs` | yes | published (commodity futures in MOP) | in scope; contango drag on futures-based ETFs |
| `currency_etfs` | partly | mechanism (FX evidence, diluted) | in scope; thin |
| `sector_etfs` | partly | mechanism (trend persistence in indices) | in scope |
| `crypto` | yes | published elsewhere for crypto momentum; not checked here | out of scope; probe only |
| `individual_stocks` | weak | mechanism: single-stock trends are noisier, jumps larger | in scope, little evidence |

## Evidence

### For

* **Moskowitz, Ooi & Pedersen (2012)**, *JFE*: twelve-month TSMOM is positive for every
  one of 58 instruments; returns persist 1–12 months and partly reverse after; the
  diversified portfolio earns abnormal returns with little exposure to standard factors
  and performs best in extreme markets. (Abstract; construction as transcribed in
  `trend_following.py`.)
* **Hurst, Ooi & Pedersen (2017)**, *JPM*: blended 1/3/12-month TSMOM across 67 markets
  since 1880 is positive in every decade, with low correlation to stocks and bonds and
  good returns in 8 of the 10 largest 60/40 drawdowns. (Abstract and publisher summary.)
* **Hamill, Rattray & Van Hemert (2016)**, Man Group: strongest in the worst equity and
  bond environments; positively skewed, like a long straddle. (Publisher summary.)

### Against, and what it means here

* **Kim, Tse & Wald (2016)**: without the 40%/σ scaling, TSMOM's cumulative return and
  alpha are statistically indistinguishable from buy-and-hold (a summary reports alpha
  falling from 1.27% to 0.41% a month). *For this project:* the scaling half is RK2 and
  S4; the signal half alone is the weak part.
* **Huang, Li, Wang & Zhou (2020)**: asset-by-asset predictability is weak; the pooled
  t-statistic falls below bootstrap critical values, and a strategy built on historical
  means does about as well. *For this project:* one fund has no cross-section to pool.
* **Hamill et al. (2016)**: forbidding *longs* in equities raises crisis performance; the
  reverse, forbidding shorts, removes the part that pays in a crash. *For this project:*
  long-or-cash TSMOM can only step aside, late.
* **Goulding, Harvey & Mazzoleni (2023); Garg et al. (2024)**: more frequent turning points
  explain weak post-2008 trend returns. *For this project:* 2018, 2020 and 2022 were
  turning-point years for QQQ.

### What this repository has measured

None of these tests TSMOM itself on TQQQ.

* **Direction regimes gating the TQQQ grid**, causal step-down, CAGR / max DD: MACD
  0.12–0.26, PSAR 0.06–0.17, Heikin-Ashi −0.09–0.11, Awesome 0.56–0.63, against
  1.30–1.40 for NATR ([ultimate-algorithm.md](../research/ultimate-algorithm.md) L1).
* **TSMOM screened on RSP and QQQ** in a causal long/cash shell: trend and drawdown filters,
  TSMOM included, reached Calmar 0.23–0.47 against buy-and-hold RSP's 0.31
  ([ultimate-rsp.md](../research/ultimate-rsp.md), A1; the screen's code was in a
  scratchpad and is not in the repository).
* **A slow trend condition on re-entry worked:** Ultimate's bear filter lifted Calmar from
  1.30 to 1.63–1.75 and turned 2022 from −10.8% to about flat (L12, exp5), mostly from
  that one episode.
* plan.md's SMA200 / trend-line results (V16) carry the same-session lookahead.

## Evaluation

Not evaluated yet. Nothing blocks it: daily closes for the core spread are present. The
plan, to pre-register in `evals/time-series-momentum-tsmom/README.md`:

* **Form:** long-or-cash, `exposure` mode, decision = 1 while the trailing return beats the
  hurdle. Parameters: lookback 252 (published), then 126 and 63; zero hurdle and T-bill
  hurdle.
* **Spread:** TQQQ QQQ SPY IWM TLT GLD AAPL; BTC-USD as a probe. TQQQ also with the signal
  computed on QQQ.
* **A study, if the screen earns it:** TSMOM as the Ultimate bear filter's re-entry
  condition, measured as `docs/research/README.md` "Measuring" says, scored with deflated
  Sharpe and PBO over every lookback tried (C-ML4).

## Influence ranking

Unrated.

## Failure modes

1. **Late exit, late re-entry.** A 12-month signal turns well into a decline and well into a
   recovery; on a 3× ETF the first leg of a correction costs three times as much.
2. **Whipsaw near zero.** When the trailing return hovers around the hurdle the flag flips
   repeatedly; used as an exit, every "off" liquidates lots (N10's debounce exists for this).
3. **V-shaped rebounds.** After a fast crash the signal stays negative through the rebound
   (March–April 2020). Daniel & Moskowitz (2016) document the same panic-state failure for
   cross-sectional momentum.
4. **Single-instrument concentration.** The published Sharpe comes from 58 markets in four
   asset classes; one Nasdaq-100 exposure has none of that diversification.

## Related and equivalent algorithms

* [Volatility-Scaled Trend Following](volatility-scaled-trend-following.md) (RK2): variant;
  the same signal with the scaling made explicit, which is where most of the edge is.
* [Dual Momentum](dual-momentum-absolute-relative.md) (RK3): variant; this rule's
  long-or-cash form plus a relative-strength choice between assets.
* [10-Month Moving-Average Risk Filter](10-month-moving-average-risk-filter.md) (RK17) and
  [Dual Moving-Average Crossover](dual-moving-average-crossover.md) (RK62): equivalent
  family (Levine & Pedersen 2016), a different weighting of past returns.
* [Multi-Timeframe Trend Agreement](multi-timeframe-trend-agreement.md) (RK78): variant,
  agreement of several TSMOM horizons.
* MACD (Q1), Awesome (Q5), PSAR (Q8) regimes and the SMA200 regime (V16): members of the
  same linear-filter family, already measured as direction regimes (L1).
* X7 (managed-futures ETF sleeve): the published form as a product; excluded.

## Open questions

* Zero hurdle or T-bills? The engine's historical cash yield makes the T-bill version
  possible.
* Is the signal better on QQQ (L15) than on TQQQ, whose volatility drag can make its own
  trailing return negative while QQQ's is positive?
* Does a blended 1/3/12-month signal cut the flip count enough to matter under the
  liquidation cost (N10)?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Moskowitz, T., Ooi, Y. H., Pedersen, L. H. (2012). "Time Series Momentum." *Journal of
  Financial Economics* 104(2), 228–250. <https://doi.org/10.1016/j.jfineco.2011.11.003>.
  Abstract; the construction as transcribed in `research/catalog/trend_following.py`.
* Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). "A Century of Evidence on
  Trend-Following Investing." *Journal of Portfolio Management* 44(1).
  <https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing>.
  Abstract and publisher summary.
* Kim, A. Y., Tse, Y., Wald, J. K. (2016). "Time Series Momentum and Volatility Scaling."
  *Journal of Financial Markets* 30, 103–124. <https://doi.org/10.1016/j.finmar.2016.05.003>.
  Abstract; the alpha figures from a Quantpedia summary.
* Huang, D., Li, J., Wang, L., Zhou, G. (2020). "Time Series Momentum: Is It There?"
  *Journal of Financial Economics* 135(3), 774–794.
  <https://doi.org/10.1016/j.jfineco.2019.08.004>. Abstract.
* Hamill, C., Rattray, S., Van Hemert, O. (2016). "Trend Following: Equity and Bond Crisis
  Alpha." Man Group.
  <https://www.man.com/insights/trend-following-equity-and-bond-crisis-alpha>. Publisher
  summary.
* Levine, A., Pedersen, L. H. (2016). "Which Trend Is Your Friend?" *Financial Analysts
  Journal* 72(3), 51–66. Abstract.
* Baltas, N., Kosowski, R. "Demystifying Time-Series Momentum Strategies: Volatility
  Estimators, Trading Rules and Pairwise Correlations." SSRN 2140091. Abstract.
* Goulding, C., Harvey, C. R., Mazzoleni, M. (2023). "Momentum Turning Points." *Journal
  of Financial Economics* 149(3), 378–406; Garg, A., Goulding, C., Harvey, C. R.,
  Mazzoleni, M. (2024). "Breaking Bad Trends." *Financial Analysts Journal* 80(1), 84–98.
  Index records.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
* Antonacci, G. (2013). "Absolute Momentum: A Simple Rule-Based Strategy and Universal
  Trend-Following Overlay." SSRN 2244633. Abstract.
* This repository: `research/catalog/trend_following.py`,
  `research/strategies/catalog_exposure_sizing.py`,
  [ultimate-algorithm.md](../research/ultimate-algorithm.md) (L1, L12),
  [ultimate-rsp.md](../research/ultimate-rsp.md) (A1).
