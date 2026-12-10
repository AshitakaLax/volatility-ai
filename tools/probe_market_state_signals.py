#!/usr/bin/env python
"""
The market-state study (docs/research/market-state-signals.md): do the 24
candidates of the 2026-12-05 discovery batch (ledger 8D, D9-D46) that run
on data already here improve the Daily Ultimate book on TQQQ and on RSP?

    python tools/probe_market_state_signals.py --stage base  --out DIR [--jobs N]
    python tools/probe_market_state_signals.py --stage forms --out DIR
    python tools/probe_market_state_signals.py --stage null  --out DIR
    python tools/probe_market_state_signals.py --report DIR

--------------------------------------------------------------------
THE BOOK

TQQQ: config/daily_ultimate_tqqq.yaml exactly (the paper trial's book).
RSP: the same design with every price distance (step, target, reversal
threshold and target) multiplied by RSP's daily volatility over TQQQ's,
as tools/probe_daily_ultimate.py's `funds` stage scales a fund. Every run
is measured as probe_daily_ultimate measures one: causal intrabar fills,
dynamic slippage, no cash yield, warehouse minute bars from 2016-01-04,
scored from 2017-01-03, 2017-2021 and 2022 onward reported apart.

--------------------------------------------------------------------
THE FORMS

Each candidate is run in the form the owner's rules allow, chosen before
any run (the candidate's eval README pre-registers it): its primary form
first, then at most two variants. A signal read at session D's close acts
on session D+1 through one of:

  pause      caution_by_date: the calm grid buys nothing that session
  step       the calm grid's buy step x the value (wider spacing)
  lot        the calm grid's lot x the value
  tighten    calm lots sell at (1 - f) of their target, as profit targets
  reentry    a turbulent book may turn calm only where the signal allows
  veto       the regime's raw reading forced turbulent
  keepcalm   a calm book ignores a turbulent raw reading
  run        turning calm needs k raw-calm readings in a row
  regime     the regime's measure replaced (NATR(14) -> the candidate's),
             the same median-100 threshold, bear filter and 5-session hold;
             the incumbent's flag stands in until the measure has warmed up

The four map levers run through research/strategies/daily_ultimate_forms.py
(lot, step, tighten) or the strategy's own caution_by_date; the regime
forms through regime_by_date, built by market_state_signals.build_regime,
which reproduces the strategy's own NATR regime date for date (the `base`
stage runs that replica beside the plain book).

Market-state inputs are QQQ's (the candidates were specified on QQQ) and
the same for both funds; a regime replacement reads the traded fund's own
bars, like the NATR it replaces.

--------------------------------------------------------------------
THE NULL

Every primary form except a regime replacement is run again with its
signal moved round its own calendar by NULL_SHIFTS random offsets (at
least a year): the same number of flagged sessions, in the same runs, on
the wrong dates (probe_risk_governor's null). Where the real run's Calmar
sits among them is the evidence that the dates matter.
"""

from __future__ import annotations

import argparse
import functools
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from tools import probe_daily_reserve as dr
from tools import probe_daily_ultimate as du

FUNDS = ("TQQQ", "RSP")
EXTERNAL = _REPO_ROOT / "data" / "external"
DERIVED = _REPO_ROOT / "data" / "derived" / "market_state"
NULL_SHIFTS = 20
NULL_SEED = 20261205
SECTORS = ("XLK", "XLF", "XLV", "XLE", "XLI", "XLY", "XLP", "XLU", "XLB")
MAP_KEYS = {
    "pause": "caution_by_date",
    "lot": "lot_mult_by_date",
    "step": "step_mult_by_date",
    "tighten": "tighten_by_date",
}


# --------------------------------------------------------------- the data


def _read(name: str, column: str = "close"):
    import pandas as pd

    frame = pd.read_csv(EXTERNAL / f"{name}.csv")
    stamps = pd.to_datetime(frame["timestamp"], utc=True)
    s = pd.Series(pd.to_numeric(frame[column], errors="coerce").to_numpy(), index=stamps)
    s.index = s.index.tz_convert("America/New_York").tz_localize(None).normalize()
    return s[~s.index.duplicated(keep="last")].dropna().sort_index()


@functools.cache
def fund_daily(fund: str):
    """The fund's regular-session daily OHLC from the warehouse, from START,
    indexed by naive session date, as the strategy's own regime sees it."""
    import pandas as pd

    from engine.warehouse.bars import load_frame
    from research.strategies import market_state_signals as ms

    bars = load_frame(fund)
    bars = bars[bars.index >= pd.Timestamp(du.START, tz="UTC")]
    return ms.session_ohlcv(bars)


@functools.cache
def fund_intraday(fund: str):
    import pandas as pd

    from engine.warehouse.bars import load_frame
    from research.strategies import market_state_signals as ms

    bars = load_frame(fund)
    return ms.intraday_measures(bars[bars.index >= pd.Timestamp(du.START, tz="UTC")])


