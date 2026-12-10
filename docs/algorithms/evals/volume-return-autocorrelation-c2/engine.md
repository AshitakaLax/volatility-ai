# Engine layer: Volume-Return Autocorrelation (c2) (D23)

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
| p: pause: c2>0 on a high-volume down day (63) | TQQQ | 110 | 48.48% | 29.88% | 1.622 | -12.26% | 26.49% | +0.25 | -0.01 | +0.009 | 0.60 of 20 |
| a: pause: c2>0 on a high-volume down day (126) | TQQQ | 112 | 48.08% | 29.89% | 1.608 | -12.26% | 25.92% | -0.15 | +0.00 | -0.005 | - |
| b: lot x1.25: c2<0 on a high-volume down day | TQQQ | 198 | 48.06% | 29.93% | 1.606 | -12.27% | 25.99% | -0.17 | +0.04 | -0.008 | - |
| p: pause: c2>0 on a high-volume down day (63) | RSP | 110 | 5.53% | 21.02% | 0.263 | -10.23% | 2.46% | +0.01 | -0.00 | +0.000 | 0.35 of 20 |
| a: pause: c2>0 on a high-volume down day (126) | RSP | 112 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |
| b: lot x1.25: c2<0 on a high-volume down day | RSP | 198 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | -0.000 | - |

Engine: the c2 pause +0.25 points on TQQQ (null rank 0.60), the 126-session form -0.15, the lot boost -0.17; RSP unchanged. Screen: harmful, skill -85.
