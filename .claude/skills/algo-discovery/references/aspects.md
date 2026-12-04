# The trading aspects: what the books do now, and where a new rule would strengthen them

A batch targets one aspect. For each, this file says what the measured books do today,
where a new rule plugs in, what the lessons already settle (the bar a candidate must
clear), the catalog entries a "new" lead most often turns out to be, the vocabulary that
finds tested work, and what the owner's rules exclude. Numbers and lessons (L1-L16) are
from `docs/research/README.md`; check there for anything newer before quoting.

## Contents

1. Entry
2. Exit
3. Sizing
4. Regime
5. Allocation
6. Risk overlay
7. Execution and session
8. Information
9. Coverage today

## 1. Entry (`entry_gate`, `entry_level`, `signal` used as a buy)

- **Now:** buy each pullback from a local reference (the grid step); Ultimate adds a
  reversal lot after a session down 8% or more. The buy x sell composition holds about 76
  buy policies (every `rk<N>_<signal>` gate among them); its matrix run is pending.
- **Plugs in as:** a buy policy (`research/composition/entries.py`), a gate on
  `hf_entry_gated` (`rk<N>_<signal>` through `LibrarySizing`), or an entry level.
- **The bar:** gates moved CAGR about ±0.5 points and did little inside Ultimate (L3). A
  new entry has to change *what inventory a correction accumulates*, not filter marginal
  buys.
- **Usually already here:** Connors RSI-2 (RK146), turn of the month (RK153), intraday
  momentum (X1, C-M1), opening gaps (RK79), VWAP (RK150), the N1-N4 gates, Bollinger
  reversion (RK161), moving-average z-score reversion (RK147).
- **Search with:** short-term reversal, liquidity provision returns, buying after large
  declines, oversold index ETF, capitulation, overnight vs intraday returns.
- **Excluded:** short entries.

## 2. Exit (`exit_rule`)

- **Now:** a target per lot; a day level from the morning report (Forecast Harvest); the
  regime exit, the only sale allowed below cost. The composition has 17 sell policies:
  `fixed_target`, `trailing`, `scale_out`, `scale_out_trail`, `vol_scaled_target`,
  `age_decay`, `inventory_pressure`, `signal_take_profit`, `tft_take_profit`,
  `regime_exit`, `regime_exit_partial`, `ultimate_exit`, `daily_ultimate_exit`,
  `daily_harvest`, `catalog_rebalance`, `rsp_rebalance`, `ursp_rebalance`.
- **Plugs in as:** a sell policy (`research/composition/exits.py`), through the strategy
  hooks `adjust_profit_target`, `lots_to_liquidate`, `wants_lot_retargeting`,
  `retain_lots`. Every sale passes `engine/trading/no_loss_guard.py`.
- **The bar:** the regime exit is the core of every measured book (L1); daily switching
  cost return in the Daily Ultimate sweep. Only 4 catalog pages are exit rules: the
  thinnest role, so a good exit is worth a lot of search effort.
- **Usually already here:** the chandelier exit (RK38: ⛔ as a stop, ⏳ as a profit-only
  trail), trailing targets, scale-out, volatility-scaled targets, time decay.
- **Search with:** profit taking, take-profit rule, trailing stop momentum, time-based
  exit, optimal selling / optimal stopping, momentum crash exit, holding period.
- **Excluded:** price stop-losses and end-of-day flattening (a lot never sells below cost
  except through the regime exit). Recast a stop as a profit-only trail or as a
  whole-book regime trigger, or put it in the ledger as ⛔.

## 3. Sizing (`sizer`)

