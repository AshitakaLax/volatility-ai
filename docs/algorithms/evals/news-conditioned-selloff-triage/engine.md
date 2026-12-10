# Engine layer: News-Conditioned Selloff Triage (D28)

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
| p: step x1.5 the session after a news-day selloff | TQQQ | 39 | 48.26% | 29.89% | 1.614 | -12.26% | 26.22% | +0.03 | +0.00 | +0.001 | 0.50 of 20 |
| a: lot x1.25 the session after a quiet-day selloff | TQQQ | 159 | 48.16% | 29.89% | 1.611 | -12.26% | 26.08% | -0.07 | +0.00 | -0.002 | - |
| b: step x1.5 for 5 sessions after a news-day selloff | TQQQ | 181 | 48.43% | 29.89% | 1.620 | -12.26% | 26.52% | +0.20 | +0.00 | +0.007 | - |
| p: step x1.5 the session after a news-day selloff | RSP | 39 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | +0.00 | +0.00 | +0.000 | 0.20 of 20 |
| a: lot x1.25 the session after a quiet-day selloff | RSP | 159 | 5.53% | 21.02% | 0.263 | -10.23% | 2.46% | +0.00 | -0.00 | +0.000 | - |
| b: step x1.5 for 5 sessions after a news-day selloff | RSP | 181 | 5.52% | 21.02% | 0.263 | -10.24% | 2.45% | -0.00 | +0.00 | -0.000 | - |

Engine: step x1.5 after a news-day selloff +0.03 points on TQQQ (null rank 0.33), held 5 sessions +0.20; lot boost after a quiet selloff -0.07; RSP unchanged. Screen: negligible, skill -18.
