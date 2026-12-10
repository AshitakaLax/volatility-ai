# Engine layer: High-Volume Return Premium (D24)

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
| p: re-entry only after an up-day volume shock (10 sessions) | TQQQ | 541 | 22.42% | 34.33% | 0.653 | -11.15% | 13.64% | -25.81 | +4.44 | -0.960 | 0.10 of 20 |
| a: lot x1.25 after a high-volume down day | TQQQ | 245 | 48.03% | 29.93% | 1.605 | -12.26% | 25.88% | -0.20 | +0.04 | -0.009 | - |
| b: re-entry only after a 5-day volume shock (10 sessions) | TQQQ | 297 | 15.00% | 35.84% | 0.419 | -17.24% | 9.46% | -33.23 | +5.94 | -1.195 | - |
| p: re-entry only after an up-day volume shock (10 sessions) | RSP | 730 | 1.97% | 23.26% | 0.085 | 1.83% | 0.14% | -3.55 | +2.23 | -0.178 | 0.25 of 20 |
| a: lot x1.25 after a high-volume down day | RSP | 245 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | -0.00 | +0.000 | - |
| b: re-entry only after a 5-day volume shock (10 sessions) | RSP | 509 | 2.32% | 22.52% | 0.103 | 3.62% | -0.06% | -3.21 | +1.50 | -0.160 | - |

Engine: re-entry only within 10 sessions of an up-day volume shock: TQQQ CAGR -25.8 points, drawdown +4.4, null rank 0.10; 5-day shock form -33.2; RSP -3.6 and -3.2; lot boost -0.2. Screen: harmful, skill -40.
