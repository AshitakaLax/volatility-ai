# Engine layer: Cross-Sectional Return Dispersion Gate (D11)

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
| p: pause: CSRD(21) > 80th pct | TQQQ | 703 | 44.17% | 23.59% | 1.872 | -3.46% | 24.58% | -4.06 | -6.30 | +0.259 | 0.90 of 20 |
| a: pause: CSRD(63) > 80th pct | TQQQ | 764 | 36.42% | 33.55% | 1.085 | -4.63% | 18.21% | -11.81 | +3.66 | -0.528 | - |
| b: step x1.25: CSRD(21) > 80th pct | TQQQ | 703 | 47.90% | 29.90% | 1.602 | -12.24% | 25.83% | -0.33 | +0.00 | -0.011 | - |
| p: pause: CSRD(21) > 80th pct | RSP | 703 | 3.95% | 20.87% | 0.189 | -10.20% | 0.21% | -1.57 | -0.15 | -0.073 | 0.25 of 20 |
| a: pause: CSRD(63) > 80th pct | RSP | 764 | 4.36% | 21.80% | 0.200 | -10.94% | 1.18% | -1.16 | +0.77 | -0.063 | - |
| b: step x1.25: CSRD(21) > 80th pct | RSP | 703 | 5.59% | 21.01% | 0.266 | -10.22% | 2.50% | +0.07 | -0.02 | +0.004 | - |

Engine: pause while 21-session CSRD is above its 80th percentile: TQQQ CAGR -4.06 points, drawdown -6.30, Calmar +0.259, 2022 +8.8 points, null rank 0.90; 63-session CSRD -11.81 points, drawdown +3.66; a wider step instead: -0.33. RSP: -1.57 points (Calmar -0.073, null rank 0.25). Screen: marginal, skill +14.
