# Screen: Cross-Sectional Return Dispersion Gate (CSRD) (D11)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[cross-sectional-return-dispersion-gate.md](../../cross-sectional-return-dispersion-gate.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D11 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset.

## Adapter

`signal.py` calls `market_state_screens.exposure("D11", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | pause while the 21-session CSRD of nine sector ETFs is above its trailing 80th percentile | cash while CSRD(21) > its 80th percentile |
| `form=a` (variant a) | the same with a 63-session CSRD | cash while CSRD(63) > its 80th percentile |

Engine-only forms, which have no information reading and run in the engine study alone: `form=b` (variant b): widen the buy step x1.25 instead of pausing (engine only; its information is form p's).

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `XLK` | `data/external/yahoo_XLK.csv` | 0 |
| `XLF` | `data/external/yahoo_XLF.csv` | 0 |
| `XLV` | `data/external/yahoo_XLV.csv` | 0 |
| `XLE` | `data/external/yahoo_XLE.csv` | 0 |
| `XLI` | `data/external/yahoo_XLI.csv` | 0 |
| `XLY` | `data/external/yahoo_XLY.csv` | 0 |
| `XLP` | `data/external/yahoo_XLP.csv` | 0 |
| `XLU` | `data/external/yahoo_XLU.csv` | 0 |
| `XLB` | `data/external/yahoo_XLB.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
