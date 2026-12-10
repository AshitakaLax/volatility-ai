# Engine layer: Variance Risk Premium Timing (D18)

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
| p: re-entry only while VRP > 0 | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: re-entry only while VRP > median | TQQQ | 833 | 31.66% | 36.28% | 0.873 | -15.19% | 10.17% | -16.57 | +6.39 | -0.741 | - |
| b: lot x1.25: VRP > 75th pct | TQQQ | 584 | 47.78% | 29.99% | 1.593 | -12.29% | 26.13% | -0.45 | +0.09 | -0.020 | - |
| p: re-entry only while VRP > 0 | RSP | 1464 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.15 of 20 |
| a: re-entry only while VRP > median | RSP | 1095 | 3.13% | 21.20% | 0.148 | -11.89% | 0.46% | -2.39 | +0.18 | -0.115 | - |
| b: lot x1.25: VRP > 75th pct | RSP | 584 | 5.53% | 21.02% | 0.263 | -10.24% | 2.46% | +0.01 | -0.00 | +0.001 | - |

Engine: VRP > 0 left the book unchanged (it never bound); VRP above its median as a re-entry condition cost TQQQ 16.6 points of CAGR and 6.4 of drawdown, RSP 2.4 points; lots x1.25 on high VRP -0.45 points on TQQQ. Screen: harmful, skill -94.