@functools.cache
def market() -> dict:
    import pandas as pd

    from engine.data.earnings_calendar import EARNINGS_REACTION_DATES
    from engine.data.fomc_calendar import FOMC_DECISION_DATES
    from engine.warehouse.bars import load_frame
    from research.strategies import market_state_signals as ms

    m = {
        "qqq": _read("yahoo_QQQ"),
        "qqq_volume": _read("yahoo_QQQ", "volume"),
        "tlt": _read("yahoo_TLT"),
        "vix": _read("cboe_VIX"),
        "vvix": _read("cboe_VVIX"),
        "skew": _read("cboe_SKEW"),
        "move": _read("yahoo_MOVE"),
        "epu": _read("fred_USEPUINDXD"),
        "t10y3m": _read("fred_T10Y3M"),
        "t10y2y": _read("fred_T10Y2Y"),
        "nfci": _read("fred_NFCI"),
        "anfci": _read("fred_ANFCI"),
        "sofr": _read("fred_SOFR"),
        "dgs3mo": _read("fred_DGS3MO"),
        "fsi_funding": _read("ofr_FSI_FUNDING"),
        "sectors": pd.concat({s: _read(f"yahoo_{s}") for s in SECTORS}, axis=1),
        # Fetched for the second round by tools/fetch_research_inputs.py.
        "dcpf3m": _read("fred_DCPF3M"),
        "dtb3": _read("fred_DTB3"),
        "nfci_pit": _read("alfred_NFCI_LEVEL"),
        "nfci_pit_chg4": _read("alfred_NFCI_CHG4"),
        "nfci_pit_rank52": _read("alfred_NFCI_RANK52"),
        "gpr": _read("gpr_GPRD"),
        "gpr_threat": _read("gpr_GPRD_THREAT"),
        "bex_ra": _read("bex_RA"),
        "bex_unc": _read("bex_UNC"),
        "gld": _read("yahoo_GLD"),
        "pplt": _read("yahoo_PPLT"),
        "gcf": _read("yahoo_GCF"),
        "plf": _read("yahoo_PLF"),
        "qqq_short": (
            _read("finra_QQQ_SHORT_RATIO")
            if (EXTERNAL / "finra_QQQ_SHORT_RATIO.csv").exists()
            else pd.Series(dtype=float)
        ),
    }
    qqq_min, spy_min = load_frame("QQQ"), load_frame("SPY")
    m["qqq_session"] = ms.session_ohlcv(qqq_min)
    m["qqq_meas"] = ms.intraday_measures(qqq_min)
    m["spy_meas"] = ms.intraday_measures(spy_min)
    m["semibeta"] = ms.semibeta_sums(qqq_min, spy_min)
    news = {pd.Timestamp(d) for d in FOMC_DECISION_DATES} | {
        pd.Timestamp(d) for d in EARNINGS_REACTION_DATES
    }
    m["news"] = pd.Series([1.0 if d in news else 0.0 for d in m["qqq"].index], index=m["qqq"].index)
    return m


# --------------------------------------------------------------- the forms


