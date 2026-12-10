# Engine layer: Dual Anchor: 52-Week and Historical High (D27)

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
| p: lot x1.25 in recovery + tighten 20% near the high | TQQQ | 1690 | 47.12% | 31.02% | 1.519 | -13.44% | 26.46% | -1.11 | +1.12 | -0.094 | 0.00 of 20 |
| a: re-entry only while near52 > 0.85 | TQQQ | 1192 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| b: tighten 20% when nearhist > 0.98 | TQQQ | 1158 | 47.25% | 30.23% | 1.563 | -12.43% | 26.68% | -0.98 | +0.34 | -0.050 | - |
| p: lot x1.25 in recovery + tighten 20% near the high | RSP | 1690 | 5.55% | 20.91% | 0.265 | -10.25% | 2.60% | +0.03 | -0.12 | +0.003 | 0.75 of 20 |
| a: re-entry only while near52 > 0.85 | RSP | 1330 | 6.69% | 21.02% | 0.318 | -1.45% | 4.75% | +1.16 | +0.00 | +0.055 | 1.00 of 20 |
| b: tighten 20% when nearhist > 0.98 | RSP | 1158 | 5.55% | 20.90% | 0.266 | -10.23% | 2.59% | +0.03 | -0.13 | +0.003 | - |

Engine: lot x1.25 in recovery and targets tightened 20% near the high: TQQQ -1.11 points, drawdown +1.12, null rank 0.00; re-entry only while near52 > 0.85: TQQQ unchanged (never bound), RSP +1.16 points (2022 +8.8, 2022 on CAGR 4.7% against 2.5%, drawdown since 2022 9.2% against 17.9%), post-hoc null rank 1.00; tightening alone: TQQQ -0.98. Screen: moderate, skill +59.