- **Now:** fixed-dollar lots (`per_lot_pct`); volatility targeting S4 (`vol_target` on
  `hf_entry_gated`, measured on TQQQ: target 0.45 gave 25.81% CAGR at 44.38% max DD
  against the control's 25.02% / 44.88%); the drawdown throttle V11; Daily Harvest's
  drawdown floor.
- **Plugs in as:** a sizer parameter on `hf_entry_gated`, a signal-library sizer, or
  `calculate_trade_value` in a strategy.
- **The bar:** sizing levers so far traded return for drawdown rather than improving the
  ratio (S4; V11: −10.6 points CAGR for −12.3 points of drawdown).
- **Usually already here:** volatility targeting (RK22), ATR sizing (RK67), fractional
  Kelly (RK134, C-S2), conformal sizing (RK127, RK132), volatility-managed factors (RK54).
- **Search with:** position sizing out-of-sample, volatility-managed portfolios, Kelly
  drawdown, risk budgeting, averaging down, dollar-cost averaging evidence.
- **Excluded:** margin borrowing beyond what a leveraged ETF holds.

## 4. Regime (`regime_filter`)

- **Now:** NATR(10) against its trailing 100-session median, on the fund's or QQQ's bars
  (L15), with a regime exit; RSP uses PLUS_DM / ADOSC votes. `tools/leverage_stepdown.py`
  also offers `turbulence`, trend methods and `lppls`; `rk102_hmm` is a built HMM gate.
- **Plugs in as:** the trigger for `lots_to_liquidate` with `allow_signal_exit`, a
  `--regime` option, or a gate.
- **The bar:** NATR regimes reached Calmar 1.30-1.40 on the TQQQ grid where direction
  regimes reached 0.06-0.63 (L1). A challenger must beat NATR on causal signals; flip
  costs (L7) and calm re-entry inside a bear (L8, L12) are where NATR loses.
- **Usually already here:** V17 / N5 (NATR), HMM and mixtures (RK102, C-R3), Bayesian
  changepoint (RK104), EVT tail governor (RK130), GARCH bands (RK195), turbulence (A2, `--regime turbulence`),
  10-month MA (RK17), LPPLS.
- **Search with:** regime switching allocation out-of-sample, volatility regime timing,
  changepoint detection equity, crash prediction, market turbulence.

## 5. Allocation (`allocator`)

- **Now:** one fund per book (TQQQ, or RSP). Rotation (`tools/rotation.py`: X2, X3, HRP)
  and `tools/portfolio_book.py` (53 allocators) are built but unmeasured and backtest
  only; the engine trades one symbol (a portfolio-level book needs roadmap work). SOXL on
  the market's regime (L15) is an open lead.
- **Plugs in as:** an allocator in `research/strategies/allocator_library.py`, a rotation
  mode, or a sleeve beside the grid.
- **The bar:** none measured yet, so the first useful result is any rotation measured
  against QQQ buy-and-hold and the grid alone, on corrections and 2022.
- **Usually already here:** dual momentum (RK3), cross-sectional and sector momentum (RK7,
  RK19), Faber TAA (RK17, C-E2), HRP (RK56, A5), minimum variance (RK60), risk parity
  (RK61), Keller-Keuning 13612W (mentioned on the ETF-rotation concept pages).
- **Search with:** tactical asset allocation, ETF rotation out-of-sample, leveraged ETF
  allocation, trend following drawdown, defensive asset allocation.
- **Excluded:** short legs, inverse and volatility ETFs, managed-futures ETFs.

## 6. Risk overlay (`risk_overlay`)

- **Now:** the drawdown throttle (V11, RK23); Daily Harvest's drawdown floor; the risk
  governor (an outside-data 4-of-5 buy-pause, which helped only the reserve book); the
  nightly LLM risk report, advisory because no lever passed its gate; account caps.
- **Plugs in as:** a book-level rule on the book's own state (`portfolio_state`), pausing
  buys or scaling size; never selling below cost except through the regime exit.
- **The bar:** V11's trade-off above; the risk report's levers all failed their gate.
- **Usually already here:** drawdown governor (RK23, Grossman-Zhou), EVT governor (RK130),
  conformal bounds (RK127, RK132), concentrated-exposure risk (C-E4).
- **Search with:** drawdown control, CPPI / portfolio insurance, maximum drawdown
  constraint, time-varying risk budget, systemic risk early warning.

## 7. Execution and session (`execution`)

- **Now:** resting limit orders at grid levels in the regular session; Fidelity trades
  whole shares, Alpaca paper accounts the rest. Warehouse backtests fill at the level with
  zero cost; the engine's fill models are `level`, `open_or_level` and `causal`. Extended
  hours are blocked on capturing Fidelity's order ticket.
- **Plugs in as:** order type and timing in the live loop; cost and fill assumptions in
  backtests. Changes cost, not exposure.
- **The bar:** costs are small at this size; an execution rule matters mainly if it
  changes which grid levels fill (the open, the close, gaps).
- **Usually already here:** TWAP (RK363), Almgren-Chriss (RK366), liquidity-aware
  execution (RK244), arrival-price limit vs market (its page), VWAP (RK150), leveraged-ETF
  end-of-day rebalancing flows (C-MS6, Cheng & Madhavan 2009).
- **Search with:** limit order fill probability, closing auction, market-on-close,
  leveraged ETF rebalancing flows, intraday liquidity pattern, ETF transaction costs.

## 8. Information (`forecaster`, inputs other rules consume)

- **Now:** the fund's bars; about 170 outside series (FRED, the VIX family); the morning
  Chronos-2 forecast (no direction skill); the nightly risk report. TQQQ's option chain
  has been captured every trading day by the Fidelity bridge since extension 0.8.0, and
  is testable once months of it exist.
- **Plugs in as:** an input to a regime, gate, sizer or overlay; never as a position in
  options.
- **The bar:** outside data helped only as a buy-pause on the reserve book, and not Daily
  Ultimate at all (the risk-governor study).
- **Usually already here:** dealer gamma imbalance (C-RJ1, Baltussen et al. 2021),
  VIX-regime equity exposure (RK21, V12), VIX term structure rules, news sentiment
  (RK293), macro surprises (RK211).
- **Search with:** option-implied skewness predicts returns, variance risk premium
  predictability, implied volatility term structure timing, put-call ratio, gamma
  exposure, sentiment index returns.
- **Excluded:** trading options, VIX futures or volatility ETPs. The information is in
  scope; the instruments are not.

## 9. Coverage today

```bash
python tools/algorithm_index.py query --role exit_rule          # and each role above
python tools/algorithm_index.py query --role sizer --fit worth_testing candidate
```

On 2026-12-03 the 150 algorithm pages held 65 allocators, 51 entry gates, 51 signals, 48
forecasters, 30 sizers, 29 regime filters, 9 risk overlays, 8 entry levels, 7 execution
rules and 4 exit rules. Thin roles where the lessons say decisions matter (exits, risk
overlays, regime challengers) are the best places to search.
