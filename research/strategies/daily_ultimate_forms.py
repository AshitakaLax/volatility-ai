"""
Daily Ultimate with three date-keyed research levers, for the market-state
study (docs/research/market-state-signals.md,
tools/probe_market_state_signals.py). Not registered: the probe hands this
class to the sweep in place of DailyUltimateSizing, which it extends.

Each lever is a {session date: value} map built from a signal read at the
previous session's close (market_state_signals.next_session_values):

  lot_mult_by_date    the calm grid's lot is multiplied by the value that
                      session (1.25 a boost, 0.75 a cut). Reversal lots are
                      left alone.
  step_mult_by_date   the calm grid's buy step is multiplied by the value
                      (1.25 = buys 25% further apart).
  tighten_by_date     a fraction f: that session, a calm lot whose gain
                      reaches (1 - f) of its own target, and at least
                      harvest_min_gain, is sold at the market as a profit
                      target. f = 1 takes every lot up harvest_min_gain.

Every sale is still a PROFIT-TARGET sale (the lot's target moved to the
current price, as DailyTakeProfit does), checked by
engine/trading/no_loss_guard.py. Nothing here can sell below cost; the
regime exit is untouched. Maps the strategy's own caution_by_date (a buy
pause) and regime_by_date (a regime) already cover are passed as those.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from engine.core.market_context import MarketContext
from research.strategies.daily_ultimate_sizing import DailyUltimateSizing
from research.strategies.ultimate_sizing import CALM


class DailyUltimateForms(DailyUltimateSizing):
    def __init__(
        self,
        *,
        lot_mult_by_date: Mapping[date, float] | None = None,
        step_mult_by_date: Mapping[date, float] | None = None,
        tighten_by_date: Mapping[date, float] | None = None,
        **params,
    ) -> None:
        super().__init__(**params)
        self._lot_map = dict(lot_mult_by_date or {})
        self._step_map = dict(step_mult_by_date or {})
        self._tighten_map = dict(tighten_by_date or {})
        self._form_day: date | None = None
        self._lot_mult = self._step_mult = 1.0
        self._tighten = 0.0
        self.form_sessions = {"lot": 0, "step": 0, "tighten": 0}
        self.tightened_sales = 0

    def record_tick(self, context: MarketContext) -> None:
        super().record_tick(context)
        minute = context.time_of_day_flag  # below 0 outside the regular session
        if minute < 0:
            return
        day = context.timestamp.date()
        if day == self._form_day:
            return
        self._form_day = day
        self._lot_mult = float(self._lot_map.get(day, 1.0))
        self._step_mult = float(self._step_map.get(day, 1.0))
        self._tighten = float(self._tighten_map.get(day, 0.0))
        self.form_sessions["lot"] += self._lot_mult != 1.0
        self.form_sessions["step"] += self._step_mult != 1.0
        self.form_sessions["tighten"] += self._tighten > 0.0

    def calculate_trade_value(self, context: MarketContext) -> float:
        value = super().calculate_trade_value(context)
        if self.mode == CALM and self._lot_mult != 1.0:
            return value * self._lot_mult
        return value

    def _grid_trigger_level(
        self, context: MarketContext, last_buy_price: float, step: float
    ) -> float:
        if self.mode == CALM and self._step_mult != 1.0:
            step = step * self._step_mult
        return super()._grid_trigger_level(context, last_buy_price, step)

    def wants_lot_retargeting(self) -> bool:
        return self._tighten > 0.0 or super().wants_lot_retargeting()

    def adjust_profit_target(self, lot, context: MarketContext) -> float | None:
        proposed = super().adjust_profit_target(lot, context)
        if self._tighten <= 0.0 or lot.order_id in self._reversal_ids:
            return proposed
        price = float(context.price) * (1 - 1e-9)  # at the market, never above it
        gain = price / lot.buy_price - 1.0
        target = float(lot.profit_target) if proposed is None else float(proposed)
        threshold = max(self.harvest_min_gain, (1.0 - self._tighten) * target)
        if threshold <= gain < target:
            self.tightened_sales += 1
            return gain
        return proposed

    def lots_to_retarget(self, open_lots, context: MarketContext):
        return open_lots if self._tighten > 0.0 else super().lots_to_retarget(open_lots, context)

    def diagnostics(self) -> dict:
        out = super().diagnostics()
        out.update(
            form_lot_sessions=self.form_sessions["lot"],
            form_step_sessions=self.form_sessions["step"],
            form_tighten_sessions=self.form_sessions["tighten"],
            form_tightened_sales=self.tightened_sales,
        )
        return out
