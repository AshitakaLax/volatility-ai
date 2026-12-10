# Screen: NFCI Growth-at-Risk Gate (D46)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[nfci-growth-at-risk-gate.md](../../nfci-growth-at-risk-gate.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D46 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset.

## Adapter

`signal.py` calls `market_state_screens.exposure("D46", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | widen the step x1.25 while NFCI > 0 and higher than four weeks earlier | cash on that flag |
| `form=a` (variant a) | widen the step x1.25 while NFCI is above its trailing 52-week 80th percentile | cash on that flag |
| `form=b` (variant b) | form p on the adjusted index, ANFCI | cash on the ANFCI flag |
| `form=c` (variant c, added with its data) | form p on NFCI as published each week (ALFRED vintages; added when fetched) | cash on the point-in-time flag |
| `form=d` (variant d, added with its data) | form a on NFCI as published each week (rank among the vintage's previous 52 readings) | cash on the point-in-time percentile flag |

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `nfci` | `data/external/fred_NFCI.csv` | 0 |
| `anfci` | `data/external/fred_ANFCI.csv` | 0 |
| `nfci_pit` | `data/external/alfred_NFCI_LEVEL.csv` | 0 |
| `nfci_pit_chg4` | `data/external/alfred_NFCI_CHG4.csv` | 0 |
| `nfci_pit_rank52` | `data/external/alfred_NFCI_RANK52.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
