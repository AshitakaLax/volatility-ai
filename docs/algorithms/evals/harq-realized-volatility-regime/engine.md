# Engine layer: HARQ Realized-Volatility Regime (D16)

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
| p: regime on sqrt(HARQ forecast) | TQQQ | 1155 | 18.54% | 37.90% | 0.489 | -14.59% | 2.24% | -29.69 | +8.01 | -1.124 | - |
| a: regime on sqrt(HAR forecast) | TQQQ | 1161 | 24.88% | 37.95% | 0.656 | -23.86% | 3.84% | -23.35 | +8.06 | -0.958 | - |
| b: flip veto on high-quarticity days | TQQQ | 1197 | 46.51% | 30.72% | 1.514 | -12.83% | 26.92% | -1.72 | +0.83 | -0.100 | - |
| p: regime on sqrt(HARQ forecast) | RSP | 1286 | 5.59% | 25.05% | 0.223 | -12.13% | 4.28% | +0.07 | +4.02 | -0.040 | - |
| a: regime on sqrt(HAR forecast) | RSP | 1335 | 2.11% | 23.70% | 0.089 | -16.07% | -0.63% | -3.41 | +2.68 | -0.174 | - |
| b: flip veto on high-quarticity days | RSP | 1478 | 5.02% | 21.71% | 0.231 | -10.15% | 2.43% | -0.50 | +0.68 | -0.031 | - |

Engine: HARQ in place of NATR(14): TQQQ CAGR -29.7 points, max drawdown +8.0, 233 regime flips against NATR's 67; plain HAR -23.4 points; the quarticity flip veto -1.7. RSP: HARQ +0.1 points of CAGR but +4.0 of drawdown. Screen: harmful, skill -36.
