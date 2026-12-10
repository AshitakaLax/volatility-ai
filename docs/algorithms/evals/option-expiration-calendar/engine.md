# Engine layer: Option-Expiration Calendar (D22)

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
| p: step x1.25 the session after monthly OpEx | TQQQ | 131 | 48.26% | 29.81% | 1.619 | -12.26% | 26.19% | +0.03 | -0.08 | +0.005 | 0.55 of 20 |
| a: tighten 20% on OpEx day | TQQQ | 131 | 47.88% | 29.87% | 1.603 | -12.27% | 25.67% | -0.35 | -0.02 | -0.010 | - |
| b: step x1.25 the session after quarterly OpEx | TQQQ | 43 | 48.25% | 29.89% | 1.614 | -12.26% | 26.21% | +0.02 | +0.00 | +0.001 | - |
| p: step x1.25 the session after monthly OpEx | RSP | 131 | 5.54% | 21.01% | 0.264 | -10.21% | 2.46% | +0.02 | -0.02 | +0.001 | 0.65 of 20 |
| a: tighten 20% on OpEx day | RSP | 131 | 5.56% | 20.97% | 0.265 | -10.24% | 2.48% | +0.04 | -0.06 | +0.003 | - |
| b: step x1.25 the session after quarterly OpEx | RSP | 43 | 5.53% | 21.02% | 0.263 | -10.25% | 2.46% | +0.01 | -0.01 | +0.000 | - |

Engine: step x1.25 after OpEx +0.03 points of CAGR on TQQQ (null rank 0.55); tightening on OpEx day -0.35; quarterly only +0.02; RSP within 0.05. Screen: harmful, skill -48.
