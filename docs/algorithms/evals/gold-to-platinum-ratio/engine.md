# Engine layer: Gold-to-Platinum Ratio (D36)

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
| p: lot x1.25 while GLD/PPLT z > +0.5 | TQQQ | 1689 | 47.37% | 30.85% | 1.535 | -12.91% | 24.97% | -0.86 | +0.96 | -0.078 | 0.30 of 20 |
| a: re-entry only while GLD/PPLT z > +0.5 | TQQQ | 973 | 37.61% | 38.76% | 0.970 | -15.35% | 21.14% | -10.62 | +8.87 | -0.643 | - |
| b: lot x1.25 while gold/platinum futures z > +0.5 | TQQQ | 1534 | 47.33% | 30.84% | 1.535 | -12.89% | 24.92% | -0.90 | +0.94 | -0.079 | - |
| p: lot x1.25 while GLD/PPLT z > +0.5 | RSP | 1689 | 5.48% | 21.07% | 0.260 | -10.24% | 2.37% | -0.04 | +0.04 | -0.003 | 0.55 of 20 |
| a: re-entry only while GLD/PPLT z > +0.5 | RSP | 1157 | 2.19% | 26.64% | 0.082 | -8.78% | -0.62% | -3.34 | +5.62 | -0.181 | - |
| b: lot x1.25 while gold/platinum futures z > +0.5 | RSP | 1534 | 5.48% | 21.05% | 0.261 | -10.24% | 2.37% | -0.04 | +0.02 | -0.002 | - |

Engine: lots x1.25 while the GLD/PPLT z-score > +0.5: TQQQ CAGR -0.86 points, drawdown +0.96, null rank 0.30; re-entry only while z > +0.5: -10.62, drawdown +8.87; futures ratio -0.90. RSP: -0.04, -3.34, -0.04. Screen: harmful, skill -56.
