# Engine layer: MAX Lottery-Return Gate (D25)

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
| p: tighten 25%: MAX(21) > 85th pct | TQQQ | 504 | 48.39% | 29.87% | 1.620 | -12.25% | 26.22% | +0.16 | -0.03 | +0.007 | 0.50 of 20 |
| a: tighten 25%: MAX3(21) > 85th pct | TQQQ | 476 | 47.89% | 29.93% | 1.600 | -12.27% | 25.92% | -0.34 | +0.04 | -0.014 | - |
| b: pause 3 sessions after MAX(21) > 85th pct | TQQQ | 543 | 45.87% | 23.35% | 1.965 | -3.31% | 26.41% | -2.36 | -6.55 | +0.351 | 0.95 of 20 |
| p: tighten 25%: MAX(21) > 85th pct | RSP | 504 | 5.72% | 20.92% | 0.273 | -10.40% | 2.67% | +0.19 | -0.11 | +0.011 | 0.95 of 20 |
| a: tighten 25%: MAX3(21) > 85th pct | RSP | 476 | 5.57% | 21.03% | 0.265 | -10.37% | 2.55% | +0.05 | +0.00 | +0.002 | - |
| b: pause 3 sessions after MAX(21) > 85th pct | RSP | 543 | 5.60% | 21.61% | 0.259 | -5.77% | 3.24% | +0.08 | +0.59 | -0.003 | - |

Engine: tighten targets 25% while MAX(21) > its 85th percentile: TQQQ +0.16 points, null rank 0.50; MAX3: -0.34; pause 3 sessions after the flag: CAGR -2.36 (2017-21 -5.7, 2022 on +0.2), drawdown -6.55, Calmar +0.351, 2022 +9.0, post-hoc null rank 0.95 (null median Calmar 1.27). RSP: +0.19, +0.05, +0.08. Screen: negligible, skill +0.