@functools.cache
def candidate_forms(fund: str) -> dict[str, list[tuple]]:
    """{candidate: [(form, label, kind, payload), ...]}, the primary form
    first. Every payload series is on the fund's session index."""
    import numpy as np

    from research.strategies import market_state_signals as ms

    m = market()
    days = fund_daily(fund).index

    def on(s):
        return ms.asof_sessions(s, days)

    tq = ms.trailing_quantile
    q = m["qqq"]
    qv = m["qqq_volume"]
    qs = m["qqq_session"]
    qm = m["qqq_meas"]
    own = fund_intraday(fund)
    daily = fund_daily(fund)
    out: dict[str, list[tuple]] = {}

    # D9 VVIX
    vvix = m["vvix"]
    out["D9"] = [
        ("p", "pause: VVIX > 80th pct (252)", "pause", on(ms.vvix_stress(vvix, 0.8))),
        (
            "a",
            "pause: VVIX/VIX > median (252)",
            "pause",
            on(ms.vvix_vix_ratio_high(vvix, m["vix"])),
        ),
        (
            "b",
            "re-entry only while VVIX < median (252)",
            "reentry",
            on(ms.below(vvix, tq(vvix, 0.5))),
        ),
    ]
    # D10 higher-moment tail risk (SKEW proxy)
    sk = on(ms.skew_high(m["skew"], 0.75))
    out["D10"] = [
        ("p", "lot x0.75: SKEW > 75th pct", "lot", (sk, 0.75)),
        ("a", "lot x0.5: SKEW > 75th pct", "lot", (sk, 0.5)),
        ("b", "tighten 20%: SKEW > 75th pct", "tighten", (sk, 0.2)),
    ]
    # D11 CSRD
    c21 = ms.cross_sectional_dispersion(m["sectors"], 21)
    c63 = ms.cross_sectional_dispersion(m["sectors"], 63)
    f21 = on(ms.above(c21, tq(c21, 0.8)))
    out["D11"] = [
        ("p", "pause: CSRD(21) > 80th pct", "pause", f21),
        ("a", "pause: CSRD(63) > 80th pct", "pause", on(ms.above(c63, tq(c63, 0.8)))),
        ("b", "step x1.25: CSRD(21) > 80th pct", "step", (f21, 1.25)),
    ]
    # D12 ABNR (QQQ session open/close)
    a21 = ms.tug_of_war(qs["open"], qs["close"], 21)
    a10 = ms.tug_of_war(qs["open"], qs["close"], 10)
    out["D12"] = [
        ("p", "lot x1.25: ABNR(21) > 75th pct", "lot", (on(ms.above(a21, tq(a21, 0.75))), 1.25)),
        ("a", "lot x1.25: ABNR(10) > 75th pct", "lot", (on(ms.above(a10, tq(a10, 0.75))), 1.25)),
        ("b", "re-entry only while ABNR(21) > median", "reentry", on(ms.above(a21, tq(a21, 0.5)))),
    ]
    # D15 realized skewness (QQQ 5-minute)
    r5 = ms.pooled_skewness(qm, 5)
    r1 = qm["rsk"]
    out["D15"] = [
        ("p", "tighten 25%: RSK(5d) > 85th pct", "tighten", (on(ms.above(r5, tq(r5, 0.85))), 0.25)),
        ("a", "tighten 25%: RSK(1d) > 85th pct", "tighten", (on(ms.above(r1, tq(r1, 0.85))), 0.25)),
        ("b", "pause: RSK(5d) > 90th pct", "pause", on(ms.above(r5, tq(r5, 0.9)))),
    ]
    # D16 HARQ (the fund's own 5-minute bars)
    harq = np.sqrt(ms.har_forecast(own["rv"], own["rq"]))
    har = np.sqrt(ms.har_forecast(own["rv"]))
    rq_rel = np.sqrt(own["rq"]) / own["rv"]
    out["D16"] = [
        ("p", "regime on sqrt(HARQ forecast)", "regime", harq.reindex(days)),
        ("a", "regime on sqrt(HAR forecast)", "regime", har.reindex(days)),
        (
            "b",
            "flip veto on high-quarticity days",
            "keepcalm",
            ms.above(rq_rel, tq(rq_rel, 0.9)).reindex(days),
        ),
    ]
    # D18 VRP (VIX and SPY 5-minute RV)
    vrp = ms.variance_risk_premium(m["vix"], m["spy_meas"]["rv"])
    out["D18"] = [
        (
            "p",
            "re-entry only while VRP > 0",
            "reentry",
            on((vrp > 0).astype(float).where(vrp.notna())),
        ),
        ("a", "re-entry only while VRP > median", "reentry", on(ms.above(vrp, tq(vrp, 0.5)))),
        ("b", "lot x1.25: VRP > 75th pct", "lot", (on(ms.above(vrp, tq(vrp, 0.75))), 1.25)),
    ]
    # D20 bipower variation (the fund's own 5-minute bars)
    sbv = np.sqrt(own["bv"]).rolling(10, min_periods=10).mean()
    srv = np.sqrt(own["rv"]).rolling(10, min_periods=10).mean()
    jump = ((own["jv"] / own["rv"]) > 0.4).astype(float)
    out["D20"] = [
        ("p", "regime on 10-day mean sqrt(BV)", "regime", sbv.reindex(days)),
        ("a", "flip veto on jump-dominated days (JV/RV > 0.4)", "keepcalm", jump.reindex(days)),
        ("b", "regime on 10-day mean sqrt(RV) (control)", "regime", srv.reindex(days)),
    ]
    # D22 option expiration calendar
    cal = ms.opex_calendar(days)
    out["D22"] = [
        ("p", "step x1.25 the session after monthly OpEx", "step", (cal["opex"], 1.25)),
        ("a", "tighten 20% on OpEx day", "tighten", (cal["opex_next"], 0.2)),
        ("b", "step x1.25 the session after quarterly OpEx", "step", (cal["quarterly"], 1.25)),
    ]
    # D23 Llorente c2 (QQQ daily close and volume)
    c2a = ms.volume_return_c2(q, qv, 63)
    c2b = ms.volume_return_c2(q, qv, 126)

    def c2_flag(c, sign):
        hit = (sign * c["c2"] > 0) & (c["vz"] > 1.0) & (c["r"] < 0)
        return hit.astype(float).where(c["c2"].notna() & c["vz"].notna())

    out["D23"] = [
        ("p", "pause: c2>0 on a high-volume down day (63)", "pause", on(c2_flag(c2a, 1))),
        ("a", "pause: c2>0 on a high-volume down day (126)", "pause", on(c2_flag(c2b, 1))),
        ("b", "lot x1.25: c2<0 on a high-volume down day", "lot", (on(c2_flag(c2a, -1)), 1.25)),
    ]
    # D24 high-volume return premium (QQQ daily)
    r = ms.log_returns(q)
    shock = ms.volume_shock(qv, 50, 0.9)
    up = (shock * (r > 0)).where(shock.notna())
    down = (shock * (r < 0)).where(shock.notna())
    v5 = qv.rolling(5, min_periods=5).sum()
    shock5 = ms.above(v5, tq(v5, 0.9, 50)) * (q.pct_change(5) > 0)
    out["D24"] = [
        (
            "p",
            "re-entry only after an up-day volume shock (10 sessions)",
            "reentry",
            on(ms.hold_on(up, 10)),
        ),
        ("a", "lot x1.25 after a high-volume down day", "lot", (on(down), 1.25)),
        (
            "b",
            "re-entry only after a 5-day volume shock (10 sessions)",
            "reentry",
            on(ms.hold_on(shock5, 10)),
        ),
    ]
    # D25 MAX (QQQ daily)
    mx = ms.max_return(q, 21, 1)
    mx3 = ms.max_return(q, 21, 3)
    fmx = ms.above(mx, tq(mx, 0.85))
    out["D25"] = [
        ("p", "tighten 25%: MAX(21) > 85th pct", "tighten", (on(fmx), 0.25)),
        (
            "a",
            "tighten 25%: MAX3(21) > 85th pct",
            "tighten",
            (on(ms.above(mx3, tq(mx3, 0.85))), 0.25),
        ),
        ("b", "pause 3 sessions after MAX(21) > 85th pct", "pause", on(ms.hold_on(fmx, 3))),
    ]
    # D26 closing auction (QQQ minute bars)
    moc3 = ms.closing_auction(qm, 0.003)
    moc5 = ms.closing_auction(qm, 0.005)
    out["D26"] = [
        (
            "p",
            "take profits next session after an up close spike (0.3%)",
            "tighten",
            (on(moc3["up"]), 1.0),
        ),
        (
            "a",
            "lot x1.25 next session after a down close spike (0.3%)",
            "lot",
            (on(moc3["down"]), 1.25),
        ),
        (
            "b",
            "take profits next session after an up close spike (0.5%)",
            "tighten",
            (on(moc5["up"]), 1.0),
        ),
    ]
    # D27 Li & Yu anchors (QQQ daily, from 1999)
    anc = ms.psychological_anchors(q)
    recovery = (
        ((anc["near52"] > 0.90) & (anc["nearhist"] < 0.95))
        .astype(float)
        .where(anc["near52"].notna())
    )
    euphoria = (anc["nearhist"] > 0.98).astype(float).where(anc["nearhist"].notna())
    out["D27"] = [
        (
            "p",
            "lot x1.25 in recovery + tighten 20% near the high",
            "multi",
            [("lot", (on(recovery), 1.25)), ("tighten", (on(euphoria), 0.2))],
        ),
        (
            "a",
            "re-entry only while near52 > 0.85",
            "reentry",
            on((anc["near52"] > 0.85).astype(float).where(anc["near52"].notna())),
        ),
        ("b", "tighten 20% when nearhist > 0.98", "tighten", (on(euphoria), 0.2)),
    ]
    # D28 news-conditioned selloffs (QQQ daily; FOMC + mega-cap earnings days)
    sells = ms.news_selloffs(q, m["news"], 1.5)
    out["D28"] = [
        ("p", "step x1.5 the session after a news-day selloff", "step", (on(sells["news"]), 1.5)),
        ("a", "lot x1.25 the session after a quiet-day selloff", "lot", (on(sells["quiet"]), 1.25)),
        (
            "b",
            "step x1.5 for 5 sessions after a news-day selloff",
            "step",
            (on(ms.hold_on(sells["news"], 5)), 1.5),
        ),
    ]
    # D32 realized semibeta (QQQ on SPY, 5-minute)
    sb21 = ms.semibeta(m["semibeta"], 21)["beta_n"]
    sb5 = ms.semibeta(m["semibeta"], 5)["beta_n"]
    out["D32"] = [
        (
            "p",
            "re-entry only while beta_N(21) > median",
            "reentry",
            on(ms.above(sb21, tq(sb21, 0.5))),
        ),
        ("a", "re-entry only while beta_N(5) > median", "reentry", on(ms.above(sb5, tq(sb5, 0.5)))),
        (
            "b",
            "lot x1.25: beta_N(21) > 75th pct",
            "lot",
            (on(ms.above(sb21, tq(sb21, 0.75))), 1.25),
        ),
    ]
    # D34 flight to safety (QQQ, TLT, VIX)
    fts = ms.flight_to_safety(q, m["tlt"], m["vix"])
    cluster = (fts.fillna(0).rolling(10, min_periods=1).sum() >= 2).astype(float).where(fts.notna())
    out["D34"] = [
        ("p", "pause 5 sessions after an FTS day", "pause", on(ms.hold_on(fts, 5))),
        ("a", "regime exit (veto) after an FTS day", "veto", on(fts)),
        (
            "b",
            "no re-entry for 10 sessions after an FTS cluster",
            "reentry",
            on(1.0 - ms.hold_on(cluster, 10)),
        ),
    ]
    # D35 two-factor range volatility (the fund's own daily high/low)
    sv = ms.two_factor_range_volatility(daily["high"], daily["low"])
    sv252 = ms.two_factor_range_volatility(daily["high"], daily["low"], window=252)
    tr = sv["transient"]
    spike = ms.above(
        tr, tr.shift(1).rolling(252, 252).mean() + 2 * tr.shift(1).rolling(252, 252).std()
    )
    out["D35"] = [
        ("p", "regime on the persistent range factor", "regime", sv["persistent"].reindex(days)),
        ("a", "lot x1.25 on a transient range spike", "lot", (spike.reindex(days), 1.25)),
        (
            "b",
            "regime on the persistent factor, 252-session fit",
            "regime",
            sv252["persistent"].reindex(days),
        ),
    ]
    # D39 EPU
    epu = m["epu"]
    e90 = on(ms.ema_above_quantile(epu, 0.9))
    out["D39"] = [
        ("p", "pause: EPU EMA(5) > 90th pct", "pause", e90),
        ("a", "pause: EPU EMA(5) > 85th pct", "pause", on(ms.ema_above_quantile(epu, 0.85))),
        ("b", "tighten 20%: EPU EMA(5) > 90th pct", "tighten", (e90, 0.2)),
    ]
    # D40 funding liquidity
    fsi = m["fsi_funding"]
    spread = (m["sofr"] - m["dgs3mo"].reindex(m["sofr"].index).ffill()).dropna()
    out["D40"] = [
        (
            "p",
            "pause: OFR funding stress > 85th pct and rising",
            "pause",
            on(ms.rising_above_quantile(fsi, 0.85)),
        ),
        (
            "a",
            "pause: SOFR - 3m bill > 85th pct and rising",
            "pause",
            on(ms.rising_above_quantile(spread, 0.85)),
        ),
        (
            "b",
            "re-entry only while funding stress < median",
            "reentry",
            on(ms.below(fsi, tq(fsi, 0.5))),
        ),
    ]
    # D41 stock-bond correlation (QQQ, TLT)
    rho63 = ms.stock_bond_correlation(q, m["tlt"], 63)
    rho21 = ms.stock_bond_correlation(q, m["tlt"], 21)
    off_high = q < 0.95 * q.rolling(63, min_periods=63).max()

    def sbc(rho):
        return ((rho > 0.25) & off_high).astype(float).where(rho.notna())

    tlt21 = m["tlt"].pct_change(21).reindex(q.index)
    ok = ((rho63 < 0) | (tlt21 > 0)).astype(float).where(rho63.notna())
    out["D41"] = [
        (
            "p",
            "step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high",
            "step",
            (on(sbc(rho63)), 1.25),
        ),
        (
            "a",
            "step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high",
            "step",
            (on(sbc(rho21)), 1.25),
        ),
        ("b", "re-entry only while rho(63) < 0 or TLT rising", "reentry", on(ok)),
    ]
    # D42 yield curve
    inv = on((m["t10y3m"] < 0).astype(float))
    out["D42"] = [
        ("p", "step x1.25 while 10y-3m < 0", "step", (inv, 1.25)),
        ("a", "5 calm readings to re-enter while 10y-3m < 0", "run", (inv, 5)),
        ("b", "step x1.25 while 10y-2y < 0", "step", (on((m["t10y2y"] < 0).astype(float)), 1.25)),
    ]
    # D45 bond variance risk premium (MOVE, TLT)
    bvrp = ms.bond_variance_premium(m["move"], m["tlt"])
    move = m["move"]
    out["D45"] = [
        (
            "p",
            "step x1.25: bond VRP > 85th pct",
            "step",
            (on(ms.above(bvrp, tq(bvrp, 0.85))), 1.25),
        ),
        (
            "a",
            "re-entry only while bond VRP < 75th pct",
            "reentry",
            on(ms.below(bvrp, tq(bvrp, 0.75))),
        ),
        ("b", "step x1.25: MOVE > 85th pct", "step", (on(ms.above(move, tq(move, 0.85))), 1.25)),
    ]
    # D46 NFCI (weekly, on its publication stamps)
    nf, an = m["nfci"], m["anfci"]

    def tight(x):
        return ((x > 0) & (x.diff(4) > 0)).astype(float).where(x.diff(4).notna())

    out["D46"] = [
        ("p", "step x1.25: NFCI > 0 and rising over 4 weeks", "step", (on(tight(nf)), 1.25)),
        (
            "a",
            "step x1.25: NFCI > 80th pct of 52 weeks",
            "step",
            (on(ms.above(nf, tq(nf, 0.8, 52))), 1.25),
        ),
        ("b", "step x1.25: ANFCI > 0 and rising", "step", (on(tight(an)), 1.25)),
        # Added when ALFRED's vintages arrived (round 2b): forms p and a on
        # NFCI as it was published each week, not as revised since.
        (
            "c",
            "step x1.25: point-in-time NFCI > 0 and rising",
            "step",
            (on(((m["nfci_pit"] > 0) & (m["nfci_pit_chg4"] > 0)).astype(float)), 1.25),
        ),
        (
            "d",
            "step x1.25: point-in-time NFCI > 80th pct of 52 weeks",
            "step",
            (on((m["nfci_pit_rank52"] > 0.8).astype(float)), 1.25),
        ),
    ]
    # D40, round 2b: the published commercial-paper spread, once fetched.
    cp_spread = (m["dcpf3m"] - m["dtb3"].reindex(m["dcpf3m"].index).ffill()).dropna()
    out["D40"].append(
        (
            "c",
            "pause: 3m AA financial CP - 3m bill > 85th pct and rising",
            "pause",
            on(ms.rising_above_quantile(cp_spread, 0.85)),
        )
    )
    # D29 geopolitical risk (threats sub-index; stamped a week late)
    thr, gpr = m["gpr_threat"], m["gpr"]
    out["D29"] = [
        (
            "p",
            "pause 3 sessions after GPR threats > 95th pct",
            "pause",
            on(ms.hold_on(ms.above(thr, tq(thr, 0.95)), 3)),
        ),
        (
            "a",
            "pause 3 sessions after total GPR > 95th pct",
            "pause",
            on(ms.hold_on(ms.above(gpr, tq(gpr, 0.95)), 3)),
        ),
        (
            "b",
            "pause 3 sessions after GPR threats > 90th pct",
            "pause",
            on(ms.hold_on(ms.above(thr, tq(thr, 0.9)), 3)),
        ),
    ]
    # D30 risk aversion versus uncertainty
    ra, unc = m["bex_ra"], m["bex_unc"]
    unc_hi, unc_90 = ms.above(unc, tq(unc, 0.8)), ms.above(unc, tq(unc, 0.9))
    panic = (ms.above(ra, tq(ra, 0.8)) * (1 - unc_hi)).where(unc_hi.notna())
    out["D30"] = [
        (
            "p",
            "pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion",
            "multi",
            [("pause", on(unc_hi)), ("lot", (on(panic), 1.25))],
        ),
        ("a", "pause while uncertainty > 90th pct", "pause", on(unc_90)),
        (
            "b",
            "re-entry only while uncertainty is not rising (20 sessions)",
            "reentry",
            on((unc.diff(20) <= 0).astype(float).where(unc.diff(20).notna())),
        ),
    ]
    # D36 gold over platinum
    z_etf = ms.gold_platinum_z(m["gld"], m["pplt"])
    z_fut = ms.gold_platinum_z(m["gcf"], m["plf"])
    out["D36"] = [
        (
            "p",
            "lot x1.25 while GLD/PPLT z > +0.5",
            "lot",
            (on(ms.above(z_etf, z_etf * 0 + 0.5)), 1.25),
        ),
        (
            "a",
            "re-entry only while GLD/PPLT z > +0.5",
            "reentry",
            on(ms.above(z_etf, z_etf * 0 + 0.5)),
        ),
        (
            "b",
            "lot x1.25 while gold/platinum futures z > +0.5",
            "lot",
            (on(ms.above(z_fut, z_fut * 0 + 0.5)), 1.25),
        ),
    ]
    # D44 short-sale volume ratio (FINRA Reg SHO, QQQ)
    sv = m["qqq_short"]
    if sv.empty:  # FINRA's files not fetched yet: D44 waits for them
        return out
    spike = ms.short_volume_spike(sv, q, 0.85)
    out["D44"] = [
        ("p", "tighten 25% after a heavy-shorting up day", "tighten", (on(spike), 0.25)),
        (
            "a",
            "tighten 25% after an up day with the 5-day EMA of shorting high",
            "tighten",
            (on(ms.short_volume_spike(sv, q, 0.85, ema=5)), 0.25),
        ),
        ("b", "pause 2 sessions after a heavy-shorting up day", "pause", on(ms.hold_on(spike, 2))),
    ]
    return out


