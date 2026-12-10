"""
Causal daily market-state signals from the 2026-12-05 discovery batch
(docs/algorithms/discovery/2026-12-05-volatility-round2-review/, ledger
section 8D, D9-D46), and the regime builder their regime forms run on.

Research code: nothing registered imports it. The screen adapters
(docs/algorithms/evals/<slug>/signal.py) and the engine study
(tools/probe_market_state_signals.py) both call these functions, so the
two layers test one implementation.

--------------------------------------------------------------------
POINT IN TIME

Every function takes series indexed by session date (a DatetimeIndex, one
row per session) and returns a series on the same index whose value at D
uses rows up to and including D only: the reading at D's close. Rolling
thresholds are trailing (`trailing_quantile` excludes D itself, so a
spike is compared with the year before it). Outside series are read on the
stamps research/ml/sources.py writes, which already carry their
publication lag: a value stamped D is known at D's close.

Nothing here lags a decision. The screen's harness trades a decision at
the next session; the engine study keys each flag to the next session
(`next_session_map`). research/tests/test_market_state_signals.py checks
truncation invariance for every rule: the value at D does not change when
rows after D are removed.

--------------------------------------------------------------------
THE REGIME BUILDER

`build_regime` is IncrementalNatrRegime's flag (natr_regime.py) as a
function of a precomputed daily measure: calm for session D+1 when the
measure at D's close is below the median of its last `lookback` values,
ANDed with the bear filter on the fund's closes, the first `skip` sessions
flagless, debounced by `min_hold`. With the measure set to NATR(14) it
reproduces the class date for date (tested). Four modifiers, each a
{session: value} map keyed by the session it applies to:

  reentry_ok    a turbulent book may turn calm only on sessions marked True
  veto          the raw reading is forced turbulent (a regime-exit trigger)
  keep_calm     a calm book ignores a turbulent raw reading (a flip veto)
  reentry_run   on marked sessions, turning calm needs that many raw-calm
                readings in a row
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Mapping
from datetime import date, timedelta

import numpy as np
import pandas as pd

NY = "America/New_York"


# ----------------------------------------------------------------- helpers


def trailing_quantile(x: pd.Series, q: float, window: int = 252) -> pd.Series:
    """The q-quantile of the `window` values BEFORE each row (the row itself
    excluded); NaN until `window` earlier values exist."""
    return x.shift(1).rolling(window, min_periods=window).quantile(q)


def above(x: pd.Series, threshold: pd.Series) -> pd.Series:
    """1.0 where x > threshold, 0.0 where not, NaN where either is NaN."""
    out = (x > threshold).astype(float)
    return out.where(x.notna() & threshold.notna())


def below(x: pd.Series, threshold: pd.Series) -> pd.Series:
    out = (x < threshold).astype(float)
    return out.where(x.notna() & threshold.notna())


def hold_on(flag: pd.Series, sessions: int) -> pd.Series:
    """A flag that stays raised for `sessions` sessions from each trigger
    (the trigger's own session included)."""
    raw = flag.fillna(0.0)
    held = raw.rolling(sessions, min_periods=1).max()
    return held.where(flag.notna() | (held > 0))


def log_returns(close: pd.Series) -> pd.Series:
    return np.log(close.astype(float)).diff()


def asof_sessions(series: pd.Series, sessions: pd.DatetimeIndex) -> pd.Series:
    """The latest value stamped on or before each session's date."""
    s = series.copy()
    s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
    s = s[~s.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(sessions).tz_localize(None).normalize()
    return s.reindex(s.index.union(idx)).ffill().reindex(idx).set_axis(sessions)


# ----------------------------------------------------- intraday measures


def regular_session(minute_bars: pd.DataFrame) -> pd.DataFrame:
    ny = minute_bars.index.tz_convert(NY)
    minutes = ny.hour * 60 + ny.minute
    out = minute_bars[(minutes >= 570) & (minutes < 960)].copy()
    out.index = out.index.tz_convert(NY)
    return out


def session_ohlcv(minute_bars: pd.DataFrame) -> pd.DataFrame:
    """Regular-session daily OHLCV, indexed by naive session date."""
    reg = regular_session(minute_bars)
    day = reg.index.tz_localize(None).normalize()
    out = reg.groupby(day).agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    )
    out.index.name = "date"
    return out


def five_minute_returns(minute_bars: pd.DataFrame) -> pd.Series:
    """Regular-session 5-minute log returns, the first of each session
    measured from its opening print; indexed by NY timestamp."""
    reg = regular_session(minute_bars)
    bucket = reg.index.floor("5min")
    close5 = reg["close"].groupby(bucket).last()
    day5 = close5.index.tz_localize(None).normalize()
    lp = np.log(close5.astype(float))
    r = lp.groupby(day5).diff()
    first = ~pd.Series(day5, index=close5.index).duplicated().to_numpy()
    day = reg.index.tz_localize(None).normalize()
    opens = np.log(reg["open"].astype(float).groupby(day).first())
    r.iloc[first] = lp.iloc[first].to_numpy() - opens.reindex(day5[first]).to_numpy()
    return r


def intraday_measures(minute_bars: pd.DataFrame) -> pd.DataFrame:
    """Per session, from 5-minute returns: n, rv, rq, bv, jv, s3 (sum of
    cubes), rsk; and from the minute bars the closing-auction window: moc_ret
    (log of the close over the 15:55 bar's open) and moc_vol (volume of the
    last five minutes) beside the session's volume."""
    r = five_minute_returns(minute_bars).dropna()
    day = r.index.tz_localize(None).normalize()
    lag = r.groupby(day).shift(1)
    frame = pd.DataFrame(
        {
            "r2": r**2,
            "r3": r**3,
            "r4": r**4,
            "bp": (r.abs() * lag.abs()),
        },
        index=r.index,
    )
    g = frame.groupby(day)
    n = g["r2"].count().astype(float)
    out = pd.DataFrame(
        {
            "n": n,
            "rv": g["r2"].sum(),
            "rq": n / 3.0 * g["r4"].sum(),
            "bv": (math.pi / 2.0) * n / (n - 1.0) * g["bp"].sum(min_count=1),
            "s3": g["r3"].sum(),
        }
    )
    out["jv"] = (out["rv"] - out["bv"]).clip(lower=0.0)
    out["rsk"] = np.sqrt(out["n"]) * out["s3"] / out["rv"] ** 1.5
    reg = regular_session(minute_bars)
    mday = reg.index.tz_localize(None).normalize()
    minute = reg.index.hour * 60 + reg.index.minute
    last5 = reg[minute >= 955]
    l5day = last5.index.tz_localize(None).normalize()
    moc = pd.DataFrame(
        {
            "moc_open": last5["open"].groupby(l5day).first(),
            "moc_close": last5["close"].groupby(l5day).last(),
            "moc_vol": last5["volume"].groupby(l5day).sum(),
        }
    )
    out["moc_ret"] = np.log(moc["moc_close"] / moc["moc_open"])
    out["moc_vol"] = moc["moc_vol"]
    out["day_vol"] = reg["volume"].groupby(mday).sum()
    out.index.name = "date"
    return out


def semibeta_sums(asset_minutes: pd.DataFrame, market_minutes: pd.DataFrame) -> pd.DataFrame:
    """Per session, the realized-semibeta sums of Bollerslev, Patton &
    Quaedvlieg (2022) on matched 5-minute returns: nn = sum r_i^- r_m^-,
    mn = -sum r_i^+ r_m^-, m2 = sum r_m^2."""
    ri = five_minute_returns(asset_minutes)
    rm = five_minute_returns(market_minutes)
    both = pd.concat({"i": ri, "m": rm}, axis=1).dropna()
    day = both.index.tz_localize(None).normalize()
    neg_i, pos_i = both["i"].clip(upper=0.0), both["i"].clip(lower=0.0)
    neg_m = both["m"].clip(upper=0.0)
    out = pd.DataFrame(
        {
            "nn": (neg_i * neg_m).groupby(day).sum(),
            "mn": -(pos_i * neg_m).groupby(day).sum(),
            "m2": (both["m"] ** 2).groupby(day).sum(),
        }
    )
    out.index.name = "date"
    return out


# ------------------------------------------------------------ forecasters


def _ols(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    return coef


def har_design(rv: pd.Series, rq: pd.Series | None = None) -> pd.DataFrame:
    """HAR regressors at each session: rv_d, the 5- and 22-session means
    (each including the session), and with `rq` the HARQ interaction
    sqrt(rq_d) * rv_d (Bollerslev, Patton & Quaedvlieg 2016)."""
    x = pd.DataFrame(
        {
            "const": 1.0,
            "d": rv,
            "w": rv.rolling(5, min_periods=5).mean(),
            "m": rv.rolling(22, min_periods=22).mean(),
        },
        index=rv.index,
    )
    if rq is not None:
        x["dq"] = np.sqrt(rq) * rv
    return x


def har_forecast(
    rv: pd.Series,
    rq: pd.Series | None = None,
    horizon: int = 1,
    min_train: int = 250,
    refit_every: int = 21,
) -> pd.Series:
    """Causal HAR(Q) forecast, made at each session's close, of the mean
    rv over the next `horizon` sessions. OLS on every (regressors, target)
    pair whose target was complete by the refit session (expanding), refit
    every `refit_every` sessions; forecasts are clipped to the range of
    the targets the fit saw (BPQ's "insanity filter")."""
    x = har_design(rv, rq)
    target = rv[::-1].rolling(horizon, min_periods=horizon).mean()[::-1].shift(-1)
    xs, ys = x.to_numpy(float), target.to_numpy(float)
    ok_x = np.isfinite(xs).all(axis=1)
    out = np.full(len(rv), np.nan)
    coef = lo = hi = None
    for t in range(len(rv)):
        if t % refit_every == 0 or coef is None:
            usable = np.arange(len(rv)) <= t - horizon  # target known by t
            m = usable & ok_x & np.isfinite(ys)
            if m.sum() >= min_train:
                coef = _ols(xs[m], ys[m])
                lo, hi = float(np.min(ys[m])), float(np.max(ys[m]))
        if coef is not None and ok_x[t]:
            out[t] = float(np.clip(xs[t] @ coef, lo, hi))
    return pd.Series(out, index=rv.index)


def _kalman_2f(y: np.ndarray, p: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """Log-likelihood and filtered (v1, v2) of the two-factor model
    y = mu + v1 + v2 + e, v_j' = rho_j v_j + s_j u_j."""
    mu, r1, r2, s1, s2, se = p
    a1 = a2 = 0.0
    p11 = s1 * s1 / max(1e-9, 1 - r1 * r1)
    p22 = s2 * s2 / max(1e-9, 1 - r2 * r2)
    p12 = 0.0
    ll = 0.0
    v1 = np.empty(len(y))
    v2 = np.empty(len(y))
    for t, obs in enumerate(y):
        f = p11 + p22 + 2 * p12 + se * se
        err = obs - mu - a1 - a2
        ll += -0.5 * (math.log(2 * math.pi * f) + err * err / f)
        k1, k2 = (p11 + p12) / f, (p12 + p22) / f
        a1, a2 = a1 + k1 * err, a2 + k2 * err
        q11 = p11 - k1 * (p11 + p12)
        q12 = p12 - k1 * (p12 + p22)
        q22 = p22 - k2 * (p12 + p22)
        v1[t], v2[t] = a1, a2
        a1, a2 = r1 * a1, r2 * a2
        p11 = r1 * r1 * q11 + s1 * s1
        p22 = r2 * r2 * q22 + s2 * s2
        p12 = r1 * r2 * q12
    return ll, v1, v2


def _fit_2f(y: np.ndarray, start: np.ndarray | None) -> np.ndarray:
    from scipy.optimize import minimize

    sd = float(np.std(y)) or 0.1

    def unpack(z):
        return np.array(
            [
                z[0],
                0.999 * math.tanh(z[1]),
                0.999 * math.tanh(z[2]),
                math.exp(z[3]),
                math.exp(z[4]),
                math.exp(z[5]),
            ]
        )

    def pack(p):
        return np.array(
            [
                p[0],
                math.atanh(p[1] / 0.999),
                math.atanh(p[2] / 0.999),
                math.log(p[3]),
                math.log(p[4]),
                math.log(p[5]),
            ]
        )

    if start is None:
        start = np.array([float(np.mean(y)), 0.97, 0.3, 0.15 * sd, 0.5 * sd, 0.5 * sd])
    res = minimize(
        lambda z: -_kalman_2f(y, unpack(z))[0],
        pack(start),
        method="L-BFGS-B",
        options={"maxiter": 300},
    )
    p = unpack(res.x)
    if p[2] > p[1]:  # keep factor 1 the persistent one
        p = np.array([p[0], p[2], p[1], p[4], p[3], p[5]])
    return p


def two_factor_range_volatility(
    high: pd.Series,
    low: pd.Series,
    min_train: int = 250,
    refit_every: int = 63,
    window: int | None = None,
) -> pd.DataFrame:
    """Alizadeh, Brandt & Diebold (2002): the log range ln(ln(H/L)) as the
    observation of a persistent and a transient AR(1) volatility factor.
    Parameters are fitted by maximum likelihood on sessions up to each
    refit (expanding, or the last `window`), and the filter run with them
    gives each later session's factors from data through its close.
    Columns: persistent (mu + v1), transient (v2)."""
    rng = np.log(np.log(high.astype(float) / low.astype(float)).clip(lower=1e-6))
    y = rng.to_numpy(float)
    n = len(y)
    persistent = np.full(n, np.nan)
    transient = np.full(n, np.nan)
    params = None
    # Sessions are counted from the first observed range: a series that
    # starts later than its index (an outside input aligned to an older
    # asset) waits for min_train real observations before its first fit.
    finite = np.flatnonzero(np.isfinite(y))
    if len(finite) == 0:
        return pd.DataFrame({"persistent": persistent, "transient": transient}, index=high.index)
    start = int(finite[0])
    for t0 in range(start + min_train, n, refit_every):
        lo = start if window is None else max(start, t0 - window)
        train = y[lo:t0]
        train = train[np.isfinite(train)]
        if len(train) < min(min_train, 30):
            continue
        fitted = _fit_2f(train, params)
        if np.all(np.isfinite(fitted)):
            params = fitted
        if params is None:
            continue
        end = min(n, t0 + refit_every)
        seg = y[lo:end]
        seg = np.where(np.isfinite(seg), seg, params[0])
        _, v1, v2 = _kalman_2f(seg, params)
        persistent[t0:end] = params[0] + v1[t0 - lo : end - lo]
        transient[t0:end] = v2[t0 - lo : end - lo]
    return pd.DataFrame({"persistent": persistent, "transient": transient}, index=high.index)


# ------------------------------------------------------- the candidates


def vvix_stress(vvix: pd.Series, q: float = 0.8) -> pd.Series:
    """D9: VVIX above its trailing 252-session q-quantile."""
    return above(vvix, trailing_quantile(vvix, q))


def vvix_vix_ratio_high(vvix: pd.Series, vix: pd.Series) -> pd.Series:
    """D9 variant: VVIX/VIX above its trailing 252-session median."""
    ratio = vvix / vix
    return above(ratio, trailing_quantile(ratio, 0.5))


def skew_high(skew: pd.Series, q: float = 0.75) -> pd.Series:
    """D10: Cboe SKEW (the free proxy for risk-neutral tail shape) above its
    trailing 252-session q-quantile."""
    return above(skew, trailing_quantile(skew, q))


def cross_sectional_dispersion(closes: pd.DataFrame, window: int = 21) -> pd.Series:
    """D11: Stivers & Sun's CSRD on sector ETFs: each session's
    cross-sectional standard deviation of daily returns (the ETFs that
    traded both sessions), averaged over `window` sessions."""
    rets = np.log(closes.astype(float)).diff()
    rd = rets.std(axis=1, ddof=0).where(rets.notna().sum(axis=1) >= 5)
    return rd.rolling(window, min_periods=window).mean()


def tug_of_war(open_: pd.Series, close: pd.Series, window: int = 21) -> pd.Series:
    """D12: Akbas et al.'s ABNR, the share of the last `window` sessions with
    a positive overnight return and a negative daytime return."""
    overnight = np.log(open_ / close.shift(1))
    daytime = np.log(close / open_)
    hit = ((overnight > 0) & (daytime < 0)).astype(float).where(overnight.notna())
    return hit.rolling(window, min_periods=window).mean()


def pooled_skewness(measures: pd.DataFrame, days: int = 5) -> pd.Series:
    """D15: Amaya et al.'s realized skewness pooled over `days` sessions of
    5-minute returns."""
    n = measures["n"].rolling(days, min_periods=days).sum()
    s3 = measures["s3"].rolling(days, min_periods=days).sum()
    rv = measures["rv"].rolling(days, min_periods=days).sum()
    return np.sqrt(n) * s3 / rv**1.5


def variance_risk_premium(vix: pd.Series, rv: pd.Series) -> pd.Series:
    """D18: VIX^2/12 minus the HAR forecast of the next 22 sessions'
    realized variance, both in monthly %^2 (Bollerslev, Tauchen & Zhou
    2009; Bekaert & Hoerova 2014). `rv` is daily 5-minute realized
    variance in log-return units."""
    expected = har_forecast(rv, horizon=22) * 22 * 1e4
    return vix.reindex(rv.index) ** 2 / 12.0 - expected


def monthly_opex(year: int, month: int) -> date:
    """The monthly option expiration: the third Friday, or the session
    before it when that Friday is not a session (engine's NYSE calendar)."""
    from engine.core.trading_calendar import is_session, previous_session

    first = date(year, month, 1)
    third = first + timedelta(days=(4 - first.weekday()) % 7 + 14)
    return third if is_session(third) else previous_session(third)


def opex_calendar(sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """D22, known ex ante from the exchange calendar, so a reading at D's
    close may name the next session: `opex` (D is a monthly expiration),
    `opex_next` (the next session is one), `quarterly` (D is a March, June,
    September or December expiration)."""
    from engine.core.trading_calendar import next_session

    rows = []
    for ts in pd.DatetimeIndex(sessions):
        d = ts.date()
        nxt = next_session(d)
        is_opex = d == monthly_opex(d.year, d.month)
        rows.append(
            (
                float(is_opex),
                float(nxt == monthly_opex(nxt.year, nxt.month)),
                float(is_opex and d.month in (3, 6, 9, 12)),
            )
        )
    return pd.DataFrame(rows, index=sessions, columns=["opex", "opex_next", "quarterly"])


def volume_return_c2(close: pd.Series, volume: pd.Series, window: int = 63) -> pd.DataFrame:
    """D23: Llorente et al.'s c2 from r[s+1] = c0 + c1 r[s] + c2 r[s] V[s] over
    the pairs inside the last `window` sessions, V the log volume minus its
    trailing 63-session mean; with V's z-score and the session's return."""
    r = log_returns(close)
    lv = np.log(volume.astype(float).where(volume > 0))
    v = lv - lv.rolling(63, min_periods=63).mean()
    vz = v / v.rolling(63, min_periods=63).std()
    rs, vs = r.to_numpy(float), v.to_numpy(float)
    c2 = np.full(len(r), np.nan)
    for t in range(window, len(r)):
        lo = t - window
        y = rs[lo + 1 : t + 1]
        x0, xv = rs[lo:t], vs[lo:t]
        m = np.isfinite(y) & np.isfinite(x0) & np.isfinite(xv)
        if m.sum() < window * 0.8:
            continue
        design = np.column_stack([np.ones(m.sum()), x0[m], x0[m] * xv[m]])
        c2[t] = _ols(design, y[m])[2]
    return pd.DataFrame({"c2": c2, "vz": vz, "r": r}, index=close.index)


def volume_shock(volume: pd.Series, window: int = 50, q: float = 0.9) -> pd.Series:
    """D24: Gervais et al.'s high-volume shock, volume above the q-quantile
    of the previous `window` sessions."""
    return above(volume.astype(float), trailing_quantile(volume.astype(float), q, window))


def max_return(close: pd.Series, window: int = 21, k: int = 1) -> pd.Series:
    """D25: Bali, Cakici & Whitelaw's MAX, the mean of the k largest daily
    returns of the last `window` sessions."""
    r = close.astype(float).pct_change()
    if k == 1:
        return r.rolling(window, min_periods=window).max()
    return r.rolling(window, min_periods=window).apply(lambda a: np.sort(a)[-k:].mean(), raw=True)


def closing_auction(measures: pd.DataFrame, threshold: float = 0.003) -> pd.DataFrame:
    """D26: a closing-window spike, |close / 15:55 open| above `threshold`
    on last-five-minute volume above twice its previous 20-session mean;
    up and down spikes."""
    heavy = measures["moc_vol"] > 2.0 * measures["moc_vol"].shift(1).rolling(20, 20).mean()
    ok = measures["moc_ret"].notna() & measures["moc_vol"].notna()
    up = ((measures["moc_ret"] > threshold) & heavy).astype(float).where(ok)
    down = ((measures["moc_ret"] < -threshold) & heavy).astype(float).where(ok)
    return pd.DataFrame({"up": up, "down": down}, index=measures.index)


def psychological_anchors(close: pd.Series) -> pd.DataFrame:
    """D27: Li & Yu's nearness to the 52-week high and to the historical
    high (the series' own history)."""
    c = close.astype(float)
    return pd.DataFrame(
        {
            "near52": c / c.rolling(252, min_periods=252).max(),
            "nearhist": c / c.cummax(),
        },
        index=close.index,
    )


def news_selloffs(close: pd.Series, news_days: pd.Series, sigma: float = 1.5) -> pd.DataFrame:
    """D28: a session falling more than `sigma` standard deviations of the
    previous 63 sessions' returns, split by whether it was a public-news
    session (`news_days`, 1.0 / 0.0 on the same index)."""
    r = log_returns(close)
    sd = r.shift(1).rolling(63, min_periods=63).std()
    sell = (r < -sigma * sd).astype(float).where(sd.notna())
    news = news_days.reindex(close.index).fillna(0.0)
    return pd.DataFrame({"news": sell * news, "quiet": sell * (1 - news)}, index=close.index)


def semibeta(sums: pd.DataFrame, window: int = 21) -> pd.DataFrame:
    """D32: rolling realized semibetas beta^N and beta^{M-} over `window`
    sessions of 5-minute returns."""
    m2 = sums["m2"].rolling(window, min_periods=window).sum()
    return pd.DataFrame(
        {
            "beta_n": sums["nn"].rolling(window, min_periods=window).sum() / m2,
            "beta_mn": sums["mn"].rolling(window, min_periods=window).sum() / m2,
        },
        index=sums.index,
    )


def flight_to_safety(equity_close: pd.Series, bond_close: pd.Series, vix: pd.Series) -> pd.Series:
    """D34: a Baele et al. flight-to-safety session: equities down more than
    1.5 and long Treasuries up more than 1.0 standard deviations of their
    previous 63 sessions, with the VIX up on the day."""
    re, rb = log_returns(equity_close), log_returns(bond_close.reindex(equity_close.index))
    se = re.shift(1).rolling(63, min_periods=63).std()
    sb = rb.shift(1).rolling(63, min_periods=63).std()
    dv = vix.reindex(equity_close.index).diff()
    hit = (re < -1.5 * se) & (rb > 1.0 * sb) & (dv > 0)
    return hit.astype(float).where(se.notna() & sb.notna() & dv.notna())


def ema_above_quantile(x: pd.Series, q: float, span: int = 5, window: int = 252) -> pd.Series:
    """D39: the `span`-session EMA of x above the trailing q-quantile of x."""
    ema = x.ewm(span=span, adjust=False, min_periods=span).mean()
    return above(ema, trailing_quantile(x, q, window))


def rising_above_quantile(x: pd.Series, q: float, change: int = 5) -> pd.Series:
    """D40: x above its trailing 252-session q-quantile and higher than
    `change` sessions earlier."""
    return above(x, trailing_quantile(x, q)) * (x.diff(change) > 0).astype(float)


def stock_bond_correlation(
    equity_close: pd.Series, bond_close: pd.Series, window: int = 63
) -> pd.Series:
    """D41: the rolling correlation of daily equity and long-bond returns."""
    re = log_returns(equity_close)
    rb = log_returns(bond_close.reindex(equity_close.index))
    return re.rolling(window, min_periods=window).corr(rb)


def bond_variance_premium(
    move: pd.Series, bond_close: pd.Series, duration: float = 17.0
) -> pd.Series:
    """D45: MOVE turned into a long-bond price volatility (duration x yield
    volatility, in %), squared, minus the square of the bond's realized
    21-session volatility (annualized %): a proxy for Choi, Mueller &
    Vedolin's bond variance risk premium."""
    implied = duration * move.reindex(bond_close.index) / 100.0
    realized = log_returns(bond_close).rolling(21, min_periods=21).std() * math.sqrt(252) * 100
    return implied**2 - realized**2


def gold_platinum_z(gold: pd.Series, platinum: pd.Series, window: int = 252) -> pd.Series:
    """D36: Huang & Kilic's gold-to-platinum ratio as a z-score against its
    last `window` sessions (each including the session)."""
    ratio = gold / platinum.reindex(gold.index)
    mean = ratio.rolling(window, min_periods=window).mean()
    sd = ratio.rolling(window, min_periods=window).std()
    return (ratio - mean) / sd


def short_volume_spike(
    ratio: pd.Series, close: pd.Series, q: float = 0.85, ema: int | None = None
) -> pd.Series:
    """D44: Diether, Lee & Werner's contrarian short sellers: the short-sale
    volume ratio (optionally its EMA) above its trailing 252-session
    q-quantile on a session that rose more than one standard deviation of
    the previous 63 sessions' returns."""
    r = log_returns(close)
    x = ratio.reindex(close.index)
    if ema:
        x = x.ewm(span=ema, adjust=False, min_periods=ema).mean()
    up = r > r.shift(1).rolling(63, min_periods=63).std()
    return (above(x, trailing_quantile(x, q)) * up.astype(float)).where(x.notna() & r.notna())


# --------------------------------------------------------------- regimes


def build_regime(
    measure: pd.Series,
    close: pd.Series,
    *,
    lookback: int = 100,
    bear_dd: float | None = 0.5,
    bear_window: int = 250,
    min_hold: int = 5,
    skip: int = 250,
    reentry_ok: Mapping[date, bool] | None = None,
    veto: Mapping[date, bool] | None = None,
    keep_calm: Mapping[date, bool] | None = None,
    reentry_run: Mapping[date, int] | None = None,
    fallback: Mapping[date, bool] | None = None,
) -> dict[date, bool]:
    """{session: calm} for each session after the first, from a daily
    `measure` and the fund's `close` on the same session index (see the
    module docstring). A session whose measure has no median yet takes
    `fallback`'s flag when given (the incumbent standing in while a
    slower measure warms up), else no flag."""
    days = [ts.date() for ts in pd.DatetimeIndex(close.index)]
    m = measure.reindex(close.index).to_numpy(float)
    c = close.to_numpy(float)
    window: deque = deque(maxlen=lookback)
    closes: deque = deque(maxlen=bear_window)
    reentry_ok, veto = reentry_ok or {}, veto or {}
    keep_calm, reentry_run = keep_calm or {}, reentry_run or {}
    state: bool | None = None
    held = 0
    calm_run = 0
    pending: bool | None = None
    out: dict[date, bool] = {}
    for i, day in enumerate(days):
        if i > 0:
            raw = pending
            if raw is None and fallback is not None and day in fallback:
                raw = bool(fallback[day])
            if raw is not None:
                if veto.get(day, False):
                    raw = False
                if state is True and raw is False and keep_calm.get(day, False):
                    raw = True
                calm_run = calm_run + 1 if raw else 0
                if state is False and raw:
                    if day in reentry_ok and not reentry_ok[day]:
                        raw = False
                    need = int(reentry_run.get(day, 0))
                    if need and calm_run < need:
                        raw = False
                if state is None or (raw != state and held >= min_hold):
                    state, held = raw, 1
                else:
                    held += 1
                out[day] = state
        value = m[i]
        if not np.isfinite(value):
            window.clear()
        else:
            window.append(value)
        closes.append(c[i])
        calm = False
        ready = np.isfinite(value) and len(window) == lookback
        if ready:
            calm = value < float(np.median(np.fromiter(window, float)))
        if calm and bear_dd is not None:
            calm = c[i] >= (1.0 - bear_dd) * max(closes)
        pending = bool(calm) if (i >= skip and ready) else None
    return out


def next_session_map(flag: pd.Series, *, threshold: float = 0.5) -> dict[date, bool]:
    """{session D+1: True} for each session D whose flag is raised: the
    flag read at D's close, acted on at the next session in the index."""
    days = [ts.date() for ts in pd.DatetimeIndex(flag.index)]
    values = flag.to_numpy(float)
    return {
        days[i + 1]: True
        for i in range(len(days) - 1)
        if np.isfinite(values[i]) and values[i] > threshold
    }


def next_session_values(flag: pd.Series, value: float) -> dict[date, float]:
    """next_session_map with a multiplier (or a fraction) as the value."""
    return dict.fromkeys(next_session_map(flag), value)
