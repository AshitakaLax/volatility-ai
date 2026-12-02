# Roles: how an algorithm influences the outcome, and where it plugs in

An algorithm changes a result through exactly a few channels: when the book is exposed,
how big each position is, the price it buys at, when it sells, how capital splits across
assets, and what execution costs. The `roles` vocabulary (`docs/algorithms/schema.yaml`)
names those channels. This file says, for each role:

- what it does to return, drawdown and turnover;
- how it meets this repository's machinery and the no-loss guard;
- how to run it here;
- how to evaluate it.

## Contents

1. The book it acts on
2. Each role
3. Utilization patterns
4. Constraints that always apply

## 1. The book it acts on

The champion is a dip-accumulation grid on TQQQ (`hf_local_reference` / `hf_entry_gated`).
It buys fixed-dollar lots on each small pullback from a local reference and sells each lot
only at its own profit target. `engine/trading/no_loss_guard.py` refuses any sale below
cost basis. The single exception is a strategy's regime exit: `lots_to_liquidate` with
`execution.allow_signal_exit`.

So the grid's edge is harvesting volatility, and its risk is inventory bought in a
decline (`docs/research/ultimate-algorithm.md`, lessons L2 and L5). The most important
measured lessons for judging a new component:

- **L1.** Regime on volatility magnitude, not direction. Trend switches liquidate near
  lows and re-enter near highs.
- **L3.** Entry gates are refinements: ±0.5pp CAGR on most funds.
- **L4.** Shrinking lots as drawdown deepens scales return and drawdown together.
- **L7.** Every regime flip costs; debounce helps.
- **L14.** Never execute the regime exit at the flip session's open.
- **L15.** Take the regime from the market (QQQ), not from the leveraged instrument.
- **L16.** The regime design pays on leveraged ETFs; on unleveraged ones it halves return
  and drawdown together.

## 2. Each role

### `signal`: a directional view traded on its own

- **Acts on**: exposure timing for one asset (long / flat, or long / short where shorts
  are allowed).
- **Effect**: return and drawdown both move with time in market; timing skill shows as a
  better Calmar than an exposure-matched null.
- **Here**: as published, usually long/short; the in-scope form is long-or-cash. Wire
  it as a regime (below) or a gate to use it on the grid.
- **Evaluate**: `exposure` mode, decision = 1 long, 0 cash. Pass the long/short form only
  with `--allow-short`, as a compatibility check.

### `regime_filter`: switch a whole strategy on and off

- **Acts on**: the entire book's exposure. Turning off can **liquidate** lots through
  the regime exit, realising losses.
- **Effect**: cuts drawdown when it turns off early in a decline. It costs return through
  late re-entry and every whipsaw (L7), and the liquidation itself costs money.