# --------------------------------------------------------------- the maps


def _incumbent(fund: str) -> dict:
    from research.strategies import market_state_signals as ms
    from research.strategies.natr_regime import wilder_natr

    daily = fund_daily(fund)
    return ms.build_regime(wilder_natr(daily, 14), daily["close"])


def form_maps(fund: str, kind: str, payload) -> tuple[dict, dict]:
    """(strategy params to inject, facts about the form)."""
    from datetime import date as _date

    import numpy as np

    from research.strategies import market_state_signals as ms
    from research.strategies.natr_regime import count_flips, wilder_natr

    daily = fund_daily(fund)
    natr = wilder_natr(daily, 14)
    close = daily["close"]

    def applied(flag, value=True):
        days = [ts.date() for ts in flag.index]
        v = flag.to_numpy(float)
        return {
            days[i + 1]: value for i in range(len(days) - 1) if np.isfinite(v[i]) and v[i] > 0.5
        }

    if kind == "multi":
        params, facts = {}, {"sessions": 0}
        for sub_kind, sub_payload in payload:
            p, f = form_maps(fund, sub_kind, sub_payload)
            params.update(p)
            facts["sessions"] += f["sessions"]
        return params, facts
    if kind == "pause":
        mapping = applied(payload)
        return {"caution_by_date": mapping}, {"sessions": len(mapping)}
    if kind in ("lot", "step", "tighten"):
        flag, value = payload
        mapping = applied(flag, float(value))
        return {MAP_KEYS[kind]: mapping}, {"sessions": len(mapping)}
    if kind == "regime":
        regime = ms.build_regime(payload, close, fallback=_incumbent(fund))
    elif kind == "reentry":
        days = [ts.date() for ts in payload.index]
        v = payload.to_numpy(float)
        blocked = {
            days[i + 1]: False for i in range(len(days) - 1) if np.isfinite(v[i]) and v[i] < 0.5
        }
        regime = ms.build_regime(natr, close, reentry_ok=blocked)
    elif kind == "veto":
        regime = ms.build_regime(natr, close, veto=applied(payload))
    elif kind == "keepcalm":
        regime = ms.build_regime(natr, close, keep_calm=applied(payload))
    elif kind == "run":
        flag, k = payload
        regime = ms.build_regime(natr, close, reentry_run=applied(flag, int(k)))
    else:
        raise ValueError(kind)
    first = min(regime) if regime else _date.today()
    return {"regime_by_date": regime}, {
        "sessions": sum(1 for v in regime.values() if v),
        "flips": count_flips(regime),
        "from": str(first),
    }


