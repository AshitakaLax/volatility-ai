# Engine layer: NFCI Growth-at-Risk Gate (D46)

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
| p: step x1.25: NFCI > 0 and rising over 4 weeks | TQQQ | 29 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: step x1.25: NFCI > 80th pct of 52 weeks | TQQQ | 594 | 48.64% | 29.45% | 1.652 | -12.17% | 26.67% | +0.41 | -0.45 | +0.038 | - |
| b: step x1.25: ANFCI > 0 and rising | TQQQ | 29 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | - |
| c: step x1.25: point-in-time NFCI > 0 and rising | TQQQ | 9 | 48.23% | 29.89% | 1.613 | -12.26% | 26.18% | +0.00 | +0.00 | +0.000 | 0.30 of 20 |
| d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | TQQQ | 486 | 48.49% | 29.93% | 1.620 | -12.17% | 26.47% | +0.26 | +0.03 | +0.007 | - |
| p: step x1.25: NFCI > 0 and rising over 4 weeks | RSP | 29 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| a: step x1.25: NFCI > 80th pct of 52 weeks | RSP | 594 | 5.61% | 21.00% | 0.267 | -10.21% | 2.46% | +0.09 | -0.02 | +0.005 | - |
| b: step x1.25: ANFCI > 0 and rising | RSP | 29 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | - |
| c: step x1.25: point-in-time NFCI > 0 and rising | RSP | 9 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.10 of 20 |
| d: step x1.25: point-in-time NFCI > 80th pct of 52 weeks | RSP | 486 | 5.58% | 21.02% | 0.265 | -10.21% | 2.46% | +0.06 | -0.01 | +0.003 | - |

Engine: NFCI > 0 and rising (29 sessions): no effect; NFCI above its 80th percentile: TQQQ +0.41 points of CAGR, drawdown -0.45; ANFCI: no effect; RSP within 0.1. Screen: marginal, skill +30.
