# Screen: HARQ Realized-Volatility Regime (D16)

Pre-registration for the isolated screen, written before the first run
(`.claude/skills/algo-research/references/evaluation-protocol.md`). Page:
[harq-realized-volatility-regime.md](../../harq-realized-volatility-regime.md). The engine study of the same forms on the
Daily Ultimate book (TQQQ and RSP): [market-state-signals.md](../../../research/market-state-signals.md).

## Form

The owner's rules allow D16 only as a component of the grid book, so the engine
study runs it as a pause, a buy-step or lot multiplier, a profit-target tightening,
a re-entry condition or a regime measure. The screen reads each of those forms as
information about the next session (`research/strategies/market_state_screens.py`):
a risk-off flag is cash, a lot multiplier is the exposure, a re-entry condition is
long-or-cash, and a regime measure is long while it is below the median of its last
100 readings. The signal is QQQ's market state (or the outside series named below),
the same for every asset.

## Adapter

`signal.py` calls `market_state_screens.exposure("D16", bars, extras, form)`, which
computes the rule with `research/strategies/market_state_signals.py`, the module the
engine study's maps come from. Every rolling window and threshold is computed inside
the adapter, so the harness's truncation audit covers it. The causality audit uses 6 truncation points per asset and set: the rule refits a model at every cut.

## Parameter sets

Chosen before any run, from the candidate list's own baseline and variants; the
first decides the tier.

| Set | Engine form | Screen reading |
|---|---|---|
| `form=p` (primary) | replace NATR(14) in the regime with the square root of the HARQ one-day forecast (fund's own 5-minute bars) | long while sqrt(HARQ forecast) < its 100-session median |
| `form=a` (variant a) | the same with plain HAR (the control: is the quarticity term doing anything) | long while sqrt(HAR forecast) < its median |

Engine-only forms, which have no information reading and run in the engine study alone: `form=b` (variant b): flip veto: a calm book stays calm on a high-quarticity day (engine only).

## Asset spread

TQQQ RSP QQQ SPY IWM TLT GLD AAPL: the core seven and RSP, the owner's second fund. No probes. Daily
closes from `data/external/` (Yahoo), decisions traded at the next close, 5 bps per
unit of turnover, no cash yield.

## Data

| Extra | File | Lag (sessions) |
|---|---|---|
| `qqq_rv` | `data/derived/market_state/qqq_rv.csv` | 0 |
| `qqq_rq` | `data/derived/market_state/qqq_rq.csv` | 0 |

Each outside file's stamps carry its publication lag (`research/ml/sources.py`), so
every extra is passed at lag 0. The `data/derived/market_state/` series are built by
`tools/build_market_state_inputs.py` from the warehouse's minute bars (QQQ and SPY,
from 2016-01-04) and the engine's FOMC and earnings calendars; nothing was fetched.

## Expectations

A tier of moderate or better on the primary form, or a clear effect on TQQQ, would
make the engine study's result the one to weigh for a configuration change. A
negligible or harmful screen, with an engine result inside its null, leaves the
candidate `reference_only`.