def _shift(payload, kind: str, offset: int):
    """The payload's signal moved `offset` sessions round its calendar."""
    import numpy as np
    import pandas as pd

    def roll(s):
        return pd.Series(np.roll(s.to_numpy(float), offset), index=s.index)

    if kind in ("pause", "reentry", "veto", "keepcalm"):
        return roll(payload)
    if kind in ("lot", "step", "tighten", "run"):
        flag, value = payload
        return (roll(flag), value)
    if kind == "multi":
        return [(k, _shift(p, k, offset)) for k, p in payload]
    raise ValueError(kind)


# --------------------------------------------------------------- the plan


@functools.cache
def fund_scale(fund: str) -> float:
    import numpy as np

    if fund == "TQQQ":
        return 1.0

    def vol(f):
        return float(np.log(du._regular_closes(f)).diff().dropna().std())

    return round(vol(fund) / vol("TQQQ"), 3)


def book(fund: str) -> dict:
    """config/daily_ultimate_tqqq.yaml, scaled to `fund`'s volatility."""
    config = dr._pinned_config()
    s = fund_scale(fund)
    if s != 1.0:
        p = config["strategy"]["strategy_params"]
        p["reversal_threshold"] = round(p["reversal_threshold"] * s, 6)
        p["reversal_target"] = round(p["reversal_target"] * s, 6)
        config["grid"] = {
            "steps": [round(config["grid"]["steps"][0] * s, 6)],
            "profit_targets": [round(config["grid"]["profit_targets"][0] * s, 6)],
        }
    config["backtest"]["symbol"] = fund
    return config


