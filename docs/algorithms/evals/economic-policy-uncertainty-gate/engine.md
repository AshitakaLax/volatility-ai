# Engine layer: Economic Policy Uncertainty Gate (D39)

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
| p: pause: EPU EMA(5) > 90th pct | TQQQ | 238 | 49.09% | 25.81% | 1.902 | -6.92% | 26.37% | +0.86 | -4.08 | +0.288 | 0.95 of 20 |
| a: pause: EPU EMA(5) > 85th pct | TQQQ | 363 | 47.90% | 24.35% | 1.967 | -4.82% | 27.36% | -0.33 | -5.54 | +0.354 | 0.90 of 20 |
| b: tighten 20%: EPU EMA(5) > 90th pct | TQQQ | 238 | 48.25% | 29.86% | 1.616 | -12.25% | 25.98% | +0.02 | -0.03 | +0.002 | - |
| p: pause: EPU EMA(5) > 90th pct | RSP | 238 | 5.49% | 21.02% | 0.261 | -10.24% | 2.35% | -0.03 | -0.00 | -0.001 | 0.80 of 20 |
| a: pause: EPU EMA(5) > 85th pct | RSP | 363 | 5.18% | 21.23% | 0.244 | -10.23% | 2.00% | -0.34 | +0.21 | -0.018 | - |
| b: tighten 20%: EPU EMA(5) > 90th pct | RSP | 238 | 5.48% | 21.03% | 0.261 | -10.23% | 2.39% | -0.04 | +0.00 | -0.002 | - |

Engine: pause while EPU's 5-session EMA is above its 90th percentile: TQQQ CAGR +0.86 points, drawdown -4.08 (29.9% to 25.8%), Calmar +0.288, 2022 +5.3 points, null rank 0.95 (19 of 20); at the 85th percentile +0.354 Calmar (post-hoc null 0.90); tightening instead of pausing: no effect. RSP: every form within 0.35 points. Screen: moderate, skill +32.
