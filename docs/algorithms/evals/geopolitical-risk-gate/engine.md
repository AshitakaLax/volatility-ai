# Engine layer: Geopolitical Risk Gate (D29)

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
| p: pause 3 sessions after GPR threats > 95th pct | TQQQ | 426 | 45.34% | 28.69% | 1.580 | -12.35% | 23.08% | -2.89 | -1.21 | -0.033 | 0.40 of 20 |
| a: pause 3 sessions after total GPR > 95th pct | TQQQ | 393 | 46.12% | 26.33% | 1.752 | -12.34% | 23.75% | -2.11 | -3.56 | +0.138 | - |
| b: pause 3 sessions after GPR threats > 90th pct | TQQQ | 731 | 43.40% | 27.03% | 1.606 | -13.07% | 21.04% | -4.83 | -2.87 | -0.008 | - |
| p: pause 3 sessions after GPR threats > 95th pct | RSP | 426 | 5.61% | 20.58% | 0.272 | -10.23% | 2.52% | +0.08 | -0.45 | +0.010 | 0.75 of 20 |
| a: pause 3 sessions after total GPR > 95th pct | RSP | 393 | 5.74% | 20.72% | 0.277 | -10.24% | 2.53% | +0.22 | -0.31 | +0.014 | - |
| b: pause 3 sessions after GPR threats > 90th pct | RSP | 731 | 4.86% | 21.04% | 0.231 | -10.17% | 2.07% | -0.67 | +0.02 | -0.032 | - |

Engine: pause 3 sessions after GPR threats > 95th percentile: TQQQ CAGR -2.89 points, drawdown -1.21, Calmar -0.033, null rank 0.40; total GPR -2.11 points, drawdown -3.56 (Calmar +0.138); 90th percentile -4.83. RSP: +0.08 (null 0.75), +0.22, -0.67. Screen: harmful, skill -80.
