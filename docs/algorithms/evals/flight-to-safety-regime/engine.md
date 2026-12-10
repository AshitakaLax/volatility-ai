# Engine layer: Flight-to-Safety Regime (D34)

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
| p: pause 5 sessions after an FTS day | TQQQ | 265 | 48.73% | 29.89% | 1.630 | -12.26% | 27.03% | +0.50 | -0.00 | +0.017 | 0.65 of 20 |
| a: regime exit (veto) after an FTS day | TQQQ | 1164 | 45.06% | 32.01% | 1.407 | -13.98% | 28.04% | -3.17 | +2.12 | -0.206 | - |
| b: no re-entry for 10 sessions after an FTS cluster | TQQQ | 1183 | 48.51% | 30.06% | 1.614 | -12.31% | 27.96% | +0.28 | +0.17 | +0.000 | - |
| p: pause 5 sessions after an FTS day | RSP | 265 | 5.42% | 21.02% | 0.258 | -10.24% | 2.25% | -0.11 | +0.00 | -0.005 | 0.45 of 20 |
| a: regime exit (veto) after an FTS day | RSP | 1431 | 5.16% | 20.93% | 0.247 | -10.24% | 1.63% | -0.36 | -0.09 | -0.016 | - |
| b: no re-entry for 10 sessions after an FTS cluster | RSP | 1447 | 5.23% | 21.22% | 0.247 | -10.23% | 2.09% | -0.29 | +0.20 | -0.016 | - |

Engine: pause 5 sessions after an FTS day: TQQQ +0.50 points, drawdown 0.00, null rank 0.65; regime exit after an FTS day: -3.17 points, drawdown +2.12; no re-entry for 10 sessions after a cluster: +0.28. RSP: -0.11, -0.36, -0.29. Screen: moderate, skill +52.