def _spec(stage: str, name: str, fund: str, maps: dict, **meta) -> dict:
    spec = du._spec(stage, du._name(stage, fund, "|", name), fund, book(fund), **meta)
    spec["maps"] = maps
    return spec


def plan_base() -> list[dict]:
    from research.strategies import market_state_signals as ms
    from research.strategies.natr_regime import wilder_natr

    out = []
    for fund in FUNDS:
        out.append(_spec("base", "plain", fund, {}, candidate="base", form="plain"))
        out.append(
            _spec(
                "base",
                "natr replica",
                fund,
                {"regime_by_date": _incumbent(fund)},
                candidate="base",
                form="replica",
            )
        )
        if fund == "TQQQ":
            # The regime measured on QQQ's bars instead of TQQQ's (lesson L15).
            q = market()["qqq_session"].reindex(fund_daily(fund).index)
            regime = ms.build_regime(wilder_natr(q, 14), fund_daily(fund)["close"])
            out.append(
                _spec(
                    "base",
                    "natr on qqq",
                    fund,
                    {"regime_by_date": regime},
                    candidate="base",
                    form="natr-qqq",
                )
            )
    return out


def plan_forms() -> list[dict]:
    out = []
    for fund in FUNDS:
        for cand, forms in candidate_forms(fund).items():
            for form, label, kind, payload in forms:
                maps, facts = form_maps(fund, kind, payload)
                out.append(
                    _spec(
                        "forms",
                        f"{cand} {form}",
                        fund,
                        maps,
                        candidate=cand,
                        form=form,
                        label=label,
                        kind=kind,
                        **facts,
                    )
                )
    return out


