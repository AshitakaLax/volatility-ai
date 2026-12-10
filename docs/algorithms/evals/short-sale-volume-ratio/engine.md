# Engine layer: Short-Sale Volume Ratio (D44)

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
| p: tighten 25% after a heavy-shorting up day | TQQQ | 96 | 48.40% | 29.16% | 1.660 | -12.24% | 26.07% | +0.17 | -0.73 | +0.046 | 1.00 of 20 |
| a: tighten 25% after an up day with the 5-day EMA of shorting high | TQQQ | 69 | 48.12% | 29.88% | 1.611 | -12.28% | 26.57% | -0.11 | -0.02 | -0.003 | - |
| b: pause 2 sessions after a heavy-shorting up day | TQQQ | 188 | 47.45% | 28.70% | 1.653 | -12.28% | 25.44% | -0.78 | -1.19 | +0.040 | - |
| p: tighten 25% after a heavy-shorting up day | RSP | 96 | 5.61% | 20.92% | 0.268 | -10.30% | 2.46% | +0.08 | -0.11 | +0.005 | 0.75 of 20 |
| a: tighten 25% after an up day with the 5-day EMA of shorting high | RSP | 69 | 5.55% | 20.96% | 0.265 | -10.43% | 2.31% | +0.03 | -0.06 | +0.002 | - |
| b: pause 2 sessions after a heavy-shorting up day | RSP | 188 | 5.78% | 20.85% | 0.277 | -10.32% | 2.66% | +0.26 | -0.17 | +0.015 | - |

Engine: tighten 25% after a heavily shorted up day: TQQQ CAGR +0.17 points, drawdown -0.73, Calmar +0.046, null rank 1.00; EMA form -0.11; pause 2 sessions -0.78 points, drawdown -1.19 (Calmar +0.040). RSP: +0.08 (null 0.75), +0.03, +0.26. Screen: moderate, skill +49.