- **Here**:
  - `research/strategies/natr_regime.py` (the volatility regime, V17/N5);
  - `research/strategies/trend_regimes.py` (`TREND_METHODS`: macd, awesome, psar,
    heikin_ashi, sma; plus `debounce` and `apply_lag`);
  - `research/strategies/regime_sleeve_sizing.py` (calm / turbulent sleeves, N6);
  - `research/strategies/ultimate_sizing.py` (the Ultimate family's regime exit).
- **Commands**: `python -m tools.leverage_stepdown --regime <natr|turbulence|macd|awesome|psar|heikin_ashi|sma|lppls>`
  and `python -m tools.rotation --mode defensive`. A new regime becomes selectable by
  adding a `*_risk_on(daily) -> Series` function and its name to `TREND_METHODS`.
- **Evaluate**: `exposure` mode with the risk-on flag as the decision. The standalone
  harness shows whether the flag carries information. Only the engine layer shows the
  liquidation cost on the grid.

### `entry_gate`: pause or permit another strategy's buys

- **Acts on**: whether the grid may open new lots now. It **never sells**.
- **Effect**: fewer lots bought into declines means less inventory, a shallower
  drawdown and less harvest. A gate that is shut too often starves the grid.
- **Here**: `research/strategies/signal_library.py` components with kind `gate`, each
  selectable as `rk<N>_<signal>` (`research/strategies/library_sizing.py`) on top of
  `hf_entry_gated`; `hf_signal_gated` also carries several as gates. `signal_params`
  ("k=v,k=v") tunes one. A signal that reads a CSV needs its file passed there
  (`path=FILE.csv`), or the run stops with what to supply.
- **Evaluate**:
  - *Standalone*: `exposure` mode with decision = 1 when the gate is open. This tests
    whether open days have better forward returns than random days with the same open
    share, which is the gate's information.
  - *Engine*: the strategy id against the same config with `signal: off`. Only this
    measures the effect on the grid's inventory.

### `sizer`: scale each position

- **Acts on**: size, not timing. A multiplier on each new lot, or a target exposure
  fraction.
- **Effect**: scales return and drawdown together unless the multiplier is informative.
  Volatility targeting is the measured exception (+13pp, `vol_scale_exponent`). Sizing
  down in a drawdown changes size, not shape (L4).
- **Here**:
  - signal_library components with kind `sizer`;
  - `vol_scale_exponent`, `dd_throttle_*` and `implied_vol_exponent` on the HF strategies;
  - `research/strategies/position_sizing.py`;
  - `research/strategies/risk_governor.py`.
- **Evaluate**: `exposure` mode with decision = the multiplier and `--max-exposure`
  above 1 if it levers up. A constant multiplier has no timing, so the harness reports
  `negligible`: its effect is leverage alone.

### `entry_level`: move the buy price

- **Acts on**: where buys trigger. signal_library kind `level` moves the grid's buy level
  down, never above the champion's own (for example `rk274_avellaneda_stoikov`).
- **Effect**: deeper buy levels mean fewer, cheaper lots and fewer round trips.
- **Evaluate**: engine layer only. A level has no standalone exposure analogue, so say so
  rather than forcing one.

### `exit_rule`: decide when and how much to sell

- **Acts on**: exit timing. Under the no-loss guard, an exit can only sell at or above
  cost, except through the regime exit.
- **Effect**: earlier targets mean more round trips at smaller gains. Trailing exits let
  winners run. A stop-loss is **excluded** by the owner's rules (roadmap §10).
- **Here**:
  - `research/composition/exits.py`;
  - the buy × sell composition (`strategy_id: composed`, params
    `{buy: {id, params}, sell: {id, params}}`;
    `docs/research/buy-sell-composition.md`);
  - `tools/sweep_composed.py`.
- **Evaluate**: engine layer (composition). Standalone only as a long-or-cash rule:
  enter by a neutral rule, exit by this one.

### `allocator`: weights across several assets

- **Acts on**: cross-asset weights.
- **Effect**: diversification and rotation change the drawdown path most; return
  depends on the assets chosen.
- **Here**: `research/strategies/allocators.py` and `allocator_library.py`, run by
  `research/strategies/portfolio_book.py` through
  `python -m tools.portfolio_book --allocator <name> --universe A B C`. It is a backtest
  only: the live engine trades one symbol per deployment (roadmap §1). Allocators that
  read fundamentals, events, deals, NAVs, macro or dividends need
  `--data name=FILE.csv` (roadmap §4).
- **Evaluate**: `allocator` mode over the spread. Baseline: equal weight. Null: the
  weight history circularly shifted.

### `risk_overlay`: book-level de-risking from the book's own state

- **Acts on**: exposure or buying power as a function of the book's drawdown, exposure
  or a nightly report.
- **Here**:
  - `research/strategies/risk_governor.py`;
  - `research/risk_overlay/`, with `engine/core/risk_overlay.py` (the nightly report:
    it only takes risk away);
  - `dd_throttle_*`.
- **Evaluate**: these are path-dependent: the decision depends on the strategy's own
  equity. In the standalone harness, approximate with the asset's own drawdown, say so,
  and rely on the engine layer.

### `forecaster`: produce an estimate others consume

- **Acts on**: nothing directly. It supplies a volatility forecast, a covariance matrix,
  a regime probability or a return distribution to a sizer, allocator or regime.
- **Effect**: through its consumer only.
- **Evaluate**: through the simplest consumer. A volatility forecast becomes a vol-target
  sizer; a covariance estimate becomes minimum-variance weights; a probability becomes a
  threshold regime. Compare it against the naive input (trailing realized volatility,
  sample covariance). Report forecast accuracy (QLIKE, MSE or hit rate) alongside.

### `execution`: how orders are placed

- **Acts on**: cost and fill quality, not exposure.
- **Here**:
  - `engine/execution/limit_pricing.py`;
  - `engine/execution/cost_models.py`;
  - `execution.intrabar_fill` (ledger N8).
- **Evaluate**: not with the exposure harness, since its null is meaningless here.
  Measure slippage against arrival price on quotes when they exist (roadmap §2-3).
  Otherwise document it as unmeasured.

### `relative_value`, `market_making`, `options_structure`

These need a short leg, two-sided quoting or options: all out of scope under the owner's
rules (roadmap §11, §14, §12). Evaluate the long-only projection only if it is a
meaningful rule in its own right, such as the long leg of a pair as a mean-reversion
signal. Otherwise document compatibility from the literature and mark
`project_fit: out_of_scope`.

## 3. Utilization patterns

List the ones that apply in the page's "Ways to use it" table:

| Pattern | Typical roles | How, here |
|---|---|---|
| Standalone long-or-cash on an ETF | signal, regime_filter | `tools/algo_eval.py` (research); no live path for a non-grid strategy |
| Regime for the champion grid | regime_filter | `tools/leverage_stepdown.py --regime`, Ultimate family (`ultimate_sizing.py`) |
| Re-entry permission after a regime exit | regime_filter, signal | the Ultimate bear filter (L12); a slow trend rule fits here better than as an exit |
| Buy gate on the grid | entry_gate | `rk<N>_<signal>` on `hf_entry_gated`, `signal_params` |
| Lot sizer | sizer | signal_library sizer; `vol_scale_exponent`; drawdown throttle |
| Buy policy in buy × sell composition | entry_gate, sizer, entry_level | `strategy_id: composed`, `tools/sweep_composed.py --buy <id>` |
| Sell policy in composition | exit_rule | the same, `--sell <id>` |
| Allocator for a multi-ETF book | allocator | `python -m tools.portfolio_book --allocator <name>` |
| Defensive rotation | allocator, regime_filter | `python -m tools.rotation --mode defensive / relative_strength / hrp` |
| Feature for a learned model | forecaster, signal | `research/ml/` features; meta-label (`ml_meta_label`, `cli.py train`) |
| Input to another algorithm | forecaster | e.g. a volatility forecast feeding a sizer |

## 4. Constraints that always apply

- **One place for the no-loss check.** No component may compare a sale with cost basis
  itself: `engine/trading/no_loss_guard.py` is the single place, and a test scans for
  duplicates.
- **`record_tick` fires every bar; `calculate_trade_value` only on a trigger.** A stateful
  component accumulates in `record_tick`.
- **Causal transforms only.** A trailing window, then a shift. External series are lagged
  by their publication delay before an as-of join.
- **Live readiness.** The `rk<N>` ids are backtest-selectable. Trading one live needs
  roadmap §8 (live history replay, resume). Say "backtest only" where that applies.
