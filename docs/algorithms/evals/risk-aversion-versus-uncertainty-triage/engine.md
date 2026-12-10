# Engine layer: Risk Aversion versus Uncertainty Triage (D30)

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
| p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | TQQQ | 771 | 44.24% | 26.44% | 1.673 | -3.69% | 26.35% | -3.99 | -3.45 | +0.059 | 0.90 of 20 |
| a: pause while uncertainty > 90th pct | TQQQ | 343 | 48.21% | 24.27% | 1.986 | -4.89% | 28.27% | -0.02 | -5.62 | +0.373 | - |
| b: re-entry only while uncertainty is not rising (20 sessions) | TQQQ | 1141 | 45.28% | 29.66% | 1.527 | -12.87% | 24.92% | -2.95 | -0.23 | -0.087 | - |
| p: pause while uncertainty > 80th pct; lots x1.25 in panic-only risk aversion | RSP | 771 | 5.55% | 24.86% | 0.223 | -1.85% | 4.42% | +0.02 | +3.83 | -0.040 | 0.65 of 20 |
| a: pause while uncertainty > 90th pct | RSP | 343 | 5.71% | 21.38% | 0.267 | -8.59% | 3.12% | +0.18 | +0.35 | +0.004 | - |
| b: re-entry only while uncertainty is not rising (20 sessions) | RSP | 1380 | 3.86% | 22.89% | 0.168 | -11.02% | 0.80% | -1.67 | +1.87 | -0.094 | - |

Engine: pause while UNC > 80th percentile plus lots x1.25 in panic-only risk aversion: TQQQ CAGR -3.99 points, drawdown -3.45, Calmar +0.059, 2022 +8.6, null rank 0.90; pause while UNC > 90th: -0.02 points, drawdown -5.62, Calmar +0.373, 2022 +7.4; re-entry while UNC not rising: -2.95. RSP: +0.02 (drawdown +3.83), +0.18, -1.67. Screen: marginal, skill +34.
