---
candidate: D2
name: realized-semivariance-and-signed-jump-regime
title: Realized semivariance and signed-jump regime
description: >-
  Splits each session's realised variance from five-minute returns into its downside and upside
  halves (RS-, RS+) and their difference, the signed jump variation. Turbulence is declared when
  downside variance or a negative signed jump is high against its own history. Reach for it as a
  challenger to the NATR regime, as the trigger for the regime exit, so that upside volatility
  bursts do not flip the book. Needs minute bars, which the warehouse holds; no published test
  of the trading rule exists.
family: Regime / realised volatility
roles: [regime_filter, exit_rule, entry_gate, forecaster]
inputs: [ohlcv_intraday, realized_volatility, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
proposed_fit: candidate
evidence: published
related: [C-S5, N5, V17, RK22, RK102, RK195]
aspect: regime
discovered: "2026-12-04"
batch: 2026-12-04-asymmetric-volatility-review
status: brief
---
# Realized semivariance and signed-jump regime (D2)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D2 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-04-asymmetric-volatility-review](README.md)

## Why it is here

The regime is what moves this project's results. A NATR regime with its regime exit reached
Calmar 1.30-1.40 on the TQQQ grid, and it is the core of every measured book (L1). NATR is
symmetric: a session that rallies hard raises it as much as one that falls hard. Patton &
Sheppard (2015) find that future volatility follows the downside half of realised variance and
the sign of jumps: negative jumps raise it and positive jumps lower it. A regime built on that
asymmetry could flip on fewer upside bursts, which matters because every flip costs (L7). It
could also declare turbulence earlier in a down-move. It matters if, on QQQ's minute bars, it
beats NATR(10) against its 100-session median on Calmar and on 2022 with no more flips. It is
ruled out if it only rediscovers NATR (the same flips within a session or two), or if it
re-enters on bear-market rallies, whose large positive jumps read as calm (L8, L12).

## The rule as published

Patton & Sheppard (2015) define the measures and use them in volatility-forecasting
regressions. They publish no trading rule. The definitions below are the standard realised
semivariances (Barndorff-Nielsen, Kinnebrock & Shephard 2010) as Patton & Sheppard use them.
The full text was not read here, so the forecasting model's exact specification still needs
checking. The rule after the definitions is the form the pasted scout proposed.

```text
r[t,k]   = k-th five-minute log return of session t (regular session)
RS-[t]   = sum_k r[t,k]^2 * 1{r[t,k] < 0}          downside realised semivariance
RS+[t]   = sum_k r[t,k]^2 * 1{r[t,k] > 0}          upside realised semivariance
RV[t]    = RS-[t] + RS+[t]
dJ2[t]   = RS+[t] - RS-[t]                          signed jump variation

Published use: forecast RV over 1 day to 3 months with HAR-type regressions in which RS-
and RS+ (or RV and dJ2) enter separately; negative semivariance and negative dJ2 carry
the persistence.

Scout's proposed regime (not published):
  decide at session t's close, act at the next session
  turbulent if RS-[t] or -dJ2[t] exceeds its expanding 90th percentile (from sessions < t)
  calm again when dJ2[t] >= 0 and RS-[t] has "normalised" (undefined: see Open questions)
  turbulent -> regime exit (lots_to_liquidate with allow_signal_exit); calm -> grid buys
```

- **Data tested on:** S&P 500 index and 105 individual stocks, high-frequency returns (period
  not read).
- **Long/short and leverage:** none: a forecasting study.
- **Costs and turnover:** not applicable to the paper. The regime pays flip costs (L7).
- **Out-of-sample design:** out-of-sample volatility forecasts (abstract).
- **Headline result:** models that separate the signs forecast volatility significantly better
  out of sample, from one day to three months (abstract; the numbers were not read).

### Variants

| Variant | What changes | Source |
|---|---|---|
| Downside-volatility-managed exposure | daily negative returns only, used as a sizer rather than a regime | Wang & Yan (2021), already C-S5 |
| Option realised semivariances and signed jumps | the measures computed from high-frequency **option** returns on SPY, predicting variance, the VRP and monthly excess returns | Alexiou, Bevilacqua & Hizmeri (2026) |
| RS-/RS+ ratio regime | turbulent when RS-/RS+ > 1.5 | the scout (unpublished) |
| Smoothed RS- | a 3-session mean of RS- before the percentile test | the scout (unpublished) |

## The form the owner's rules allow

As published, the rule is a measure, not a trade, so nothing in it breaks the brief. Its
allowed uses, in order of the lessons' weight:

1. **Regime exit trigger** for Ultimate's book (`lots_to_liquidate` with
   `execution.allow_signal_exit`), computed on QQQ's minute bars rather than TQQQ's (L15),
   replacing or voting with NATR. This is the use worth a study.
