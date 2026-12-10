# Screen: Volume-Conditioned Return Autocorrelation (Llorente c2) (D23)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[volume-return-autocorrelation-c2.md](../../volume-return-autocorrelation-c2.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D23 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset. The lot forms lever to 1.25, so the run passes `--max-exposure 1.25`.

## Adapter

`signal.py` calls `market_state_screens.exposure("D23", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it. The causality audit uses 6 truncation points per asset and set: the rule refits a model at every cut.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | pause the session after a high-volume (z > 1) QQQ down day while the 63-session c2 is positive | cash on that flag |
| `form=a` (variant a) | the same with a 126-session c2 | cash on that flag (126) |
| `form=b` (variant b) | calm-grid lots x1.25 after a high-volume down day while c2 is negative | exposure 1.25 on that flag |

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `qqq` | `data/external/yahoo_QQQ.csv` | 0 |
| `qqq_yvolume` | `data/derived/market_state/qqq_yvolume.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
