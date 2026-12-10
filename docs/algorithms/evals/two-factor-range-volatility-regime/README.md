# Screen: Two-Factor Range-Based Volatility Regime (SV2F) (D35)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[two-factor-range-volatility-regime.md](../../two-factor-range-volatility-regime.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D35 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset. The lot forms lever to 1.25, so the run passes `--max-exposure 1.25`.

## Adapter

`signal.py` calls `market_state_screens.exposure("D35", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it. The causality audit uses 3 truncation points per asset and set: the rule refits a model at every cut.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | replace NATR(14) with the persistent factor of a two-factor log-range model (expanding fit, refit every 63 sessions) | long while the persistent factor < its 100-session median |
| `form=a` (variant a) | calm-grid lots x1.25 on a transient-factor spike (> mean + 2 sd of 252) | exposure 1.25 on a transient spike |
| `form=b` (variant b) | form p fitted on a rolling 252-session window | long while the 252-fit persistent factor < its median |

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `qqq_high` | `data/derived/market_state/qqq_high.csv` | 0 |
| `qqq_low` | `data/derived/market_state/qqq_low.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