2. **Buy gate** on `hf_entry_gated`: pause grid buys while turbulent. Gates move CAGR about half
   a point (L3), so this is the weaker use.
3. **Sizer**: lot size inverse to RS-. This is C-S5's channel, so measure it there rather than
   here.

Moving to cash or a short Treasury fund in the turbulent state is the regime book's existing
cash mode. A Treasury sleeve (SHY) is allowed, but X5 recorded long Treasuries as a poor hedge.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| QQQ five-minute returns (from minute bars) | `ohlcv_intraday` | required | session t's RS is known after its 16:00 close; act at session t+1 | present (QQQ, SPY, TQQQ in the warehouse) | - |
| Expanding percentiles of RS-, dJ2 | `realized_volatility` | required | from sessions before t only | present (computed; `research/strategies/volatility_estimators.py` holds the estimators, not semivariance yet) | - |
| NATR(10) on QQQ, for the comparison | `ohlcv_daily` | required for the comparison | trailing window, shifted one session | present | - |
| Option realised semivariances (variant) | `options_chain` | optional | intraday option returns, causal | ask_user (TQQQ chains captured daily by the Fidelity bridge; no intraday SPY option data) | an options data vendor (ask the user) |

Without the option variant the rule loses nothing it needs: the published finding rests on the
underlying's own high-frequency returns.

## Evidence

### For

* **Patton & Sheppard (2015)**, *Review of Economics and Statistics* 97(3): in the S&P 500 and
  105 stocks, volatility from negative returns predicts future volatility more than volatility
  from positive returns, negative (positive) jumps lead to higher (lower) future volatility, and
  models built on this forecast significantly better out of sample. [checked: abstract]
* **Alexiou, Bevilacqua & Hizmeri (2026)**, *Journal of Banking & Finance* 188: semivariances
  and signed jumps of high-frequency **option** returns on SPY and 15 stocks predict future
  variance, variance risk premia and monthly excess returns. Out-of-sample volatility timing on
  them gains up to 206 basis points a year for risk-averse investors. The option variant, not
  the underlying-only rule. [checked: abstract]
* **Wang & Yan (2021)**, *Journal of Banking & Finance* 131: managing exposure by downside
  rather than total volatility beat total-volatility management in real-time tests (70 of 103
  factor and anomaly cases against 50 of 103). This is C-S5's evidence: a close variant in a
  different role. [checked: secondary] (C-S5 records a full-text read)

### Against

* **Bu, Hizmeri, Izzeldin, Murphy & Tsionas (2023)**, *Journal of Empirical Finance* 70: in a
  study of jump signs and jump activity for stock volatility forecasting, the working-paper
  version reports that the contribution of signed jumps is limited. [checked: secondary]
* **Cederburg, O'Doherty, Wang & Yan (2020)**, *Journal of Financial Economics* 138(1):
  volatility-managed portfolios rarely beat their unmanaged versions in real time. Better
  volatility forecasts need not become better timing. [checked: secondary] (as RK22 and C-S5 cite it)

### Red flags and gaps

* Volatility forecasting is not return timing. The paper shows RS- forecasts variance. A regime
  exit needs it to forecast drawdowns, or at least to separate them better than NATR does.
* Downside and total variance are highly correlated, so the regime may coincide with NATR almost
  everywhere. The useful difference is confined to the sessions where they disagree.
* The re-entry rule (dJ2 >= 0) is weakest exactly where this project loses: bear-market rallies
  have large positive jumps (L8, L12).