def plan_null() -> list[dict]:
    rng = random.Random(NULL_SEED)
    out = []
    for fund in FUNDS:
        n = len(fund_daily(fund))
        for cand, forms in candidate_forms(fund).items():
            _form, _label, kind, payload = forms[0]
            if kind == "regime":
                continue
            for i in range(NULL_SHIFTS):
                offset = rng.randrange(252, n - 252)
                maps, facts = form_maps(fund, kind, _shift(payload, kind, offset))
                out.append(
                    _spec(
                        "null",
                        f"{cand} p shift{i:02d}",
                        fund,
                        maps,
                        candidate=cand,
                        form="p",
                        kind=kind,
                        shift=offset,
                        **facts,
                    )
                )
    return out


# Chosen AFTER the forms stage, from its best variants: the null of a variant
# that looked good, so the report can say whether its dates mattered. Labelled
# post hoc wherever it is quoted; it does not change which forms were run.
POST_HOC = (
    ("TQQQ", "D15", "b"),
    ("TQQQ", "D25", "b"),
    ("TQQQ", "D39", "a"),
    ("TQQQ", "D45", "b"),
    ("TQQQ", "D12", "b"),
    ("RSP", "D27", "a"),
)


# Round 2b: the point-in-time and published-spread forms that arrived with
# the fetched data (D40 c, D46 c) get the primary forms' null.
LATE_PRIMARY = (
    ("TQQQ", "D40", "c"),
    ("RSP", "D40", "c"),
    ("TQQQ", "D46", "c"),
    ("RSP", "D46", "c"),
)


def plan_nullx(cells=POST_HOC, seed_offset: int = 1, stage: str = "nullx") -> list[dict]:
    rng = random.Random(NULL_SEED + seed_offset)
    out = []
    for fund, cand, form in cells:
        n = len(fund_daily(fund))
        _, _, kind, payload = next(f for f in candidate_forms(fund)[cand] if f[0] == form)
        for i in range(NULL_SHIFTS):
            offset = rng.randrange(252, n - 252)
            maps, facts = form_maps(fund, kind, _shift(payload, kind, offset))
            out.append(
                _spec(
                    stage,
                    f"{cand} {form} shift{i:02d}",
                    fund,
                    maps,
                    candidate=cand,
                    form=form,
                    kind=kind,
                    shift=offset,
                    **facts,
                )
            )
    return out


PLANS = {
    "base": plan_base,
    "forms": plan_forms,
    "null": plan_null,
    "nullx": plan_nullx,
    "null2b": lambda: plan_nullx(LATE_PRIMARY, 2, "null2b"),
}


# --------------------------------------------------------------- running


def run(spec: dict) -> dict:
    from research.strategies.daily_ultimate_forms import DailyUltimateForms

    maps = spec.pop("maps", {})

    def prepare(kwargs, frame):
        kwargs["strategy_class"] = DailyUltimateForms
        kwargs["strategy_params_grid"] = [{**p, **maps} for p in kwargs["strategy_params_grid"]]

    try:
        row = du.run_one(spec, prepare=prepare)
    except Exception as exc:  # recorded, not raised: one bad form must not stop the stage
        return {k: spec.get(k) for k in ("stage", "name", "fund", "meta")} | {"error": repr(exc)}
    row["windows"] = {
        "2017-21": du.window_metrics(row, None, du.SPLIT),
        "2022-on": du.window_metrics(row, du.SPLIT, None),
    }
    if spec["stage"] in ("null", "nullx", "null2b"):
        row.pop("equity", None)
    return row


