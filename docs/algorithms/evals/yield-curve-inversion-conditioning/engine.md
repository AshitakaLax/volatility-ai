# Engine layer: Yield-Curve Inversion Conditioning (D42)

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
| p: step x1.25 while 10y-3m < 0 | TQQQ | 741 | 47.20% | 29.92% | 1.577 | -12.25% | 24.24% | -1.03 | +0.03 | -0.036 | 0.05 of 20 |
| a: 5 calm readings to re-enter while 10y-3m < 0 | TQQQ | 1147 | 46.27% | 30.68% | 1.508 | -12.33% | 24.39% | -1.96 | +0.78 | -0.105 | - |
| b: step x1.25 while 10y-2y < 0 | TQQQ | 546 | 47.66% | 29.94% | 1.592 | -12.26% | 25.20% | -0.57 | +0.05 | -0.022 | - |
| p: step x1.25 while 10y-3m < 0 | RSP | 741 | 5.59% | 21.04% | 0.266 | -10.27% | 2.60% | +0.07 | +0.01 | +0.003 | 0.40 of 20 |
| a: 5 calm readings to re-enter while 10y-3m < 0 | RSP | 1424 | 5.17% | 21.13% | 0.245 | -11.39% | 1.88% | -0.35 | +0.11 | -0.018 | - |
| b: step x1.25 while 10y-2y < 0 | RSP | 546 | 5.60% | 21.02% | 0.267 | -10.25% | 2.61% | +0.08 | +0.00 | +0.004 | - |

Engine: step x1.25 while 10y-3m < 0: TQQQ -1.03 points of CAGR, drawdown +0.03; 5 calm readings to re-enter while inverted -1.96; 10y-2y -0.57; RSP within 0.1. Screen: harmful, skill -27.
