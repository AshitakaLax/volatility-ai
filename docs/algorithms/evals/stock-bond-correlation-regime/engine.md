# Engine layer: Stock-Bond Correlation Regime (D41)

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
| p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | TQQQ | 80 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.25 of 20 |
| a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | TQQQ | 136 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | -0.00 | +0.00 | -0.000 | - |
| b: re-entry only while rho(63) < 0 or TLT rising | TQQQ | 1144 | 48.21% | 29.89% | 1.613 | -12.26% | 26.09% | -0.02 | -0.01 | -0.000 | - |
| p: step x1.25: rho(63) > 0.25 and QQQ 5% off its 63-day high | RSP | 80 | 5.54% | 21.02% | 0.263 | -10.25% | 2.47% | +0.01 | +0.00 | +0.001 | 0.55 of 20 |
| a: step x1.25: rho(21) > 0.25 and QQQ 5% off its 63-day high | RSP | 136 | 5.54% | 21.02% | 0.263 | -10.25% | 2.47% | +0.01 | +0.00 | +0.001 | - |
| b: re-entry only while rho(63) < 0 or TLT rising | RSP | 1412 | 4.54% | 21.02% | 0.216 | -10.25% | 1.41% | -0.98 | +0.00 | -0.047 | - |

Engine: step x1.25 on the 63-session rule: TQQQ and RSP within 0.01 points; 21-session the same; re-entry only while the correlation is negative or TLT rising: TQQQ unchanged, RSP -1.0 point. Screen: harmful, skill -60.
