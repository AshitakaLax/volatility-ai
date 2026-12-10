"""The market-state study's research code (docs/research/market-state-signals.md):
research/strategies/market_state_signals.py, market_state_screens.py and
daily_ultimate_forms.py. Every rule must be causal (its value at a session does not
change when later rows are removed), the regime builder must reproduce the
strategy's own NATR regime, and the three levers must act on the calm grid only."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from engine.core.market_context import MarketContext
from research.strategies import market_state_signals as ms
from research.strategies.daily_ultimate_forms import DailyUltimateForms
from research.strategies.daily_ultimate_sizing import DailyUltimateSizing
from research.strategies.gated_local_reference_sizing import NO_BUY_LEVEL
from research.strategies.market_state_screens import SCREENS, exposure
from research.strategies.natr_regime import IncrementalNatrRegime, wilder_natr
from research.strategies.ultimate_sizing import CALM

N = 700


def _bars(n: int = N, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.012, n)))
    open_ = close * np.exp(rng.normal(0, 0.004, n))
    high = np.maximum(open_, close) * np.exp(np.abs(rng.normal(0, 0.006, n)))
    low = np.minimum(open_, close) * np.exp(-np.abs(rng.normal(0, 0.006, n)))
    volume = rng.lognormal(16, 0.4, n)
    idx = pd.bdate_range("2015-01-02", periods=n)
    return pd.DataFrame(
        {"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=idx
    )


def _extras(bars: pd.DataFrame) -> dict:
    idx, n = bars.index, len(bars)
    rng = np.random.default_rng(1)

    def level(mean, sd):
        return pd.Series(np.abs(mean + sd * np.cumsum(rng.normal(0, 0.1, n))), index=idx)

    rv = pd.Series(rng.lognormal(-9, 0.5, n), index=idx)
    e = {
        "vvix": level(90, 5),
        "vix": level(18, 2),
        "skew": level(130, 4),
        "epu": level(120, 20),
        "fsi_funding": pd.Series(rng.normal(0, 0.3, n), index=idx),
        "sofr": level(2, 0.2),
        "dgs3mo": level(2, 0.2),
        "t10y3m": pd.Series(rng.normal(0.3, 0.6, n), index=idx),
        "t10y2y": pd.Series(rng.normal(0.2, 0.5, n), index=idx),
        "nfci": pd.Series(rng.normal(-0.3, 0.3, n), index=idx),
        "anfci": pd.Series(rng.normal(-0.2, 0.3, n), index=idx),
        "move": level(90, 10),
        "tlt": _bars(n, 2)["close"],
        "qqq": bars["close"],
        "qqq_yvolume": bars["volume"],
        "qqq_open": bars["open"],
        "qqq_close": bars["close"],
        "qqq_high": bars["high"],
        "qqq_low": bars["low"],
        "news": pd.Series((rng.random(n) < 0.08).astype(float), index=idx),
        "qqq_n": pd.Series(78.0, index=idx),
        "qqq_rv": rv,
        "spy_rv": rv * 0.8,
        "qqq_rq": rv**2 * rng.lognormal(0, 0.3, n),
        "qqq_bv": rv * 0.95,
        "qqq_jv": rv * 0.05,
        "qqq_s3": pd.Series(rng.normal(0, 1e-6, n), index=idx),
        "qqq_moc_ret": pd.Series(rng.normal(0, 0.002, n), index=idx),
        "qqq_moc_vol": pd.Series(rng.lognormal(13, 0.5, n), index=idx),
        "qqq_spy_nn": pd.Series(rng.lognormal(-10, 0.3, n), index=idx),
        "qqq_spy_mn": pd.Series(rng.lognormal(-11, 0.3, n), index=idx),
        "qqq_spy_m2": pd.Series(rng.lognormal(-9, 0.3, n), index=idx),
    }
    for i, s in enumerate(("XLK", "XLF", "XLV", "XLE", "XLI", "XLY", "XLP", "XLU", "XLB")):
        e[s] = _bars(n, 10 + i)["close"]
    # round 2b inputs
    e.update(
        dcpf3m=level(2.2, 0.2),
        dtb3=level(2.0, 0.2),
        nfci_pit=pd.Series(rng.normal(-0.3, 0.3, n), index=idx),
        nfci_pit_chg4=pd.Series(rng.normal(0, 0.1, n), index=idx),
        nfci_pit_rank52=pd.Series(rng.random(n), index=idx),
        gpr=level(110, 20),
        gpr_threat=level(110, 25),
        bex_ra=level(2.7, 0.2),
        bex_unc=pd.Series(rng.lognormal(-10.8, 0.3, n), index=idx),
        gld=_bars(n, 30)["close"],
        pplt=_bars(n, 31)["close"],
        gcf=_bars(n, 32)["close"],
        plf=_bars(n, 33)["close"],
        qqq_short=pd.Series(rng.uniform(0.3, 0.6, n), index=idx),
    )
    return e


SCREENED = [
    (cid, form)
    for cid in SCREENS
    for form in ("p", "a", "b")
    if cid != "D35"
    and (cid, form) not in {("D11", "b"), ("D16", "b"), ("D20", "a"), ("D39", "b"), ("D42", "a")}
] + [("D40", "c"), ("D46", "c"), ("D46", "d")]


@pytest.mark.parametrize(("cid", "form"), SCREENED)
def test_every_screen_is_causal(cid, form):
    bars = _bars()
    extras = _extras(bars)
    full = exposure(cid, bars, extras, form)
    assert full.notna().sum() > 50, "the rule never warms up on 700 sessions"
    for cut in (420, 555, N - 2):
        part = exposure(
            cid, bars.iloc[: cut + 1], {k: v.iloc[: cut + 1] for k, v in extras.items()}, form
        )
        np.testing.assert_allclose(
            full.iloc[: cut + 1].to_numpy(float),
            part.to_numpy(float),
            equal_nan=True,
            err_msg=f"{cid} form {form} changes at or before session {cut} when later rows go",
        )


def test_the_two_factor_range_model_is_causal():
    bars = _bars(420)
    full = ms.two_factor_range_volatility(bars["high"], bars["low"], min_train=150, refit_every=90)
    cut = 330
    part = ms.two_factor_range_volatility(
        bars["high"].iloc[: cut + 1], bars["low"].iloc[: cut + 1], min_train=150, refit_every=90
    )
    np.testing.assert_allclose(full.iloc[: cut + 1].to_numpy(), part.to_numpy(), equal_nan=True)
    assert full["persistent"].notna().sum() > 200


def test_trailing_quantile_excludes_the_session_itself():
    x = pd.Series(np.arange(300, dtype=float))
    q = ms.trailing_quantile(x, 1.0, window=252)
    assert np.isnan(q.iloc[251]) and q.iloc[252] == 251.0


def test_the_regime_builder_reproduces_the_strategy_regime():
    daily = _bars(900, seed=5)
    incremental = IncrementalNatrRegime(
        period=14, lookback=100, min_hold=5, bear_dd=0.5, bear_window=250
    )
    expected = {}
    for ts, h, lo, c in zip(daily.index, daily["high"], daily["low"], daily["close"], strict=True):
        incremental.observe(ts, float(h), float(lo), float(c))
        if incremental.calm is not None:
            expected[ts.date()] = bool(incremental.calm)
    built = ms.build_regime(wilder_natr(daily, 14), daily["close"])
    assert built == expected
    assert len(built) > 500


def test_regime_modifiers_act_only_where_they_say():
    daily = _bars(900, seed=5)
    natr, close = wilder_natr(daily, 14), daily["close"]
    base = ms.build_regime(natr, close)
    days = sorted(base)
    everywhere = dict.fromkeys(days, False)
    blocked = ms.build_regime(natr, close, reentry_ok=everywhere)
    first_turbulent = next(d for d in days if base[d] is False)
    # once turbulent, a book that may never re-enter stays turbulent
    assert all(blocked[d] is False for d in days if d >= first_turbulent)
    vetoed = ms.build_regime(natr, close, veto=dict.fromkeys(days, True))
    assert not any(vetoed.values())
    held = ms.build_regime(natr, close, keep_calm=dict.fromkeys(days, True))
    first_calm = next(d for d in days if base[d] is True)
    assert all(held[d] for d in days if d >= first_calm)


def test_the_option_expiration_calendar():
    days = pd.DatetimeIndex(
        pd.to_datetime(["2024-03-14", "2024-03-15", "2024-03-18", "2019-04-17", "2019-04-18"])
    )
    cal = ms.opex_calendar(days)
    assert cal.loc["2024-03-15", "opex"] == 1.0 and cal.loc["2024-03-15", "quarterly"] == 1.0
    assert cal.loc["2024-03-14", "opex_next"] == 1.0
    # 2019-04-19, the third Friday, was Good Friday: expiration moved to Thursday
    assert cal.loc["2019-04-18", "opex"] == 1.0 and cal.loc["2019-04-17", "opex_next"] == 1.0


# ---------------------------------------------------------------- the levers

UNIT = {"per_lot_pct": 0.01, "lookback_days": 1.0, "bars_per_day": 390}
DAY, NEXT = date(2024, 1, 2), date(2024, 1, 3)


def _ctx(day: date, minute: int = 0, price: float = 100.0) -> MarketContext:
    ts = pd.Timestamp(f"{day} 14:30", tz="UTC") + pd.Timedelta(minutes=minute)
    return MarketContext(
        timestamp=ts,
        open=price,
        high=price,
        low=price,
        close=price,
        cash=100_000.0,
        equity=100_000.0,
        peak_equity=100_000.0,
        drawdown=0.0,
        open_lot_count=0,
        bar_index=0,
        time_of_day_flag=minute,
    )


def _pair(**maps):
    regime = {DAY: True, NEXT: True}
    plain = DailyUltimateSizing(**UNIT, regime_by_date=regime)
    forms = DailyUltimateForms(**UNIT, regime_by_date=regime, **maps)
    for s in (plain, forms):
        s.record_tick(_ctx(DAY))
    return plain, forms


def test_without_maps_the_forms_class_is_daily_ultimate():
    plain, forms = _pair()
    assert forms.mode == CALM
    assert forms.calculate_trade_value(_ctx(DAY)) == plain.calculate_trade_value(_ctx(DAY))
    assert forms._grid_trigger_level(_ctx(DAY), 100.0, 0.002) == plain._grid_trigger_level(
        _ctx(DAY), 100.0, 0.002
    )


def test_the_lot_and_step_levers_act_on_their_sessions_only():
    plain, forms = _pair(lot_mult_by_date={DAY: 1.25}, step_mult_by_date={DAY: 1.5})
    assert forms.calculate_trade_value(_ctx(DAY)) == pytest.approx(
        1.25 * plain.calculate_trade_value(_ctx(DAY))
    )
    level = forms._grid_trigger_level(_ctx(DAY), 100.0, 0.002)
    assert level != NO_BUY_LEVEL and level < plain._grid_trigger_level(_ctx(DAY), 100.0, 0.002)
    for s in (plain, forms):
        s.record_tick(_ctx(NEXT))
    assert forms.calculate_trade_value(_ctx(NEXT)) == plain.calculate_trade_value(_ctx(NEXT))
    assert forms.diagnostics()["form_lot_sessions"] == 1


def test_tightening_sells_only_at_a_profit_and_only_on_its_sessions():
    _, forms = _pair(tighten_by_date={DAY: 0.25})
    lot = SimpleNamespace(order_id="calm-1", buy_price=100.0, profit_target=0.12)
    assert forms.wants_lot_retargeting()
    sold = forms.adjust_profit_target(lot, _ctx(DAY, price=110.0))  # +10% >= 75% of 12%
    assert sold == pytest.approx(0.10, abs=1e-6)
    kept = forms.adjust_profit_target(lot, _ctx(DAY, price=105.0))  # +5% < 9%
    assert kept is None or kept >= 0.12 - 1e-12
    underwater = forms.adjust_profit_target(lot, _ctx(DAY, price=95.0))
    assert underwater is None or underwater > 0
    forms.record_tick(_ctx(NEXT))
    later = forms.adjust_profit_target(lot, _ctx(NEXT, price=110.0))
    assert later is None or later >= 0.12 - 1e-12


def test_the_two_factor_model_waits_for_a_late_starting_series():
    bars = _bars(420)
    high, low = bars["high"].copy(), bars["low"].copy()
    high.iloc[:120], low.iloc[:120] = np.nan, np.nan  # an input that starts after its index
    out = ms.two_factor_range_volatility(high, low, min_train=150, refit_every=90)
    assert out["persistent"].iloc[: 120 + 150].isna().all()
    assert out["persistent"].iloc[120 + 150 :].notna().all()
