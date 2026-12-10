# Screen: Funding-Liquidity Spread Gate (D40)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[funding-liquidity-spread-gate.md](../../funding-liquidity-spread-gate.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D40 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset.

## Adapter

`signal.py` calls `market_state_screens.exposure("D40", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | pause while the OFR funding-stress index is above its trailing 85th percentile and higher than 5 sessions earlier | cash on that flag |
| `form=a` (variant a) | the same on SOFR minus the 3-month bill (from 2018) | cash on the SOFR spread flag |
| `form=b` (variant b) | after a regime exit, re-enter only while funding stress is below its trailing median | long only while funding stress < its median |
| `form=c` (variant c, added with its data) | pause while 3-month AA financial CP minus the 3-month bill is above its 85th percentile and rising (the published spread; added when FRED's DCPF3M was fetched) | cash on that flag |

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `fsi_funding` | `data/external/ofr_FSI_FUNDING.csv` | 0 |
| `sofr` | `data/external/fred_SOFR.csv` | 0 |
| `dgs3mo` | `data/external/fred_DGS3MO.csv` | 0 |
| `dcpf3m` | `data/external/fred_DCPF3M.csv` | 0 |
| `dtb3` | `data/external/fred_DTB3.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
