# Engine layer: Two-Factor Range Volatility Regime (D35)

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
| p: regime on the persistent range factor | TQQQ | 1208 | 35.03% | 41.32% | 0.848 | -31.35% | 19.68% | -13.20 | +11.43 | -0.766 | - |
| a: lot x1.25 on a transient range spike | TQQQ | 88 | 48.22% | 29.89% | 1.613 | -12.26% | 26.16% | -0.01 | +0.00 | -0.000 | - |
| b: regime on the persistent factor, 252-session fit | TQQQ | 1174 | 25.51% | 43.95% | 0.580 | -12.02% | 12.85% | -22.72 | +14.06 | -1.033 | - |
| p: regime on the persistent range factor | RSP | 1375 | 6.45% | 22.87% | 0.282 | -13.22% | 3.73% | +0.93 | +1.85 | +0.019 | - |
| a: lot x1.25 on a transient range spike | RSP | 62 | 5.51% | 21.03% | 0.262 | -10.25% | 2.44% | -0.01 | +0.01 | -0.001 | - |
| b: regime on the persistent factor, 252-session fit | RSP | 1379 | 4.92% | 20.06% | 0.245 | -6.29% | 1.82% | -0.60 | -0.96 | -0.017 | - |

Engine: persistent factor in place of NATR: TQQQ CAGR -13.2 points, drawdown +11.4, 2022 -19.1; 252-session fit -22.7; transient-spike lot boost no effect; RSP +0.9 points, drawdown +1.9. Screen: negligible, skill +26.