def execute(specs: list[dict], out_dir: Path, jobs: int) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "results.jsonl"
    done = {r["name"] for r in du.load_results(out_dir) if not r.get("error")}
    todo = [s for s in specs if s["name"] not in done]
    print(f"{len(specs)} runs planned, {len(todo)} to run, {jobs} jobs", flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool, path.open("a") as fh:
        futures = {pool.submit(run, s): s["name"] for s in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            row = fut.result()
            fh.write(json.dumps(row, default=str) + "\n")
            fh.flush()
            m = row.get("metrics") or {}
            print(
                f"[{i}/{len(todo)}] {row['name']}: "
                + (row.get("error") or f"CAGR {m.get('cagr', 0):.2f} DD {m.get('max_dd', 0):.2f}"),
                flush=True,
            )


# --------------------------------------------------------------- the report


def _calmar(row: dict, window: str | None = None) -> float:
    m = row["metrics"] if window is None else row["windows"][window]
    return m["cagr"] / m["max_dd"] if m.get("max_dd") else float("nan")


def summarize(out_dir: Path) -> dict:
    """Every form against its fund's plain book, with the null's rank."""
    rows = [r for r in du.load_results(out_dir) if not r.get("error") and r.get("metrics")]
    base = {r["fund"]: r for r in rows if r["meta"].get("form") == "plain"}
    nulls: dict[tuple, list[float]] = {}
    for r in rows:
        if r["stage"] in ("null", "nullx", "null2b"):
            key = (r["fund"], r["meta"]["candidate"], r["meta"].get("form", "p"))
            nulls.setdefault(key, []).append(_calmar(r))
    summary = {"base": {}, "forms": []}
    for r in rows:
        if r["stage"] == "base":
            summary["base"][f"{r['fund']} {r['meta']['form']}"] = _facts(r)
    for r in rows:
        if r["stage"] != "forms":
            continue
        b = base.get(r["fund"])
        f = _facts(r)
        f.update(
            candidate=r["meta"]["candidate"],
            form=r["meta"]["form"],
            fund=r["fund"],
            label=r["meta"].get("label"),
            kind=r["meta"].get("kind"),
            sessions=r["meta"].get("sessions"),
            flips=r["meta"].get("flips"),
        )
        if b:
            bf = _facts(b)
            for k in ("cagr", "max_dd", "calmar", "cagr_17_21", "cagr_22_on", "dd_22_on", "y2022"):
                f[f"d_{k}"] = f[k] - bf[k]
        null = nulls.get((r["fund"], r["meta"]["candidate"], r["meta"]["form"]))
        if null:
            f["null_post_hoc"] = (r["fund"], r["meta"]["candidate"], r["meta"]["form"]) in POST_HOC
            f["null_n"] = len(null)
            f["null_rank"] = sum(1 for v in null if v < f["calmar"]) / len(null)
            f["null_median_calmar"] = sorted(null)[len(null) // 2]
        summary["forms"].append(f)
    return summary


def _facts(r: dict) -> dict:
    m, w = r["metrics"], r["windows"]
    return {
        "cagr": m["cagr"],
        "max_dd": m["max_dd"],
        "calmar": _calmar(r),
        "sharpe": m.get("sharpe"),
        "y2022": (m.get("years") or {}).get("2022"),
        "cagr_17_21": w["2017-21"].get("cagr"),
        "dd_17_21": w["2017-21"].get("max_dd"),
        "cagr_22_on": w["2022-on"].get("cagr"),
        "dd_22_on": w["2022-on"].get("max_dd"),
        "exposure": (r.get("exposure") or {}).get("avg_exposure"),
        "trades": (r.get("engine") or {}).get("Trade Count"),
        "signal_exits": (r.get("engine") or {}).get("Signal Exit Count"),
    }


def report(out_dir: Path) -> str:
    s = summarize(out_dir)
    (out_dir / "summary.json").write_text(json.dumps(s, indent=1, default=float))
    lines = ["# Market-state signals: engine results", ""]
    for k, f in s["base"].items():
        lines.append(
            f"- {k}: CAGR {f['cagr']:.2f}%, max DD {f['max_dd']:.2f}%, Calmar {f['calmar']:.3f}"
        )
    lines += [
        "",
        "| fund | cand | form | kind | sessions | dCAGR | dMaxDD | dCalmar | d2022 | null rank |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for f in sorted(s["forms"], key=lambda f: (f["fund"], int(f["candidate"][1:]), f["form"])):
        lines.append(
            f"| {f['fund']} | {f['candidate']} | {f['form']} | {f['kind']} | {f['sessions']} | "
            f"{f.get('d_cagr', float('nan')):+.2f} | {f.get('d_max_dd', float('nan')):+.2f} | "
            f"{f.get('d_calmar', float('nan')):+.3f} | {(f.get('d_y2022') or 0):+.2f} | "
            f"{f.get('null_rank', '')} |"
        )
    text = "\n".join(lines) + "\n"
    (out_dir / "report.md").write_text(text)
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--stage", choices=(*PLANS, "all"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--jobs", type=int, default=16)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.report:
        print(report(args.report))
        return 0
    if not (args.stage and args.out):
        parser.error("--stage and --out are required (or --report DIR)")
    stages = list(PLANS) if args.stage == "all" else [args.stage]
    specs = [s for st in stages for s in PLANS[st]()]
    if args.dry_run:
        for s in specs:
            print(s["name"], {k: v for k, v in s["meta"].items() if k != "label"})
        print(len(specs), "runs")
        return 0
    execute(specs, args.out, args.jobs)
    print(report(args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
