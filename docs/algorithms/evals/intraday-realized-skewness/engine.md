# Engine layer: Intraday Realized Skewness (D15)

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
| p: tighten 25%: RSK(5d) > 85th pct | TQQQ | 397 | 47.94% | 29.90% | 1.603 | -12.29% | 26.40% | -0.29 | +0.01 | -0.010 | 0.35 of 20 |
| a: tighten 25%: RSK(1d) > 85th pct | TQQQ | 391 | 47.89% | 30.05% | 1.594 | -12.32% | 27.10% | -0.34 | +0.16 | -0.020 | - |
| b: pause: RSK(5d) > 90th pct | TQQQ | 272 | 48.88% | 27.80% | 1.758 | -12.28% | 27.81% | +0.65 | -2.09 | +0.145 | 1.00 of 20 |
| p: tighten 25%: RSK(5d) > 85th pct | RSP | 397 | 5.64% | 20.90% | 0.270 | -10.32% | 2.46% | +0.11 | -0.12 | +0.007 | 0.75 of 20 |
| a: tighten 25%: RSK(1d) > 85th pct | RSP | 391 | 5.64% | 20.84% | 0.271 | -10.17% | 2.43% | +0.12 | -0.19 | +0.008 | - |
| b: pause: RSK(5d) > 90th pct | RSP | 272 | 5.85% | 21.10% | 0.277 | -7.25% | 3.34% | +0.33 | +0.08 | +0.015 | - |

Engine: tighten 25% while RSK(5d) > its 85th percentile: TQQQ -0.29 points, null rank 0.35; 1-day RSK -0.34; pause while RSK(5d) > its 90th percentile: CAGR +0.65 (2022 on +1.6), drawdown -2.09, Calmar +0.145, post-hoc null rank 1.00. RSP: +0.11, +0.12, +0.33. Screen: harmful, skill -25.
