# Engine layer: Higher-Moment Tail-Risk Sizer (D10)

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
| p: lot x0.75: SKEW > 75th pct | TQQQ | 904 | 48.10% | 29.52% | 1.629 | -12.28% | 26.29% | -0.13 | -0.37 | +0.016 | 0.40 of 20 |
| a: lot x0.5: SKEW > 75th pct | TQQQ | 904 | 46.94% | 28.98% | 1.619 | -12.36% | 25.88% | -1.29 | -0.91 | +0.006 | - |
| b: tighten 20%: SKEW > 75th pct | TQQQ | 904 | 46.74% | 29.98% | 1.559 | -12.30% | 24.73% | -1.49 | +0.08 | -0.054 | - |
| p: lot x0.75: SKEW > 75th pct | RSP | 904 | 5.58% | 20.93% | 0.266 | -10.24% | 2.56% | +0.05 | -0.09 | +0.004 | 0.60 of 20 |
| a: lot x0.5: SKEW > 75th pct | RSP | 904 | 5.60% | 20.93% | 0.268 | -10.22% | 2.69% | +0.08 | -0.09 | +0.005 | - |
| b: tighten 20%: SKEW > 75th pct | RSP | 904 | 5.51% | 20.91% | 0.264 | -10.23% | 2.35% | -0.01 | -0.11 | +0.001 | - |

Engine: lots x0.75 on high SKEW changed TQQQ by -0.13 points of CAGR and -0.37 of drawdown (Calmar +0.016, null rank 0.40); x0.5 and the tightening form cost 1.3-1.5 points; RSP moved by under 0.1. Screen: marginal, skill +22.
