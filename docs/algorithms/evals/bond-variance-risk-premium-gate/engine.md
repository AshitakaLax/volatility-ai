# Engine layer: Bond Variance Risk Premium Gate (D45)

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
| p: step x1.25: bond VRP > 85th pct | TQQQ | 539 | 48.69% | 29.89% | 1.629 | -12.26% | 26.96% | +0.46 | +0.00 | +0.015 | 0.55 of 20 |
| a: re-entry only while bond VRP < 75th pct | TQQQ | 970 | 44.46% | 29.89% | 1.487 | -12.26% | 19.79% | -3.77 | +0.00 | -0.126 | - |
| b: step x1.25: MOVE > 85th pct | TQQQ | 534 | 49.17% | 28.69% | 1.714 | -12.15% | 27.50% | +0.94 | -1.21 | +0.101 | 1.00 of 20 |
| p: step x1.25: bond VRP > 85th pct | RSP | 539 | 5.53% | 21.02% | 0.263 | -10.24% | 2.47% | +0.01 | +0.00 | +0.000 | 0.00 of 20 |
| a: re-entry only while bond VRP < 75th pct | RSP | 1193 | 4.25% | 21.02% | 0.202 | -10.24% | -0.02% | -1.27 | +0.00 | -0.060 | - |
| b: step x1.25: MOVE > 85th pct | RSP | 534 | 5.57% | 21.04% | 0.265 | -10.22% | 2.46% | +0.05 | +0.01 | +0.002 | - |

Engine: step x1.25 while the bond VRP proxy is above its 85th percentile: TQQQ +0.46 points, drawdown 0.00, null rank 0.55 (271 of 539 flagged sessions calm); re-entry only below its 75th percentile: -3.77; step x1.25 while MOVE is above its 85th percentile: CAGR +0.94 (2022 on +1.3), drawdown -1.21, Calmar +0.101, post-hoc null rank 1.00. RSP: +0.01, -1.27, +0.05. Screen: decisive, skill +94, every parameter set +76 or better.
