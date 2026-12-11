---
candidate: D49
name: cusum-volatility-break-regime-trigger
title: CUSUM Volatility-Break Regime Trigger
description: >-
  Page's cumulative-sum test applied to the log of a volatility measure: deviations above the
  calm level accumulate, and turbulence is declared when the sum crosses a threshold, so a
  sustained rise is detected faster than a trailing median can move. Reach for it as a
  challenger, or a fast first vote, for the NATR regime's turbulent flip. Runs on daily bars;
  the trading evidence is thin and every extra flip costs.
family: Regime / change-point detection
roles: [regime_filter, exit_rule]
inputs: [ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks]
proposed_fit: candidate
evidence: thin
related: [N5, V17, N10, RK104, RK102, C-R3]
aspect: regime
discovered: "2026-12-11"
batch: 2026-12-11-refined-intraday-algorithms-review
status: brief
---
# CUSUM Volatility-Break Regime Trigger (D49)

Discovery brief for [algo-research](../../../../.claude/skills/algo-research/SKILL.md) ·
ledger entry D49 in [§8D](../../../algorithm_ledger.md#8d-discovery-batches) · batch
[2026-12-11-refined-intraday-algorithms-review](README.md)

## Why it is here

The regime moves the results (L1), and NATR(10) against its trailing 100-session median is the
measure to beat. A median comparison reacts to a break only as fast as the 10-session NATR rises;
CUSUM is the classical quickest-detection rule for a shift in a mean, so applied to log NATR it
should flag a sustained rise sooner, and it cannot be fooled into calm by the median drifting up
in a long bear. It runs on the same daily bars as NATR, so unlike the intraday challengers that
failed (D16, D20, D35: they missed the overnight gap), it changes the detector, not the measure.
It matters if, as the trigger for the regime exit, it improves Calmar or 2022 against NATR with
no more flips. It is ruled out if it only flips a session or two earlier on the same episodes, or
if it flips more and pays for it (L7).

## The rule as published

Page (1954), *Biometrika* 41(1/2), 100-115, is the defining source of the one-sided CUSUM (cited
only). The volatility form below is the pasted list's.

```text
x[t]  = log of the volatility measure at close t (here log NATR(10) of the fund or QQQ;
        the list proposes log realised variance from minute bars)
z[t]  = (x[t] - mu0) / sigma0          mu0, sigma0 = mean and sd of x over trailing calm sessions
C[t]  = max(0, C[t-1] + z[t] - k)      k = 0.5
turbulent when C[t] > h                h in {4.0, 5.0}
calm again: C reset after the turbulent flip; calm when the existing NATR rule says so
        (a downward CUSUM is the symmetric alternative)
decide at close t, act at the next session (regime exit through lots_to_liquidate)
```

- **Data tested on (related work):** Gösmann & Ziggel (2018) use change points in equity index
  volatility to step out of high-volatility phases (abstract); Höchstötter & Safarian apply CUSUM
  as a trading rule to the DAX, 1990-2014 (search summary).
- **Long/short and leverage:** long-or-cash in the risk-management form.
- **Costs and turnover:** not read.
- **Out-of-sample design:** not read.
- **Headline result:** not read; the abstracts claim lower-risk equity exposure.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Two-sided CUSUM | a downward sum signals the calm flip as well | standard |
| ICSS / CUSUM of squares | tests a change in the variance of returns directly | Inclán & Tiao 1994 (cited only) |
| Sequential monitoring scheme | a newer change-point monitor for index volatility | Gösmann et al. 2020 (secondary) |
| Bayesian online changepoint | a posterior probability of a break | RK104 (in the catalog) |

## The form the owner's rules allow

A regime trigger: turbulent means the regime exit (`lots_to_liquidate` with
`execution.allow_signal_exit`) and no calm-grid buying, exactly as NATR's flip does now. Two
forms, in order: (1) an OR vote with NATR for the turbulent flip only, keeping NATR's calm flip
and N10's minimum hold; (2) a full replacement. No price stop is involved.

## Inputs

| Input | Key | Required? | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Daily OHLC of the fund (and QQQ) | `ohlcv_daily` | required | NATR through close t; act at t+1 | present on the owner's machine (warehouse); absent in this cloud checkout | `python cli.py fetch-data --symbol SYM --days N`, then `tools/build_warehouse.py --ingest SYM` |
| Minute bars (the list's log-RV form) | `ohlcv_intraday` | optional | session RV known at the close | present on the owner's machine (warehouse); absent in this cloud checkout | as above |

The list's log-RV form is not recommended: intraday variance without the overnight gap is what
failed in D16 and D20.

## Evidence

### For

* **Gösmann & Ziggel (2018)**, *Journal of Asset Management* 19(2), 99-109: a hypothesis-testing
  procedure for change points in equity index volatility, used to step out of high-volatility
  phases. [checked: abstract]
* **Höchstötter & Safarian**: CUSUM and Girshick-Rubin rules on the DAX, 1990-2014.
  [checked: secondary]

### Against

* Höchstötter & Safarian note the trading rule can produce unbounded losses in some
  circumstances (search summary). [checked: secondary]
* The project's flip cost: every regime flip costs (L7); a five-session minimum hold cut flips
  from 138 to 94. A faster detector can only pay if its early flips avoid more than they cost.

### Red flags and gaps

* No out-of-sample test against a simple volatility-threshold regime was read.
* mu0 and sigma0 need a definition of "calm" that does not leak the regime itself; use trailing
  sessions classified calm by NATR before t.
* h and k trade detection delay for false alarms; pre-register them.

## Closest existing entries

| ID | Relationship | Why |
|---|---|---|
| N5 / V17 | variant | the NATR regime: same measure, threshold against a trailing median; D49 changes the detector |
| N10 | distinct | the minimum hold reduces flips after a flip; D49 decides when to flip |
| RK104 | variant | Bayesian online changepoint, ⏳ untested; same channel; CUSUM is the frequentist, two-parameter version and cheaper to calibrate |
| RK102, C-R3 | distinct | HMM and mixture regimes, fitted models rather than a sequential test |

## Evaluation sketch

- **Form:** exposure (long-or-cash on the regime) as the screen, with the CUSUM state passed as an
  extra series; the regime exit itself is engine-only, on Daily Ultimate's TQQQ book.
- **Parameters:** CUSUM on log NATR(10) of QQQ and of TQQQ, k = 0.5, h = 4.0, as an OR vote for
  the turbulent flip first. Alternatives: (a) h = 5.0; (b) full replacement with a downward
  CUSUM for calm; (c) ICSS on daily returns.
- **Assets:** TQQQ QQQ SPY IWM, regime read from the fund and from QQQ.
- **What would count:** Calmar and 2022 at least as good as NATR alone with no more flips, ahead
  of a null that flips on shuffled CUSUM alarm dates.

## Open questions

* Read Gösmann & Ziggel's full text: their test, data, costs and results.
* How many sessions earlier than NATR does CUSUM flip on the corrections since 2016, and on how
  many false alarms?

## References

* Page, E. S. (1954). "Continuous inspection schemes." *Biometrika* 41(1/2), 100-115.
  https://doi.org/10.2307/2333009 [checked: cited only]
* Gösmann, J., Ziggel, D. (2018). "An innovative risk management methodology for trading equity
  indices based on change points." *Journal of Asset Management* 19(2), 99-109.
  https://doi.org/10.1057/s41260-017-0062-7 [checked: abstract]
* Inclán, C., Tiao, G. C. (1994). "Use of cumulative sums of squares for retrospective detection
  of changes of variance." *Journal of the American Statistical Association* 89(427), 913-923.
  [checked: cited only]
