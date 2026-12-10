# Screen: Realized Semibeta Re-entry Filter (D32)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[realized-semibeta-reentry.md](../../realized-semibeta-reentry.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D32 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset. The lot forms lever to 1.25, so the run passes `--max-exposure 1.25`.

## Adapter

`signal.py` calls `market_state_screens.exposure("D32", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | after a regime exit, re-enter only while QQQ's 21-session beta^N on SPY is above its trailing median | long only while beta^N(21) > its median |
| `form=a` (variant a) | the same with a 5-session beta^N | long only while beta^N(5) > its median |
| `form=b` (variant b) | calm-grid lots x1.25 while beta^N(21) is above its trailing 75th percentile | exposure 1.25 on that flag |

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `qqq_spy_nn` | `data/derived/market_state/qqq_spy_nn.csv` | 0 |
| `qqq_spy_mn` | `data/derived/market_state/qqq_spy_mn.csv` | 0 |
| `qqq_spy_m2` | `data/derived/market_state/qqq_spy_m2.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
