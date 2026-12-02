# Asset compatibility

`asset_classes` says where an algorithm can work, whether or not the owner's rules allow
trading it there. `schema.yaml` gives each class a `scope`: `in` means tradeable under the
rules; `out` means excluded today (roadmap items 11-15 are owner decisions). Record both,
because "works on futures, which we cannot trade" is useful knowledge, and the rules may
change.

## Contents

1. Deciding compatibility
2. Class by class
3. Leveraged ETFs: what transfers and what does not
4. Choosing the evaluation spread

## 1. Deciding compatibility

An algorithm works on an asset class when the class has the property the algorithm
harvests, and the class can carry out the positions the algorithm takes. Give a basis for
every class you list:

- **Published**: the defining study or a replication tested it there. Cite it.
- **Measured**: this repository's evaluation (`evals/<slug>/`) or a ledger measurement.
  Probes count, with their numbers.
- **Mechanism**: reasoned from the property the algorithm needs. Name the property, and
  how to check it if you can.

The properties that decide most cases:

| The algorithm needs | Present in | Check |
|---|---|---|
| Trend persistence (momentum, breakouts, MA filters) | futures, FX, index and commodity ETFs over months; individual stocks cross-sectionally | variance ratio VR(k) > 1 (`tools/screen_instruments.py`); published TSMOM coverage |
| Short-horizon mean reversion (bands, RSI, the grid itself) | range-bound or volatile indices, leveraged ETFs intraday, single stocks short term | VR(k) < 1; Hurst < 0.5 (`research/catalog`, C-MR4) |
| Volatility clustering (vol targeting, NATR regimes) | nearly every liquid market | autocorrelation of absolute returns |
| A cross-section (factor ranking, rotation) | a stock universe; sets of sector or country ETFs | at least ~10 comparable members |
| Carry or roll (term structure, funding, dividends) | futures, FX, crypto perpetuals, bonds | a carry series exists |
| A short leg (pairs, market-neutral, long/short factors) | anything shortable | the owner's rules exclude it |
| Options or volatility products | optionable underlyings | the rules exclude it |
| Fundamentals | individual stocks, stock universes | point-in-time data (roadmap §4) |
| An order book or ticks (microstructure, market making) | listed equities, futures, crypto venues | Level 2 data (roadmap §3, §9) |

## 2. Class by class

| Class | Scope | Typical fit | Notes |
|---|---|---|---|
| `index_etfs` | in | trend filters, vol targeting, regimes, the grid | the default home of single-asset rules |
| `leveraged_etfs` | in | the project's main instrument | see section 3 |
| `sector_etfs` | in | rotation, relative strength, cross-sectional momentum | a small cross-section (11 SPDRs) |
| `bond_etfs` | in | duration momentum, risk parity legs, defensive rotation | TLT's regimes differ from equities': a good contrast asset |
| `commodity_etfs` | in | trend following, diversification | contango drag in futures-based ETFs (USO) |
| `currency_etfs` | in | carry and momentum, in diluted form | thin; UUP / FXE / FXY |
| `individual_stocks` | in | single-name rules, gap and earnings rules | idiosyncratic jumps; corporate actions |
| `stock_universe` | in | factors, cross-sectional ranking | needs a survivorship-free universe (roadmap §5); not available today |
| `futures` | out | trend following (the literature's home), carry, basis | no data or execution here (roadmap §13) |
| `options` | out | volatility premia, hedges, income | roadmap §12 |
| `fx` | out | carry, momentum | spot and forwards; currency ETFs are the in-scope route |
| `crypto` | out | momentum, funding carry, 24/7 microstructure | BTC-USD daily closes exist in the Yahoo registry, as a probe |
| `volatility_etps` | out | term-structure strategies | the rules exclude VIXY / UVXY |
| `inverse_etfs` | out | regime sleeves | the rules exclude them (ledger X6) |

## 3. Leveraged ETFs: what transfers and what does not

A 3× daily-reset ETF is not 3× its index over any horizon longer than a day:

- **Volatility drag.** The fund's return over a period is roughly 3 × the index's
  return minus about 3 × σ² × t (σ² being the index's daily variance). Sideways, volatile
  markets erode it even when the index ends flat.
- **Drawdowns are about three times deeper,** so a rule that is slow to step aside pays
  at leverage (TQQQ fell about 82% in 2022 while QQQ fell about 35%). Faster exits
  matter more here.
- **Signals transfer better from the index.** A trend or volatility signal computed on
  QQQ is cleaner than one computed on TQQQ, whose own trailing return can be negative
  while QQQ's is positive (lesson L15; RK1's open question).
- **The regime design is a leveraged-ETF design** (L16): sidestepping a catastrophic
  drawdown pays at 3×; on an unleveraged fund the same gate mostly halves return and
  drawdown together.

So an algorithm that works on `index_etfs` usually applies to `leveraged_etfs` with a
different trade-off. List `leveraged_etfs` when the published evidence or this
repository's evaluation covers TQQQ, SOXL or UPRO, or when the mechanism plainly
carries over. Say which, and evaluate on TQQQ (core) to find out.

## 4. Choosing the evaluation spread

The core spread is fixed so tiers compare across algorithms: TQQQ, QQQ, SPY, IWM, TLT,
GLD, AAPL.

- **TQQQ**: the instrument the project trades.
- **QQQ**: its index, the correction reference and the regime source.
- **SPY**: the broad market.
- **IWM**: small caps, more range-bound than the Nasdaq-100.
- **TLT**: long Treasuries, whose regimes often oppose equities'.
- **GLD**: a non-equity trend and diversification asset.
- **AAPL**: one large stock, with idiosyncratic jumps.

Add extras the algorithm's classes call for:

- a sector rule adds sector ETFs;
- a currency rule adds UUP or FXE;
- a crypto-native rule adds BTC-USD (and ETH-USD) as `--probes`.

Probes report compatibility and never decide the tier, because the owner cannot trade
them.

When the core cannot be assembled (no data, and the user declines a fetch), evaluate
what can be, and say that the tier is `invalid` until three core assets with five years
each are available. Do not quietly swap in other assets.
