# Engine layer: Overnight-Daytime Tug of War (D12)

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
| p: lot x1.25: ABNR(21) > 75th pct | TQQQ | 463 | 48.24% | 29.98% | 1.609 | -12.26% | 26.19% | +0.01 | +0.09 | -0.004 | 0.60 of 20 |
| a: lot x1.25: ABNR(10) > 75th pct | TQQQ | 399 | 48.07% | 30.33% | 1.585 | -12.26% | 25.88% | -0.16 | +0.43 | -0.028 | - |
| b: re-entry only while ABNR(21) > median | TQQQ | 976 | 39.44% | 22.54% | 1.750 | -4.08% | 20.40% | -8.79 | -7.36 | +0.137 | 0.55 of 20 |
| p: lot x1.25: ABNR(21) > 75th pct | RSP | 463 | 5.50% | 21.09% | 0.261 | -10.26% | 2.41% | -0.02 | +0.07 | -0.002 | 0.05 of 20 |
| a: lot x1.25: ABNR(10) > 75th pct | RSP | 399 | 5.52% | 21.03% | 0.262 | -10.23% | 2.45% | -0.01 | +0.00 | -0.000 | - |
| b: re-entry only while ABNR(21) > median | RSP | 1149 | 2.37% | 29.31% | 0.081 | -5.28% | 1.49% | -3.16 | +8.28 | -0.182 | - |

Engine: lots x1.25 while ABNR(21) > its 75th percentile: TQQQ +0.01 points, null rank 0.60; ABNR(10): -0.16; re-entry only while ABNR(21) > its median: CAGR -8.79, drawdown -7.36, post-hoc null rank 0.55. RSP: -0.02, -0.01, -3.16 (drawdown +8.28). Screen: moderate, skill +46.
