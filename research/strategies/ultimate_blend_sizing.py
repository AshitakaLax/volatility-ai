"""
Ultimate-Blend: two timing signals, one bear gate, one daily exposure target
-- design and evidence in docs/research/ultimate-blend.md.

--------------------------------------------------------------------
WHAT IT HOLDS

Once a session, execute_minute into it, the book moves to

  target = min(1, exposure_scale x (votes + calm)) x gate

each part read at the previous close and between 0 and 1:

  votes  Ultimate-RSP's: the share of PLUS_DM and ADOSC settings that sit
         below their own medians. In after a stretch of weak advances and
         distribution, which is when a rebound is due.
  calm   how low the fund's NATR sits in its own recent history (1 minus its
         percentile rank), averaged over calm_periods x calm_lookbacks.
  gate   Ultimate-URSP's graded bear gate, averaged over three slopes: full
         exposure near the one-year high, none deep under it.

The two signals are in the market at different times -- books on each alone
correlate about 0.4 on 1999-2026 -- so together they earn more for the same
drawdown than either does.

--------------------------------------------------------------------
WHY A RANK, NOT A REGIME

The Ultimate grid family calls the market calm or turbulent by comparing NATR
with its 100-session median. On 2016-2026 that lookback is a spike: moving it
to 150 or 250 sessions cut the reserve book's return from 26% to 12% and 6% a
year. A rank has no threshold to sit on, and the average over lookbacks has no
single one to be lucky with. Every part here is an average for that reason.

--------------------------------------------------------------------
SELLING

A cut sells exactly the excess, newest lot first, splitting the last one
(engine/core/exit_policy.ExitOrder), so the book lands on its target instead
of overshooting by part of a large lot. It is a signal exit, the one sale that
may realise a loss, so it needs execution.allow_signal_exit.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from datetime import date
from itertools import islice

import numpy as np

from engine.core.exceptions import ConfigurationError
from engine.core.exit_policy import ExitOrder, sellable_quantity
from engine.core.market_context import MarketContext
from research.strategies.ultimate_rsp_sizing import RspTimingSignal, UltimateRspSizing, _ints


def _gates(text: str) -> tuple[tuple[float, float], ...]:
    """'0.25/0.5,0.3/0.6' -> ((0.25, 0.5), (0.3, 0.6)): the drawdown a slope
    starts at, and the one it reaches zero at."""
    out = []
    for part in (p for p in str(text).replace(" ", "").split(",") if p):
        try:
            start, full = (float(x) for x in part.split("/"))
        except ValueError:
            raise ConfigurationError(
                f"bear_gates must look like '0.25/0.5,0.3/0.6', got {text!r}"
            ) from None
        if not 0.0 <= start < full < 1.0:
            raise ConfigurationError(f"bear_gates: need 0 <= start < full < 1, got {part!r}")
        out.append((start, full))
    if not out:
        raise ConfigurationError("bear_gates is empty")
    return tuple(out)


class BlendSignal(RspTimingSignal):
    """The target above, session by session, on the closes RspTimingSignal
    already collects."""

    def __init__(
        self,
        *,
        calm_periods: tuple[int, ...],
        calm_lookbacks: tuple[int, ...],
        bear_window: int,
        bear_gates: tuple[tuple[float, float], ...],
        exposure_scale: float,
        **votes,
    ) -> None:
        super().__init__(**votes)
        self.calm_periods, self.calm_lookbacks = calm_periods, calm_lookbacks
        self.bear_gates, self.exposure_scale = bear_gates, exposure_scale
        self._atr: dict[int, float | None] = dict.fromkeys(calm_periods)
        self._natr = {p: deque(maxlen=max(calm_lookbacks)) for p in calm_periods}
        self._closes: deque = deque(maxlen=bear_window)
        self.vote = self.calm = self.gate = None

    @property
    def history_sessions(self) -> int:
        calm = max(self.calm_periods) - 1 + max(self.calm_lookbacks)
        return max(super().history_sessions, calm, self._closes.maxlen)

    def _close_session(self) -> None:
        self._observe_range()
        self._closes.append(self._c)
        super()._close_session()  # sets target to the votes' share
        self.vote, self.calm = self.target, self._calmness()
        under = 1.0 - self._closes[-1] / max(self._closes)
        slopes = [(full - under) / (full - start) for start, full in self.bear_gates]
        self.gate = sum(min(1.0, max(0.0, s)) for s in slopes) / len(slopes)
        self.target = min(1.0, self.exposure_scale * (self.vote + self.calm)) * self.gate

    def _observe_range(self) -> None:
        """NATR's true range and Wilder average, each period's from its first
        session; a value counts once `period` sessions are in it."""
        true_range = self._h - self._l
        if self._closes:
            prev = self._closes[-1]
            true_range = max(true_range, abs(self._h - prev), abs(self._l - prev))
        for p in self.calm_periods:
            atr = self._atr[p]
            self._atr[p] = true_range if atr is None else atr + (true_range - atr) / p
            if self._sessions >= p - 1 and self._c > 0:
                self._natr[p].append(self._atr[p] / self._c)

    def _calmness(self) -> float:
        """1 minus NATR's percentile rank, averaged; 0 for a lookback that has
        not filled, so the book under-invests until it can read it."""
        total = 0.0
        for p in self.calm_periods:
            values = self._natr[p]
            for lookback in self.calm_lookbacks:
                if len(values) < lookback:
                    continue
                window = np.fromiter(islice(values, len(values) - lookback, None), float, lookback)
                below = np.count_nonzero(window < window[-1])
                ties = np.count_nonzero(window == window[-1])
                total += 1.0 - (below + (ties + 1) / 2) / lookback
        return total / (len(self.calm_periods) * len(self.calm_lookbacks))


class UltimateBlendSizing(UltimateRspSizing):
    """The daily exposure book on BlendSignal's target: see the module docstring."""

    def __init__(
        self,
        pd_periods: str = "14,21,42",
        pd_lookbacks: str = "100,250",
        ad_params: str = "3/10,5/20,10/40",
        ad_lookbacks: str = "100,250",
        pd_weight: float = 0.5,
        calm_periods: str = "10,20",
        calm_lookbacks: str = "120,250",
        bear_window: int = 250,
        bear_gates: str = "0.25/0.5,0.3/0.6,0.35/0.55",
        exposure_scale: float = 1.0,
        execute_minute: int = 60,
        rebalance_band: float = 0.10,
        max_exposure: float = 1.0,
        cash_buffer: float = 0.005,
        whole_shares: bool = False,
        exposure_by_date: Mapping[date, float] | None = None,
    ) -> None:
        if bear_window < 2:
            raise ConfigurationError(f"bear_window must be >= 2, got {bear_window}")
        if not 0.0 < exposure_scale <= 4.0:
            raise ConfigurationError(f"exposure_scale must be in (0, 4], got {exposure_scale}")
        super().__init__(
            pd_periods=pd_periods,
            pd_lookbacks=pd_lookbacks,
            ad_params=ad_params,
            ad_lookbacks=ad_lookbacks,
            pd_weight=pd_weight,
            execute_minute=execute_minute,
            rebalance_band=rebalance_band,
            max_exposure=max_exposure,
            cash_buffer=cash_buffer,
            exposure_by_date=exposure_by_date,
        )
        self.whole_shares = bool(whole_shares)
        if self._signal is not None:
            votes = self._signal
            self._signal = BlendSignal(
                calm_periods=_ints(calm_periods, "calm_periods"),
                calm_lookbacks=_ints(calm_lookbacks, "calm_lookbacks"),
                bear_window=int(bear_window),
                bear_gates=_gates(bear_gates),
                exposure_scale=float(exposure_scale),
                pd_periods=votes.pd_periods,
                pd_lookbacks=votes.pd_lookbacks,
                ad_params=votes.ad_params,
                ad_lookbacks=votes.ad_lookbacks,
                pd_weight=votes.pd_weight,
            )

    def calculate_trade_value(self, context: MarketContext) -> float:
        value = super().calculate_trade_value(context)
        if not self.whole_shares or value <= 0:
            return value
        price = float(context.price)
        shares = int(value / price + 1e-9)
        # A hair over the shares' cost, so dividing by the price again gives them.
        return shares * price * (1 + 1e-9)

    def lots_to_liquidate(self, open_lots, context: MarketContext) -> list:
        if self._gap >= 0 or not open_lots:
            return []
        if self.target is not None and min(self.target, self.max_exposure) == 0.0:
            return list(open_lots)
        left = -self._gap * self._equity / float(context.close)
        orders = []
        for lot in reversed(list(open_lots)):
            quantity = sellable_quantity(
                min(left, float(lot.shares)), float(lot.shares), whole_shares=self.whole_shares
            )
            if quantity <= 0:
                break
            orders.append(ExitOrder(lot, quantity))
            left -= quantity
            if left <= 0:
                break
        return orders

    def diagnostics(self) -> dict:
        out = super().diagnostics()
        if self._signal is not None:
            out.update(
                ultimate_blend_votes=self._signal.vote,
                ultimate_blend_calm=self._signal.calm,
                ultimate_blend_gate=self._signal.gate,
            )
        return out


__all__ = ["BlendSignal", "UltimateBlendSizing"]
