# Engine layer: Funding-Liquidity Spread Gate (D40)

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
| p: pause: OFR funding stress > 85th pct and rising | TQQQ | 406 | 49.03% | 26.99% | 1.817 | -12.23% | 27.06% | +0.80 | -2.90 | +0.203 | 0.85 of 20 |
| a: pause: SOFR - 3m bill > 85th pct and rising | TQQQ | 266 | 46.47% | 30.00% | 1.549 | -12.52% | 25.65% | -1.76 | +0.11 | -0.064 | - |
| b: re-entry only while funding stress < median | TQQQ | 986 | 40.41% | 29.25% | 1.382 | -4.69% | 25.64% | -7.82 | -0.64 | -0.232 | - |
| c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | TQQQ | 325 | 47.35% | 29.21% | 1.621 | -12.29% | 25.52% | -0.88 | -0.68 | +0.007 | 0.60 of 20 |
| p: pause: OFR funding stress > 85th pct and rising | RSP | 406 | 5.65% | 21.02% | 0.269 | -10.24% | 2.15% | +0.13 | -0.00 | +0.006 | 0.85 of 20 |
| a: pause: SOFR - 3m bill > 85th pct and rising | RSP | 266 | 5.05% | 22.11% | 0.228 | -10.19% | 2.08% | -0.47 | +1.09 | -0.034 | - |
| b: re-entry only while funding stress < median | RSP | 1229 | 4.23% | 23.96% | 0.176 | -7.75% | 2.03% | -1.30 | +2.93 | -0.086 | - |
| c: pause: 3m AA financial CP - 3m bill > 85th pct and rising | RSP | 325 | 5.32% | 21.20% | 0.251 | -11.05% | 2.14% | -0.20 | +0.17 | -0.012 | 0.35 of 20 |

Engine: pause while OFR funding stress > 85th percentile and rising: TQQQ +0.80 points (2017-21 +0.7, 2022 on +0.9), drawdown -2.90, Calmar +0.203, null rank 0.85; the published CP-minus-bill spread (form c, added with its data): -0.88 points, drawdown -0.68, Calmar +0.007, null rank 0.60; SOFR minus the bill -1.76; re-entry below the median -7.82. RSP: +0.13, -0.20, -0.47, -1.30. Screen: moderate, skill +32; form c +58.
