# Engine layer: Realized Semibeta Reentry (D32)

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
| p: re-entry only while beta_N(21) > median | TQQQ | 818 | 19.69% | 37.77% | 0.521 | -21.37% | 7.43% | -28.54 | +7.88 | -1.092 | 0.00 of 20 |
| a: re-entry only while beta_N(5) > median | TQQQ | 1037 | 40.31% | 29.31% | 1.375 | -14.70% | 23.10% | -7.92 | -0.59 | -0.238 | - |
| b: lot x1.25: beta_N(21) > 75th pct | TQQQ | 652 | 47.86% | 30.25% | 1.582 | -12.24% | 25.14% | -0.37 | +0.36 | -0.031 | - |
| p: re-entry only while beta_N(21) > median | RSP | 1127 | 2.06% | 24.63% | 0.083 | -12.36% | -0.46% | -3.47 | +3.60 | -0.179 | 0.00 of 20 |
| a: re-entry only while beta_N(5) > median | RSP | 1358 | 4.91% | 22.86% | 0.215 | -9.44% | 3.78% | -0.61 | +1.84 | -0.048 | - |
| b: lot x1.25: beta_N(21) > 75th pct | RSP | 652 | 5.54% | 21.02% | 0.263 | -10.23% | 2.47% | +0.01 | -0.01 | +0.001 | - |

Engine: re-entry only while beta^N(21) > its median: TQQQ CAGR -28.5 points, drawdown +7.9; beta^N(5) -7.9; lot boost -0.4; RSP -3.5 points. Screen: harmful, skill -84.