* The scout's thresholds (90th percentile, a 1.5 ratio) are unpublished and untested. The
  "normalised" re-entry condition is undefined.
* No published evaluation of a semivariance or signed-jump regime as an equity exit was found
  by two searches (queries in the batch log).

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| N5 / V17 | variant | the NATR regime in use: the same channel on symmetric daily range; D2 changes the input to asymmetric intraday variance |
| C-S5 | variant | downside volatility from daily returns, used as a sizer; D2 is a regime exit on intraday semivariance |
| RK22 | distinct | symmetric volatility targeting, a sizer |
| RK102 | variant | another regime challenger (HMM), same channel, daily returns |
| RK195 | distinct | GARCH volatility bands for mean-reversion entries |

## Evaluation sketch

- **Form:** exposure (long-or-cash on the regime) as the screen, with the daily RS-, RS+ and dJ2
  series built from QQQ's minute bars and passed as `--extra` with lag 0 (known at the close
  they are dated). Build and audit that series separately, since the causality audit perturbs
  only the bars it passes. The regime exit itself is engine-only: a study on Ultimate's book.
- **Parameters:** the scout's rule first (RS- or -dJ2 above its expanding 90th percentile;
  calm when dJ2 >= 0 and RS- is below its expanding median). Alternatives: (a) RS-/RS+ > 1.5;
  (b) a 3-session mean of RS- at the 90th percentile; (c) RS- alone against its trailing
  100-session median, NATR's own construction with the downside half swapped in.
- **Assets:** regime from QQQ, applied to TQQQ QQQ SPY; core spread TQQQ QQQ SPY IWM TLT GLD AAPL
  where minute bars exist (each asset's own semivariance), with NATR(10)/median-100 run beside
  it as the comparison.
- **What would count:** a moderate tier or better, or on TQQQ a better Calmar than the NATR
  regime with no more flips, and a 2022 no worse, would earn a study on Ultimate's book. A regime
  that agrees with NATR on 95% or more of sessions is a duplicate, whatever its score.

## Open questions

* Read Patton & Sheppard's full text for the forecasting model's specification, sample period
  and the size of the forecast gain. Check that five-minute sampling is their default.
* Define the "normalised" re-entry before running, and pre-register it.
* Agreement with NATR: count the sessions on which the two regimes differ before spending a
  study.
* Bars: the warehouse's minute bars from 2016 cover the study window. Check whether 2010-2015
  exist for QQQ, which would add 2011, 2015 and 2018's tests.

## References

* Patton, A. J., Sheppard, K. (2015). "Good Volatility, Bad Volatility: Signed Jumps and the
  Persistence of Volatility." *Review of Economics and Statistics* 97(3), 683-697.
  https://doi.org/10.1162/rest_a_00503 [checked: abstract]
* Alexiou, L., Bevilacqua, M., Hizmeri, R. (2026). "Uncovering the asymmetric information
  content of high-frequency options." *Journal of Banking & Finance* 188, 107720.
  https://doi.org/10.1016/j.jbankfin.2026.107720 [checked: abstract]
* Wang, F., Yan, X. S. (2021). "Downside risk and the performance of volatility-managed
  portfolios." *Journal of Banking & Finance* 131, 106198.
  https://doi.org/10.1016/j.jbankfin.2021.106198 [checked: secondary]
* Bu, R., Hizmeri, R., Izzeldin, M., Murphy, A., Tsionas, M. (2023). "The contribution of jump
  signs and activity to forecasting stock price volatility." *Journal of Empirical Finance* 70.
  https://eprints.lancs.ac.uk/id/eprint/181177 [checked: secondary]
* Cederburg, S., O'Doherty, M. S., Wang, F., Yan, X. S. (2020). "On the performance of
  volatility-managed portfolios." *Journal of Financial Economics* 138(1), 95-117.
  https://doi.org/10.1016/j.jfineco.2020.04.015 [checked: secondary]
* Barndorff-Nielsen, O. E., Kinnebrock, S., Shephard, N. (2010). "Measuring downside risk:
  realised semivariance." In *Volatility and Time Series Econometrics*, Oxford University Press.
  [checked: cited only]
