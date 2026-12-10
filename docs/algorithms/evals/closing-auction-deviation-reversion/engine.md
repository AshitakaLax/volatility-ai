# Engine layer: Closing-Auction Deviation Reversion (D26)

Not a screen: the real engine, from the market-state study
([docs/research/market-state-signals.md](../../../research/market-state-signals.md)),
run by `tools/probe_market_state_signals.py` (stages `base`, `forms`, `null`). The Daily
Ultimate book (`config/daily_ultimate_tqqq.yaml`; RSP with its distances scaled to RSP's
volatility), causal intrabar fills, dynamic slippage, no cash yield, warehouse minute bars
from 2016-01-04, scored from 2017-01-03.

| Form | Fund | Sessions | CAGR | Max DD | Calmar | 2022 | 2022 on CAGR | ΔCAGR | ΔMax DD | ΔCalmar | Null rank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain book | TQQQ | - | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | | | | |
| plain book | RSP | - | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | | | | |
| p: take profits next session after an up close spike (0.3%) | TQQQ | 9 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.75 of 20 |
| a: lot x1.25 next session after a down close spike (0.3%) | TQQQ | 15 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: take profits next session after an up close spike (0.5%) | TQQQ | 2 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| p: take profits next session after an up close spike (0.3%) | RSP | 9 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.65 of 20 |
| a: lot x1.25 next session after a down close spike (0.3%) | RSP | 15 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | -0.00 | +0.00 | -0.000 | - |
| b: take profits next session after an up close spike (0.5%) | RSP | 2 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |

Engine: 9 up spikes, 15 down spikes: no form changed TQQQ's or RSP's CAGR by 0.01 points. Screen: harmful, skill -36.
