# Engine layer: Bipower Continuous-Volatility Regime (D20)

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
| p: regime on 10-day mean sqrt(BV) | TQQQ | 1152 | 31.06% | 37.30% | 0.833 | -32.00% | 11.40% | -17.17 | +7.41 | -0.781 | - |
| a: flip veto on jump-dominated days (JV/RV > 0.4) | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: regime on 10-day mean sqrt(RV) (control) | TQQQ | 1161 | 31.31% | 37.30% | 0.839 | -32.36% | 13.32% | -16.92 | +7.40 | -0.774 | - |
| p: regime on 10-day mean sqrt(BV) | RSP | 1408 | 4.70% | 20.76% | 0.226 | -11.52% | 0.06% | -0.82 | -0.26 | -0.036 | - |
| a: flip veto on jump-dominated days (JV/RV > 0.4) | RSP | 1465 | 5.47% | 21.02% | 0.260 | -10.21% | 2.46% | -0.05 | +0.00 | -0.002 | - |
| b: regime on 10-day mean sqrt(RV) (control) | RSP | 1408 | 4.69% | 19.54% | 0.240 | -10.83% | 0.77% | -0.83 | -1.48 | -0.023 | - |

Engine: mean sqrt(bipower) in place of NATR: TQQQ CAGR -17.2 points, drawdown +7.4, 2022 -19.7 points; the total-RV control -16.9; the JV/RV > 0.4 flip veto never acted. RSP: -0.8 points (Calmar -0.04). Screen: negligible, skill -22.
