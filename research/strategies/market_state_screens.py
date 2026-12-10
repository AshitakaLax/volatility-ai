"""
The isolated screens of the market-state candidates (ledger 8D, D9-D46):
each candidate's information as an exposure decided at a session's close,
for tools/algo_eval.py. docs/algorithms/evals/<slug>/signal.py is a thin
wrapper calling `exposure(<candidate>, bars, extras, form)`.

The engine study (tools/probe_market_state_signals.py) runs the forms the
owner's rules allow on the real book; a screen asks the simpler question
the skill's protocol asks first -- does the information time an asset?
-- so every engine form is read as information:

  pause, step, tighten, veto     a risk-off flag: exposure 0 while raised
  lot (multiplier v)             exposure v while raised, 1 otherwise
  reentry (allowed)              exposure 1 while allowed, 0 while not
  regime (measure)               1 while the measure is below the median of
                                 its last 100 readings, 0 above

Market-state inputs are QQQ's, passed as --extra series (data/derived/
market_state/, tools/build_market_state_inputs.py; data/external/), and
every rolling window and threshold is computed here, where the harness's
causality audit truncates them. A form whose engine lever has no
information reading (a flip veto, a re-entry run) has no screen.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from research.strategies import market_state_signals as ms

tq = ms.trailing_quantile


def _off(flag: pd.Series) -> pd.Series:
    return (1.0 - flag).where(flag.notna())


def _lot(flag: pd.Series, value: float) -> pd.Series:
    return (1.0 + (value - 1.0) * flag).where(flag.notna())


def _calm(measure: pd.Series, lookback: int = 100) -> pd.Series:
    ref = measure.rolling(lookback, min_periods=lookback).median()
    return ms.below(measure, ref)


def _measures(e: dict, prefix: str = "qqq") -> pd.DataFrame:
    cols = ("n", "rv", "rq", "bv", "jv", "s3", "moc_ret", "moc_vol")
    return pd.DataFrame({c: e[f"{prefix}_{c}"] for c in cols if f"{prefix}_{c}" in e})


def _d9(bars, e, form):
    vvix = e["vvix"]
    if form == "p":
        return _off(ms.vvix_stress(vvix, 0.8))
    if form == "a":
        return _off(ms.vvix_vix_ratio_high(vvix, e["vix"]))
    return ms.below(vvix, tq(vvix, 0.5))


def _d10(bars, e, form):
    flag = ms.skew_high(e["skew"], 0.75)
    return {"p": _lot(flag, 0.75), "a": _lot(flag, 0.5)}.get(form, _off(flag))


def _d11(bars, e, form):
    sectors = pd.DataFrame({k: v for k, v in e.items() if k.startswith("XL")})
    c = ms.cross_sectional_dispersion(sectors, 63 if form == "a" else 21)
    return _off(ms.above(c, tq(c, 0.8)))


def _d12(bars, e, form):
    a = ms.tug_of_war(e["qqq_open"], e["qqq_close"], 10 if form == "a" else 21)
    if form == "b":
        return ms.above(a, tq(a, 0.5))
    return _lot(ms.above(a, tq(a, 0.75)), 1.25)


def _d15(bars, e, form):
    m = _measures(e)
    if form == "a":
        rsk = np.sqrt(m["n"]) * m["s3"] / m["rv"] ** 1.5
        return _off(ms.above(rsk, tq(rsk, 0.85)))
    r5 = ms.pooled_skewness(m, 5)
    return _off(ms.above(r5, tq(r5, 0.9 if form == "b" else 0.85)))


def _d16(bars, e, form):
    rq = None if form == "a" else e["qqq_rq"]
    return _calm(np.sqrt(ms.har_forecast(e["qqq_rv"], rq)))


def _d18(bars, e, form):
    vrp = ms.variance_risk_premium(e["vix"], e["spy_rv"])
    if form == "p":
        return (vrp > 0).astype(float).where(vrp.notna())
    if form == "a":
        return ms.above(vrp, tq(vrp, 0.5))
    return _lot(ms.above(vrp, tq(vrp, 0.75)), 1.25)


def _d20(bars, e, form):
    key = "qqq_rv" if form == "b" else "qqq_bv"
    return _calm(np.sqrt(e[key]).rolling(10, min_periods=10).mean())


def _d22(bars, e, form):
    cal = ms.opex_calendar(bars.index)
    return _off({"p": cal["opex"], "a": cal["opex_next"], "b": cal["quarterly"]}[form])


def _c2_flag(c, sign):
    hit = (sign * c["c2"] > 0) & (c["vz"] > 1.0) & (c["r"] < 0)
    return hit.astype(float).where(c["c2"].notna() & c["vz"].notna())


def _d23(bars, e, form):
    c = ms.volume_return_c2(e["qqq"], e["qqq_yvolume"], 126 if form == "a" else 63)
    if form == "b":
        return _lot(_c2_flag(c, -1), 1.25)
    return _off(_c2_flag(c, 1))


def _d24(bars, e, form):
    q, v = e["qqq"], e["qqq_yvolume"]
    r = ms.log_returns(q)
    shock = ms.volume_shock(v, 50, 0.9)
    if form == "a":
        return _lot((shock * (r < 0)).where(shock.notna()), 1.25)
    if form == "b":
        v5 = v.rolling(5, min_periods=5).sum()
        hit = ms.above(v5, tq(v5, 0.9, 50)) * (q.pct_change(5) > 0)
        return ms.hold_on(hit, 10)
    return ms.hold_on((shock * (r > 0)).where(shock.notna()), 10)


def _d25(bars, e, form):
    mx = ms.max_return(e["qqq"], 21, 3 if form == "a" else 1)
    flag = ms.above(mx, tq(mx, 0.85))
    return _off(ms.hold_on(flag, 3) if form == "b" else flag)


def _d26(bars, e, form):
    moc = ms.closing_auction(_measures(e), 0.005 if form == "b" else 0.003)
    return _lot(moc["down"], 1.25) if form == "a" else _off(moc["up"])


def _d27(bars, e, form):
    anc = ms.psychological_anchors(e["qqq"])
    ok = anc["near52"].notna()
    euphoria = (anc["nearhist"] > 0.98).astype(float)
    if form == "a":
        return (anc["near52"] > 0.85).astype(float).where(ok)
    if form == "b":
        return _off(euphoria)
    recovery = ((anc["near52"] > 0.90) & (anc["nearhist"] < 0.95)).astype(float)
    return (1.0 + 0.25 * recovery - euphoria).where(ok)


def _d28(bars, e, form):
    sells = ms.news_selloffs(e["qqq"], e["news"], 1.5)
    if form == "a":
        return _lot(sells["quiet"], 1.25)
    return _off(ms.hold_on(sells["news"], 5) if form == "b" else sells["news"])


def _d32(bars, e, form):
    sums = pd.DataFrame({"nn": e["qqq_spy_nn"], "mn": e["qqq_spy_mn"], "m2": e["qqq_spy_m2"]})
    beta = ms.semibeta(sums, 5 if form == "a" else 21)["beta_n"]
    if form == "b":
        return _lot(ms.above(beta, tq(beta, 0.75)), 1.25)
    return ms.above(beta, tq(beta, 0.5))


def _d34(bars, e, form):
    fts = ms.flight_to_safety(e["qqq"], e["tlt"], e["vix"])
    if form == "a":
        return _off(fts)
    if form == "b":
        cluster = (fts.fillna(0).rolling(10, min_periods=1).sum() >= 2).astype(float)
        return 1.0 - ms.hold_on(cluster.where(fts.notna()), 10)
    return _off(ms.hold_on(fts, 5))


def _d35(bars, e, form):
    window = 252 if form == "b" else None
    sv = ms.two_factor_range_volatility(e["qqq_high"], e["qqq_low"], window=window)
    if form == "a":
        tr = sv["transient"]
        band = tr.shift(1).rolling(252, 252).mean() + 2 * tr.shift(1).rolling(252, 252).std()
        return _lot(ms.above(tr, band), 1.25)
    return _calm(sv["persistent"])


def _d39(bars, e, form):
    return _off(ms.ema_above_quantile(e["epu"], 0.85 if form == "a" else 0.9))


def _d40(bars, e, form):
    if form == "c":
        return _off(ms.rising_above_quantile(e["dcpf3m"] - e["dtb3"], 0.85))
    fsi = e["fsi_funding"]
    if form == "a":
        return _off(ms.rising_above_quantile(e["sofr"] - e["dgs3mo"], 0.85))
    if form == "b":
        return ms.below(fsi, tq(fsi, 0.5))
    return _off(ms.rising_above_quantile(fsi, 0.85))


def _d41(bars, e, form):
    q, tlt = e["qqq"], e["tlt"]
    rho = ms.stock_bond_correlation(q, tlt, 21 if form == "a" else 63)
    if form == "b":
        return ((rho < 0) | (tlt.pct_change(21) > 0)).astype(float).where(rho.notna())
    off_high = q < 0.95 * q.rolling(63, min_periods=63).max()
    return _off(((rho > 0.25) & off_high).astype(float).where(rho.notna()))


def _d42(bars, e, form):
    s = e["t10y2y"] if form == "b" else e["t10y3m"]
    return _off((s < 0).astype(float).where(s.notna()))


def _d45(bars, e, form):
    if form == "b":
        move = e["move"]
        return _off(ms.above(move, tq(move, 0.85)))
    bvrp = ms.bond_variance_premium(e["move"], e["tlt"])
    if form == "a":
        return ms.below(bvrp, tq(bvrp, 0.75))
    return _off(ms.above(bvrp, tq(bvrp, 0.85)))


def _d46(bars, e, form):
    # The weekly index arrives forward-filled onto sessions: 20 sessions
    # stand for its 4 weeks, 252 for its 52.
    if form == "c":
        hit = (e["nfci_pit"] > 0) & (e["nfci_pit_chg4"] > 0)
        return _off(hit.astype(float).where(e["nfci_pit"].notna()))
    if form == "d":
        return _off((e["nfci_pit_rank52"] > 0.8).astype(float).where(e["nfci_pit_rank52"].notna()))
    x = e["anfci"] if form == "b" else e["nfci"]
    if form == "a":
        return _off(ms.above(x, tq(x, 0.8)))
    return _off(((x > 0) & (x.diff(20) > 0)).astype(float).where(x.diff(20).notna()))


def _d29(bars, e, form):
    x = e["gpr"] if form == "a" else e["gpr_threat"]
    return _off(ms.hold_on(ms.above(x, tq(x, 0.9 if form == "b" else 0.95)), 3))


def _d30(bars, e, form):
    ra, unc = e["bex_ra"], e["bex_unc"]
    if form == "b":
        return (unc.diff(20) <= 0).astype(float).where(unc.diff(20).notna())
    hi = ms.above(unc, tq(unc, 0.9 if form == "a" else 0.8))
    if form == "a":
        return _off(hi)
    panic = (ms.above(ra, tq(ra, 0.8)) * (1 - hi)).where(hi.notna())
    return (1.0 - hi + 0.25 * panic).where(hi.notna())


def _d36(bars, e, form):
    gold, plat = (e["gcf"], e["plf"]) if form == "b" else (e["gld"], e["pplt"])
    flag = ms.above(ms.gold_platinum_z(gold, plat), gold * 0 + 0.5)
    return flag if form == "a" else _lot(flag, 1.25)


def _d44(bars, e, form):
    spike = ms.short_volume_spike(e["qqq_short"], e["qqq"], 0.85, ema=5 if form == "a" else None)
    return _off(ms.hold_on(spike, 2) if form == "b" else spike)


SCREENS = {
    "D9": _d9, "D10": _d10, "D11": _d11, "D12": _d12, "D15": _d15, "D16": _d16,
    "D18": _d18, "D20": _d20, "D22": _d22, "D23": _d23, "D24": _d24, "D25": _d25,
    "D26": _d26, "D27": _d27, "D28": _d28, "D32": _d32, "D34": _d34, "D35": _d35,
    "D39": _d39, "D40": _d40, "D41": _d41, "D42": _d42, "D45": _d45, "D46": _d46,
    "D29": _d29, "D30": _d30, "D36": _d36, "D44": _d44,
}  # fmt: skip


def exposure(candidate: str, bars: pd.DataFrame, extras: dict, form: str = "p") -> pd.Series:
    """The candidate's information form as an exposure on `bars`' sessions,
    decided at each close; NaN while warming up."""
    out = SCREENS[candidate](bars, extras, form)
    return out.reindex(bars.index)
