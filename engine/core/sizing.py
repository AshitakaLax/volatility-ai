"""The sizing-strategy PORT: the contract the engine calls, with no
knowledge of any concrete strategy.

--------------------------------------------------------------------
WHY IT LIVES IN core/ AND NOT WITH THE STRATEGIES

This ABC used to sit in research/strategies/size_calculators.py alongside
the concrete strategies that implement it. That meant the two engine
modules which merely CALL a strategy --
engine/execution/live_execution.py and engine/trading/decision_cycle.py --
had to import research.strategies to name the type, so the engine imported
the algorithm library, which imports the engine back. That edge was
part of what kept 10 of src/'s 12 subpackages in a single
strongly-connected component.

The contract is not an algorithm. Engine depends on the port; the
strategies in research/strategies/ and research/ml/ are the adapters that
implement it, and nothing in the engine needs to know they exist --
research/strategies/strategy_registry.py is the one place that does.

size_calculators.py re-exports this name, so the ~28 modules and tests
that do `from research.strategies.size_calculators import SizingStrategy`
keep working unchanged; only the engine imports it from here.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from engine.core.market_context import MarketContext

__all__ = ["SizingStrategy"]


class SizingStrategy(ABC):
    """Target-form sizing-strategy contract (architecture_overview.md
    Section 5.2), as of Task 4.1."""

    # Set by the backtest engine, never by a constructor: see
    # use_prior_bar_trigger. Underscore-prefixed so the controller's
    # strategy-parameter row, built from public attributes, never shows it.
    _trigger_from_prior_bars: bool = False

    def use_prior_bar_trigger(self, enabled: bool) -> None:
        """Compute the trigger level from bars BEFORE the current one.

        Called by optimization_controller under fill_model="intrabar" with
        execution.intrabar_fill="causal", where the level for bar t is
        compared with bar t's LOW: a level that already folded in bar t's
        close would be deciding the bar with its own ending. Under
        fill_model="close" the decision is taken AT the close, so reading
        the close is not lookahead and this is never set.

        The base formula (last_buy_price * (1 - step)) reads no bar data,
        so it needs nothing. A strategy whose level reads state that
        record_tick updated from the current bar must honor the flag --
        see HighFrequencyLocalReferenceSizing._trigger_rolling_high.
        """
        self._trigger_from_prior_bars = bool(enabled)

    def _grid_trigger_level(
        self, context: MarketContext, last_buy_price: float, step: float
    ) -> float:
        """The price AT OR BELOW WHICH a buy triggers.

        Split out from _check_grid_trigger so the level is a value the
        caller can inspect, not just a boolean it can evaluate. The
        intrabar fill model needs exactly that: it compares the level
        against the bar's LOW (did a resting limit order get touched?)
        and fills AT the level, which is impossible to do from a
        boolean alone.

        Recomputing `last_buy_price * (1 - grid_step)` at a call site
        would silently hardcode the DEFAULT formula, and be wrong for any
        strategy overriding the trigger (HighFrequencyLocalReferenceSizing
        measures its pullback from max(last_buy_price, rolling_high),
        not from last_buy_price). Overriding THIS method, rather than
        _check_grid_trigger, is what keeps the close-only and intrabar
        paths agreeing on one definition per strategy.
        """
        return last_buy_price * (1.0 - step)

    def _check_grid_trigger(
        self, context: MarketContext, last_buy_price: float, step: float
    ) -> bool:
        """Default: identical to the pre-Task-4.1 inline check
        (current_price <= last_buy_price * (1 - step)), now expressed
        against context.price and routed through _grid_trigger_level so
        there is one definition of the level per strategy.
        last_buy_price/step aren't part of MarketContext (they're
        grid/backtest state, not market state), so they stay as explicit
        parameters. Overridable per-strategy, though overriding
        _grid_trigger_level is usually the better seam -- see there."""
        return context.price <= self._grid_trigger_level(context, last_buy_price, step)

    def adjust_profit_target(self, lot, context: MarketContext) -> float | None:
        """The profit_target `lot` should now carry, or None to leave it.

        Default: None for every lot, so a strategy that does not
        override this keeps the original fixed-at-entry behavior
        exactly -- no existing strategy, config, or recorded sweep
        result changes because this hook exists.

        Called once per open lot per bar, BEFORE that bar's marketable
        check, by decision_cycle.adjust_open_lot_targets -- which is
        what keeps backtest and live applying it at the same point in
        the sequence rather than in two places that could drift.

        Overriding this cannot make a losing sell possible.
        src/no_loss_guard.py evaluates against buy_price and rejects
        independently of any target; see src/ledger.Lot.retarget.
        Compose src/trailing_target.TrailingTargetPolicy here rather
        than writing peak-tracking by hand.
        """
        return None

    def lots_to_retarget(self, open_lots, context: MarketContext):
        """The open lots adjust_profit_target must be asked about this bar.

        Default: all of them. A strategy that KNOWS which lots can answer
        (the ones it has not seen yet, the ones just part-sold) returns only
        those, in the order given; a book of hundreds of lots is otherwise
        asked lot by lot on every walk, which was most of a simulation's time.

        A lot left out is a promise that adjust_profit_target would return
        None for it and change no state. So a class that overrides
        adjust_profit_target must override this too, or inherit the promise
        its parent made about the parent's rule:
        research/tests/test_lots_to_retarget.py holds every registered
        strategy to that, and to the promise itself.
        """
        return open_lots

    def lots_to_liquidate(self, open_lots, context: MarketContext) -> list:
        """Open lots to close NOW for a reason unrelated to their price.

        Default: empty for every strategy, so this hook existing changes
        nothing. A strategy that overrides it is asking for a signal
        exit -- a trend break, a regime flip -- and such an exit MAY
        realize a loss, which is the whole reason the hook is separate
        from adjust_profit_target (which explicitly cannot).

        That makes this the only hook in the sizing interface capable of
        losing money on purpose, so it is deliberately half a gate:
        `execution.allow_signal_exit` must ALSO be True. A strategy
        overriding this against a default config liquidates nothing --
        see decision_cycle.collect_liquidations, which is where the two
        conditions meet, and src/no_loss_guard.SellReason for why the
        guard still runs on every one of these sells.

        Called once per bar, after adjust_open_lot_targets and before
        the marketable check, by decision_cycle.collect_liquidations --
        the same single-implementation discipline that keeps backtest,
        intrabar replay, and live from drifting apart.

        `open_lots` is a snapshot list, safe to filter. Return a subset
        of it; lots not in the ledger are ignored rather than trusted.

        Each entry is either a lot (sell all of it) or an
        engine.core.exit_policy.ExitOrder naming the lot and how many of
        its shares to sell -- a partial exit. Either way the sale is a
        SIGNAL_EXIT, behind the same two-key gate.
        """
        return []

    def harvest_quantity(self, lot, context: MarketContext) -> float:
        """Shares of `lot` to sell now that it is marketable at its target.

        Default: all of them, which is every sale this system made before
        partial selling existed, so a strategy that does not override this
        sells exactly as it always has.

        Called once per marketable lot per bar, by
        decision_cycle.harvest_orders -- after adjust_profit_target and
        collect_liquidations, so a ladder that moved the lot to its next rung
        this bar answers for that rung. Less than lot.shares sells part of
        the lot at its target; the rest stays open with the same cost basis,
        and adjust_profit_target can move its target before the next sale.
        0 (or less) sells nothing this bar. The answer is shaped by
        exit_policy.sellable_quantity (whole shares where the venue needs
        them), and every sale still goes through no_loss_guard.
        """
        return lot.shares

    def next_lot_tag(self) -> str | None:
        """What the lot about to be bought is for, as the selling side should
        read it (Lot.entry_tag) -- e.g. "reversal" for a capitulation buy that
        exits differently from the grid's. Default None: an untagged lot.

        Asked once per buy, when it is decided (decision_cycle.lot_tag), so a
        strategy answers from the state record_tick left for this bar. The
        tag is persisted with the lot, so a restart does not have to infer
        it from anything else (a target value, say)."""
        return None

    def risk_overlay_exempt(self) -> bool:
        """Whether the buy about to be made is one a risk report's pause does
        not stop (engine/core/risk_overlay.py's `exempt`: "reversal"). Asked
        once per buy, beside next_lot_tag (decision_cycle.overlay_exempt), and
        only when an enforced overlay names the exemption. Default False:
        every buy is the grid's. The Ultimate family answers True in its
        turbulent mode, where every buy is a capitulation reversal lot."""
        return False

    @abstractmethod
    def record_tick(self, context: MarketContext) -> None:
        """Called once per bar in the target execution sequence
        (implementation_task_specs.md "Canonical execution sequence")."""
        ...

    @abstractmethod
    def calculate_trade_value(self, context: MarketContext) -> float:
        """Dollar value to buy at a confirmed grid trigger."""
        ...
