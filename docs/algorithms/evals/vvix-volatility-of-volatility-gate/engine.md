# Engine layer: VVIX Volatility-of-Volatility Gate (D9)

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
| p: pause: VVIX > 80th pct (252) | TQQQ | 601 | 45.89% | 30.21% | 1.519 | -12.46% | 24.45% | -2.34 | +0.32 | -0.095 | 0.45 of 20 |
| a: pause: VVIX/VIX > median (252) | TQQQ | 883 | 28.84% | 35.21% | 0.819 | -20.32% | 21.26% | -19.39 | +5.31 | -0.794 | - |
| b: re-entry only while VVIX < median (252) | TQQQ | 967 | 32.98% | 38.02% | 0.867 | -19.16% | 26.13% | -15.25 | +8.13 | -0.746 | - |
| p: pause: VVIX > 80th pct (252) | RSP | 601 | 5.34% | 21.27% | 0.251 | -10.21% | 2.14% | -0.18 | +0.25 | -0.012 | 0.45 of 20 |
| a: pause: VVIX/VIX > median (252) | RSP | 883 | 3.56% | 21.05% | 0.169 | -10.06% | 2.52% | -1.97 | +0.02 | -0.094 | - |
| b: re-entry only while VVIX < median (252) | RSP | 1279 | 4.23% | 20.96% | 0.202 | -10.16% | 1.17% | -1.29 | -0.07 | -0.061 | - |

Engine: the VVIX pause cost TQQQ 2.3 points of CAGR (Calmar -0.095, null rank 0.45); the VVIX/VIX pause and the re-entry filter cost 19.4 and 15.3 points. On RSP every form lowered Calmar (-0.01 to -0.09). Screen: marginal, skill +34.
