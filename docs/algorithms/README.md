# Algorithm pages

Research notes on published algorithms that could still become an algorithm here: the rule, the
evidence for and against it, how it fits the owner's rules, what the repository already has, and
how to test it. Each is the long form of an entry in the
[algorithm ledger](../algorithm_ledger.md), which records every algorithm considered, rejected ones
included. The project's own algorithms are not here: each has a design log in
[`docs/research/`](../research/README.md).

A page is a literature note, not a measurement. Most say "unmeasured" and mean it; a study in
`docs/research/` is what turns an entry into a result.

## Start here

**Checking an idea before building it:** look it up in the ledger's summary (§2) and in the
tables below. An entry marked ⛔ or ❌ there was ruled out, and its entry says why.

**Looking for something to build:** the 2026-10-30 triage found published evidence for these
22. Its reason for each is in the ledger's
[entries to act on](../algorithm_ledger.md#usefulness-triage-ranks-101199-and-70114225). None has
been measured as a strategy of its own, except RK146: Ultimate-RSP's screen rejected it on RSP
(experiment A2, Calmar at most 0.51 standalone); it is untested on TQQQ.

- **Specific algorithms:** [RK102 Hidden Markov Model Regime Switching](hidden-markov-model-regime-switching.md), [RK104 Bayesian Online Changepoint Regime Gate](bayesian-online-changepoint-regime-gate.md), [RK106 Hierarchical Hidden Markov Model (HHMM) Regime Switcher](hierarchical-hidden-markov-model-hhmm-regime-switcher.md), [RK127 Conformal Prediction Risk-Bounded Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md), [RK130 Extreme Value Theory (EVT) Dynamic Tail-Risk Hedge](extreme-value-theory-evt-dynamic-tail-risk-hedge.md), [RK132 Conformal Risk-Bounded Dynamic Portfolio Allocation](conformal-risk-bounded-dynamic-portfolio-allocation.md), [RK134 Fractional Kelly Position Sizing](fractional-kelly-position-sizing.md), [RK146 Connors RSI-2 Mean Reversion](connors-rsi-2-mean-reversion.md), [RK153 Turn-of-the-Month Effect](turn-of-the-month-effect.md), [RK168 VIX Futures Term-Structure Strategy](vix-futures-term-structure-strategy.md), [RK195 GARCH Volatility Forecasting with Mean-Reversion Channel](garch-volatility-forecasting-with-mean-reversion-channel.md).
- **Concepts:** [Adaptive approach to leveraged-ETF exposure rebalancing](concepts/adaptive-approach-to-leveraged-etf-exposure-rebalancing.md), [Bayesian approach to regime-aware allocation](concepts/bayesian-approach-to-regime-aware-allocation.md), [High-frequency approach to momentum/trend forecasting](concepts/high-frequency-approach-to-momentum-trend-forecasting.md), [Markov-state-based approach to regime-aware allocation](concepts/markov-state-based-approach-to-regime-aware-allocation.md), [Model for ETF rotation](concepts/model-for-etf-rotation.md), [Model for leveraged-ETF exposure rebalancing](concepts/model-for-leveraged-etf-exposure-rebalancing.md), [Model for momentum/trend forecasting](concepts/model-for-momentum-trend-forecasting.md), [Multi-scale approach to ETF rotation](concepts/multi-scale-approach-to-etf-rotation.md), [Multi-scale approach to momentum/trend forecasting](concepts/multi-scale-approach-to-momentum-trend-forecasting.md), [Multi-scale approach to sector allocation](concepts/multi-scale-approach-to-sector-allocation.md), [Multi-scale approach to tail-risk hedging and allocation](concepts/multi-scale-approach-to-tail-risk-hedging-and-allocation.md).

## What is here

| Path | What it is |
|---|---|
| `<slug>.md` | 150 of the 425 specific algorithms of the ranked list (ledger §8C, IDs RK1–RK425): those with a form inside the owner's rules |
| `concepts/<slug>.md` | 29 of the 378 concepts shared by the list's 13,800 title-generated rows: the 16 researched in depth that fit the rules, and the 13 the triage found in use or worth testing |
| `implementation_status.csv` | Hand-maintained: which of the 425 have code here, where, and the ledger IDs. `research/tests/test_catalog_registry.py` checks that every code reference resolves |

Until 2026-12-02 this folder held 803 pages, 14 more listing the 13,800 title-generated names by
rank, and the CSV import they were generated from. The pages for algorithms that cannot run under
the owner's rules (short legs, options, futures, crypto, execution at institutional size, quantum
hardware) and for concepts the triage found no evidence for were removed; each keeps its verdict
and reason in the ledger, and `git checkout 034c813 -- docs/algorithms` brings the pages back.

## Adding a page

Nothing here is generated. Write a page only for an entry a study could build under the owner's
rules, in the shape of the existing ones (header table, the rule, evidence, against, fit,
references). Then link it from the entry's **Details** line in the ledger and from the table below,
add its row to `implementation_status.csv` if it has code, and register its ID in
`research/catalog/registry.py`. `tests/test_docs_links.py` fails on a link to a page that does not
exist.

## Every page

"Implemented" is the page's own summary: **Yes** runs on the platform (a registered strategy, a
strategy option or an engine feature); **Yes, as a backtest book** runs through
`tools/portfolio_book.py`; **Research code** is tested standalone code in `research/`, not wired into
the engine; **Partial** is a component or a long-only adaptation.

### Specific algorithms

| ID | Algorithm | Fit with this project | Implemented |
|---|---|---|---|
| RK1 | [Time-Series Momentum (TSMOM)](time-series-momentum-tsmom.md) | ⛔ as published (short side, futures) · ⏳ as a long-or-cash regime | Research code |
| RK2 | [Volatility-Scaled Trend Following](volatility-scaled-trend-following.md) | ⛔ as published (long/short futures) · ⏳ as a long-or-cash exposure book · the scaling half is built (S4) | Research code |
| RK3 | [Dual Momentum (Absolute + Relative)](dual-momentum-absolute-relative.md) | 🧪 fits as published (long-only, cash or bonds as the defensive asset) | Yes |
| RK5 | [Value-Momentum Composite](value-momentum-composite.md) | ⏳ long-only (a stock basket, or value and momentum ETFs) · ⛔ long/short | Yes, as a backtest book |
| RK6 | [12–1 Momentum (Skip-Month)](12-1-momentum-skip-month.md) | ⏳ long-only top-decile basket (needs a stock universe) · ⛔ long/short | Yes, as a backtest book |
| RK7 | [Cross-Sectional Momentum](cross-sectional-momentum.md) | 🧪 long-only over an ETF universe (X3) · ⛔ long/short | Yes, as a backtest book |
| RK9 | [Fama–French Five-Factor Model Portfolio](fama-french-five-factor-model-portfolio.md) | ⛔ as a long/short factor portfolio · ⏳ as an **attribution tool** for this project's own returns | Research code |
| RK10 | [State-Filtered Momentum](state-filtered-momentum.md) | ⏳ as a regime condition on a long-only momentum rotation · ⛔ long/short | Yes, as a backtest book |
| RK11 | [Quality Minus Junk (QMJ)](quality-minus-junk-qmj.md) | ⛔ as published (long/short) · ⏳ long-only quality basket or ETF | Research code |
| RK12 | [Quality / Profitability Factor](quality-profitability-factor.md) | ⏳ long-only (stock basket or quality ETF) · ⛔ long/short | Yes, as a backtest book |
| RK13 | [Gross Profitability Factor](gross-profitability-factor.md) | ⏳ long-only stock basket (needs fundamentals) · ⛔ long/short | Yes, as a backtest book |
| RK14 | [52-Week High Momentum](52-week-high-momentum.md) | ⏳ long-only stock basket (needs a stock universe) · ⛔ long/short · its nearness measure already gates the Ultimate strategy | Yes |
| RK15 | [Conservative Investment Factor](conservative-investment-factor.md) | ⏳ long-only stock basket (needs fundamentals) · ⛔ long/short | Yes, as a backtest book |
| RK16 | [Residual Momentum](residual-momentum.md) | ⏳ long-only stock basket (needs stocks and factor returns) · ⛔ long/short | Yes, as a backtest book |
| RK17 | [10-Month Moving-Average Risk Filter](10-month-moving-average-risk-filter.md) | 🧪 fits; built as the SMA regime (daily) and as Faber TAA (monthly) | Yes |
| RK18 | [Low-Volatility Equity](low-volatility-equity.md) | 🧪 via low-volatility ETFs in the defensive rotation (X2) | Yes, as a backtest book |
| RK19 | [Sector Momentum Rotation](sector-momentum-rotation.md) | 🧪 fits; X3's harness runs it with a sector-ETF universe | Yes, as a backtest book |
| RK20 | [Bond Duration Momentum](bond-duration-momentum.md) | ⛔ as published (long/short bond futures) · ⏳ long-or-cash on a Treasury ETF, as a rotation leg | Research code |
| RK21 | [VIX-Regime Conditional Equity Exposure](vix-regime-conditional-equity-exposure.md) | 🧪 (VIX as data; no volatility products) | Yes |
| RK22 | [Volatility Targeting / Risk Scaling](volatility-targeting-risk-scaling.md) | 🧪 built on the grid (S4); measured on RSP (V18) | Yes |
| RK23 | [Drawdown-Aware De-Risking Governor](drawdown-aware-de-risking-governor.md) | 🔬 built and measured (V11 throttle); the halt/liquidate tiers are research code | Yes |
| RK27 | [Shareholder Yield Factor](shareholder-yield-factor.md) | ⏳ long-only stock basket or shareholder-yield ETF | Yes, as a backtest book |
| RK28 | [Fixed-Income Carry and Roll-Down](fixed-income-carry-and-roll-down.md) | ⛔ as a levered curve trade · ⏳ long-only: choosing a bond ETF's maturity by carry + roll-down | Research code |
| RK29 | [Price + Earnings Momentum](price-earnings-momentum.md) | ⏳ long-only stock basket (needs earnings data) · ⛔ long/short | Yes, as a backtest book |
| RK31 | [Intangibles-Adjusted Value and Profitability Factor](intangibles-adjusted-value-and-profitability-factor.md) | ⏳ long-only stock basket (needs R&D and statement data) | Yes, as a backtest book |
| RK32 | [Commodity Futures Roll Yield](commodity-futures-roll-yield.md) | ⛔ as a long/short futures strategy · ⏳ long-only via a roll-optimised commodity ETF | Research code |
| RK33 | [Market-Neutral Residual Mean Reversion](market-neutral-residual-mean-reversion.md) | ⛔ (market-neutral, short leg) · 🧪 the long-only s-score (C-MR2) | Research code |
| RK35 | [Net Stock Issuance Anomaly](net-stock-issuance-anomaly.md) | ⏳ long-only stock basket (needs share-count history) · ⛔ long/short | Yes, as a backtest book |
| RK37 | [Cointegration-Based Pairs Trading](cointegration-based-pairs-trading.md) | ⛔ (short leg) · 🧪 the long-only spread signal | Research code |
| RK38 | [Chandelier Exit Trend Following](chandelier-exit-trend-following.md) | ⛔ as a stop (sells below cost) · ⏳ as a profit-only trailing exit for lots already past target | Partial |
| RK39 | [Merger Arbitrage](merger-arbitrage.md) | ⏳ (long the target in cash deals) · ⛔ (stock deals hedged by shorting the acquirer) | Yes, as a backtest book |
| RK40 | [Earnings Estimate Revision Momentum](earnings-estimate-revision-momentum.md) | ⏳ (long-only basket, licensed data) | Yes, as a backtest book |
| RK41 | [Inflation-Regime Asset Rotation](inflation-regime-asset-rotation.md) | ⏳ long-only ETF rotation with a causal macro regime | Yes, as a backtest book |
| RK43 | [Donchian / Turtle Channel Breakout](donchian-turtle-channel-breakout.md) | ⛔ as published (2N stops, short side) · 🧪 the scale-in pyramid (C-G5) | Research code |
| RK44 | [Supertrend ATR-Band Trend Following](supertrend-atr-band-trend-following.md) | ⏳ as a long-or-cash regime · ⛔ as a stop-and-reverse trade | Yes |
| RK45 | [Post-Earnings Announcement Drift (PEAD)](post-earnings-announcement-drift-pead.md) | ⏳ (long-only after positive surprises, small caps) · ⛔ (short side) | Yes, as a backtest book |
| RK46 | [MACD Signal-Line Crossover](macd-signal-line-crossover.md) | 🔬 as a regime (built, measured) · ⛔ as a long/short trade | Yes |
| RK47 | [Public Activist-Filing Event Strategy](public-activist-filing-event-strategy.md) | ⏳ (long-only event basket; a separate book) | Yes, as a backtest book |
| RK48 | [Book-to-Market Value](book-to-market-value.md) | ⏳ long-only (stock basket or value ETF) · ⛔ long/short | Yes, as a backtest book |
| RK50 | [Accrual Anomaly](accrual-anomaly.md) | ⏳ long-only (avoid high-accrual stocks) · ⛔ long/short; evidence says the edge is gone | Yes, as a backtest book |
| RK51 | [Asset-Growth Anomaly](asset-growth-anomaly.md) | ⏳ long-only stock basket (needs balance sheets) · ⛔ long/short | Yes, as a backtest book |
| RK52 | [Dividend Yield / Dividend Growth](dividend-yield-dividend-growth.md) | 🧪 as an instrument (SPYD); ⏳ as a selection rule | Yes, as a backtest book |
| RK53 | [CVaR / Expected-Shortfall Optimization](cvar-expected-shortfall-optimization.md) | ⏳ for a multi-ETF book; not applicable to the single-instrument grid | Yes, as a backtest book |
| RK54 | [Volatility-Managed Factor Portfolio](volatility-managed-factor-portfolio.md) | ⛔ as long/short factor scaling · the scaling itself is S4 (🧪) | Partial |
| RK55 | [ADX-Filtered Trend Following](adx-filtered-trend-following.md) | ⏳ as a direction-agnostic harvest gate (plan.md's proposal) · ⛔ as a long/short trend trade | Yes |
| RK56 | [Hierarchical Risk Parity (HRP)](hierarchical-risk-parity-hrp.md) | 🧪 built (A5) | Yes |
| RK57 | [Low P/E Value Screen](low-p-e-value-screen.md) | ⏳ long-only stock basket or value ETF | Yes, as a backtest book |
| RK58 | [Small-Cap Size Premium](small-cap-size-premium.md) | ⏳ long-only (small-cap ETF, ideally quality-screened) | Yes, as a backtest book |
| RK59 | [Liquidity Factor](liquidity-factor.md) | ⛔ as an illiquidity premium (illiquid stocks, capacity) · 🧪 the measures, as data | Partial |
| RK60 | [Global Minimum-Variance Portfolio](global-minimum-variance-portfolio.md) | ⏳ long-only weights for a multi-ETF book | Yes, as a backtest book |
| RK61 | [Risk Parity / Equal Risk Contribution](risk-parity-equal-risk-contribution.md) | ⏳ unlevered long-only ERC over ETFs · ⛔ the levered form (borrowing to lever bonds) | Yes, as a backtest book |
| RK62 | [Dual Moving Average Crossover](dual-moving-average-crossover.md) | 🧪 as a long-or-cash regime · ⛔ as a long/short trade | Yes |
| RK63 | [Black–Litterman Allocation](black-litterman-allocation.md) | ⏳ (an allocation framework; needs explicit views) | Yes, as a backtest book |
| RK64 | [Triple EMA / Moving-Average Ribbon](triple-ema-moving-average-ribbon.md) | ⏳ as a long-or-cash regime · ⛔ as a long/short trade | Yes |
| RK65 | [Cross-Sectional Factor Momentum Rotation](cross-sectional-factor-momentum-rotation.md) | ⏳ long-only over factor ETFs (X3's harness) | Yes, as a backtest book |
| RK66 | [Maximum-Diversification Portfolio](maximum-diversification-portfolio.md) | ⏳ long-only weights for a multi-ETF book | Yes, as a backtest book |
| RK67 | [ATR-Based Position Sizing](atr-based-position-sizing.md) | 🧪 as volatility-normalised lot sizing · ⛔ the stop-distance form (no price stops) | Yes |
| RK68 | [Dual Thrust Breakout](dual-thrust-breakout.md) | ⛔ as a trade (short side, end-of-day flat) · 🧪 its lower band as a buy gate (N1) | Research code |
| RK69 | [London Session Breakout](london-session-breakout.md) | ⛔ as a trade (FX, stops, short side) · 🧪 its US-hours analogue as a buy gate (N2) | Research code |
| RK70 | [Parabolic SAR Trend / Stop](parabolic-sar-trend-stop.md) | 🔬 as a regime (built, measured, weak) · 🧪 as a profit-only exit · ⛔ as a stop-and-reverse | Yes |
| RK71 | [Heikin-Ashi Trend Filter](heikin-ashi-trend-filter.md) | 🔬 as a regime (built, measured, worst of six) · ⛔ as a trade with stops | Yes |
| RK73 | [Kalman-Filter Dynamic-Hedge Pairs](kalman-filter-dynamic-hedge-pairs.md) | ⛔ (short leg) · 🧪 the long-only spread signal | Research code |
| RK75 | [Ornstein–Uhlenbeck Spread Trading](ornstein-uhlenbeck-spread-trading.md) | ⛔ (spreads need a short leg) · 🧪 OU diagnostics and the long-only s-score | Research code |
| RK78 | [Multi-Timeframe Trend Agreement](multi-timeframe-trend-agreement.md) | ⏳ as a long-or-cash confirmation layer · ⛔ with a short side | Yes |
| RK79 | [Opening Gap Continuation](opening-gap-continuation.md) | 🧪 its downside as a buy gate (N3, X1) · ⛔ as a day trade (flat at close, stops) | Yes |
| RK82 | [Closed-End Fund Discount Reversion](closed-end-fund-discount-reversion.md) | ⏳ (a long-only basket of listed funds; a separate book) | Yes, as a backtest book |
| RK88 | [Distributionally Robust CVaR Allocation](distributionally-robust-cvar-allocation.md) | ⏳ (an allocator; long-only weights) | Yes, as a backtest book |
| RK90 | [Long-Term Industry Reversal with Valuation Confirmation](long-term-industry-reversal-with-valuation-confirmation.md) | ⏳ (long-only sector ETFs; a separate book) | Yes, as a backtest book |
| RK95 | [Asymmetric Tail-Risk Parity Allocation](asymmetric-tail-risk-parity-allocation.md) | ⏳ (an allocator; long-only weights) | Yes, as a backtest book |
| RK98 | [Adversarial Domain Generalization Cross-Market Momentum](adversarial-domain-generalization-cross-market-momentum.md) | ⏳ (in principle, as a long-only ranking) · not a priority | Yes, as a backtest book |
| RK99 | [Conformally Constrained Risk Parity Portfolio](conformally-constrained-risk-parity-portfolio.md) | ⏳ (an allocator plus a tail constraint) | Yes, as a backtest book |
| RK102 | [Hidden Markov Model Regime Switching](hidden-markov-model-regime-switching.md) | ⏳ worth testing | Yes |
| RK103 | [Hurst-Exponent Trend / Mean-Reversion Regime Gate](hurst-exponent-trend-mean-reversion-regime-gate.md) | 🧪 reference only | Yes |
| RK104 | [Bayesian Online Changepoint Regime Gate](bayesian-online-changepoint-regime-gate.md) | ⏳ worth testing | No |
| RK106 | [Hierarchical Hidden Markov Model (HHMM) Regime Switcher](hierarchical-hidden-markov-model-hhmm-regime-switcher.md) | ⏳ worth testing | Yes |
| RK110 | [Opening Range Breakout (ORB)](opening-range-breakout-orb.md) | 🧪 reference only | Yes |
| RK112 | [Kaufman Adaptive Moving Average (KAMA) Trend](kaufman-adaptive-moving-average-kama-trend.md) | 🧪 reference only | Yes |
| RK115 | [EMA Pullback Continuation](ema-pullback-continuation.md) | 🧪 reference only | Yes |
| RK117 | [Equal-Weight Rebalancing](equal-weight-rebalancing.md) | 🧪 reference only | Yes, as a backtest book |
| RK127 | [Conformal Prediction Risk-Bounded Alpha Stacking](conformal-prediction-risk-bounded-alpha-stacking.md) | ⏳ worth testing | Yes |
| RK129 | [Inverse-Volatility Allocation](inverse-volatility-allocation.md) | ✅ in use | Yes, as a backtest book |
| RK130 | [Extreme Value Theory (EVT) Dynamic Tail-Risk Hedge](extreme-value-theory-evt-dynamic-tail-risk-hedge.md) | ⏳ worth testing | Yes |
| RK132 | [Conformal Risk-Bounded Dynamic Portfolio Allocation](conformal-risk-bounded-dynamic-portfolio-allocation.md) | ⏳ worth testing | Yes, as a backtest book |
| RK134 | [Fractional Kelly Position Sizing](fractional-kelly-position-sizing.md) | ⏳ worth testing | Yes |
| RK144 | [Alpha Stacking / Ensemble Portfolio Optimizer](alpha-stacking-ensemble-portfolio-optimizer.md) | 🧪 reference only | Yes, as a backtest book |
| RK146 | [Connors RSI-2 Mean Reversion](connors-rsi-2-mean-reversion.md) | ⏳ worth testing | No |
| RK147 | [Moving-Average Z-Score Reversion](moving-average-z-score-reversion.md) | 🧪 reference only | Yes |
| RK150 | [VWAP Reversion](vwap-reversion.md) | 🧪 reference only | Yes |
| RK153 | [Turn-of-the-Month Effect](turn-of-the-month-effect.md) | ⏳ worth testing | No |
| RK154 | [Overnight Equity Anomaly](overnight-equity-anomaly.md) | 🧪 reference only | Yes |
| RK160 | [RSI Oversold/Overbought Reversion](rsi-oversold-overbought-reversion.md) | ✅ in use | Yes |
| RK161 | [Bollinger Band Mean Reversion](bollinger-band-mean-reversion.md) | 🧪 reference only | Yes |
| RK164 | [Grid / Price-Ladder Trading](grid-price-ladder-trading.md) | ✅ in use | Yes |
| RK168 | [VIX Futures Term-Structure Strategy](vix-futures-term-structure-strategy.md) | ⏳ worth testing | Yes |
| RK194 | [Fixed Fractional / Fixed Dollar Risk](fixed-fractional-fixed-dollar-risk.md) | ✅ in use | Yes |
| RK195 | [GARCH Volatility Forecasting with Mean-Reversion Channel](garch-volatility-forecasting-with-mean-reversion-channel.md) | ⏳ worth testing | Yes |
| RK200 | [Generative Score-Based Diffusion Multi-Asset Scenario Synthesizer](generative-score-based-diffusion-multi-asset-scenario-synthesizer.md) | ⏳ as a stress-test scenario generator · not a strategy | Yes, as a backtest book |
| RK204 | [Lead-Lag Cross-Asset Predictive Trading](lead-lag-cross-asset-predictive-trading.md) | 🧪 the estimator · ⏳ as an entry-timing input (Nasdaq-100 futures leading TQQQ) · ⛔ as a latency trade | Yes |
| RK207 | [Standardized Unexpected Earnings (SUE)](standardized-unexpected-earnings-sue.md) | ⏳ long-only event basket · ⛔ with the short side | Yes, as a backtest book |
| RK208 | [Anchored VWAP Reclaim / Rejection](anchored-vwap-reclaim-rejection.md) | 🧪 session VWAP as a buy gate (C-MS3) · ⏳ event anchors | Yes |
| RK209 | [Corporate Buyback Announcement Drift](corporate-buyback-announcement-drift.md) | ⏳ long-only event basket | Yes, as a backtest book |
| RK211 | [Macro Surprise / Economic Release Strategy](macro-surprise-economic-release-strategy.md) | ⛔ as a release-reaction trade · ✅ scheduled event days as a sizing input (V6) | Partial |
| RK212 | [Market Breadth Thrust](market-breadth-thrust.md) | ⏳ as a slow risk-on (re-entry) input | Yes |
| RK213 | [Trend-Scanning Label Model](trend-scanning-label-model.md) | 🧪 as a labelling tool (C-ML1) · not a strategy | Yes |
| RK214 | [XGBoost Cross-Sectional Ranking](xgboost-cross-sectional-ranking.md) | ⏳ long-only top-k over an ETF or stock universe · ⛔ long-short | Yes, as a backtest book |
| RK215 | [Cross-Sectional Reversal with Risk Neutralization](cross-sectional-reversal-with-risk-neutralization.md) | 🧪 long-only contrarian weights (C-MR1) · ⛔ market-neutral | Yes, as a backtest book |
| RK216 | [Top-K with Dropout Portfolio Rotation](top-k-with-dropout-portfolio-rotation.md) | ⏳ as a turnover rule for a rotation | Yes, as a backtest book |
| RK217 | [Bayesian Structural Time Series (BSTS) Causal Impact Macro Strategy](bayesian-structural-time-series-bsts-causal-impact-macro-strategy.md) | ⏳ as an event-study tool · not a trading rule | Yes |
| RK218 | [Sparse Bayesian Learning Dynamic Factor Model](sparse-bayesian-learning-dynamic-factor-model.md) | ⏳ as a factor-selection method for a stock book | Yes, as a backtest book |
| RK220 | [Continuous-Time Mean-Variance Reinforcement Learning Agent](continuous-time-mean-variance-reinforcement-learning-agent.md) | ⏳ for a multi-asset book · no use for the single-instrument grid | Yes |
| RK221 | [Information-Theoretic Transfer Entropy Lead-Lag Strategy](information-theoretic-transfer-entropy-lead-lag-strategy.md) | ⏳ as a measurement (lead-lag) · ⛔ as a trade (no evidence) | Yes |
| RK225 | [Wasserstein Distributionally Robust Mean-Variance Allocation](wasserstein-distributionally-robust-mean-variance-allocation.md) | ⏳ for a multi-ETF book (long-only weights) | Yes, as a backtest book |
| RK243 | [Price/Volume Anomaly Detection](price-volume-anomaly-detection.md) | 🧪 as a data-quality or risk flag · ❌ as an alpha source | Yes |
| RK244 | [Liquidity-Aware Adaptive Execution](liquidity-aware-adaptive-execution.md) | 🧪 the spread gate on live buys · ⛔ child-order slicing (orders are small) | Partial |
| RK246 | [Inventory-Skewed Market Making](inventory-skewed-market-making.md) | ✅ buy-side skew (C-G2) · ⛔ sell-side skew below cost | Yes |
| RK247 | [VPIN Flow-Toxicity Filter](vpin-flow-toxicity-filter.md) | 🧪 as a buy gate (C-MM4) · evidence says it adds little beyond volume and volatility | Yes |
| RK250 | [Arrival-Price Adaptive Limit-vs-Market Execution](arrival-price-adaptive-limit-vs-market-execution.md) | 🧪 purpose-based limit pricing (built) · ⏳ an implementation-shortfall check on live fills | Partial |
| RK252 | [Order-Flow Imbalance (OFI) Cross-Sectional Alpha Predictor](order-flow-imbalance-ofi-cross-sectional-alpha-predictor.md) | 🧪 single-instrument OFI (C-MS1) as a possible buy gate · ⛔ cross-sectional model | Partial |
| RK253 | [Information-Driven Volume Clock Imbalance Momentum](information-driven-volume-clock-imbalance-momentum.md) | 🧪 information-driven bars (C-ML5) · ⏳ a momentum rule on them | Yes |
| RK254 | [Persistent Homology Topological Data Analysis (TDA) Crash Predictor](persistent-homology-topological-data-analysis-tda-crash-predictor.md) | ⏳ as a regime input (crash early warning) | Yes |
| RK255 | [Persistent Homology Topological Landscape Crisis Predictor](persistent-homology-topological-landscape-crisis-predictor.md) | ⏳ as a regime input (crash early warning) | Yes |
| RK268 | [Persistent Homology Multi-Scale Vietoris-Rips Filtration Risk Scoring](persistent-homology-multi-scale-vietoris-rips-filtration-risk-scoring.md) | ⏳ as a regime input (crash early warning) | Yes |
| RK269 | [Persistent Homology Betti-0 Multiscale Filtration Contagion Clustering](persistent-homology-betti-0-multiscale-filtration-contagion-clustering.md) | 🧪 the dendrogram exists inside HRP · ⏳ as a contagion signal | Yes, as a backtest book |
| RK271 | [Sequential Bootstrapping Sample Weights](sequential-bootstrapping-sample-weights.md) | ⏳ for training the ML sizing models | Yes |
| RK272 | [Wavelet-Neural Network Hybrid Intraday Trend Scalper](wavelet-neural-network-hybrid-intraday-trend-scalper.md) | ⏳ only with causal (trailing) wavelets · ⛔ as an intraday scalper | Research code |
| RK274 | [Avellaneda–Stoikov Market Making](avellaneda-stoikov-market-making.md) | ✅ buy-side reservation price (C-MM1) · ⛔ two-sided quoting | Yes |
| RK276 | [Queue-Reactive Market Making](queue-reactive-market-making.md) | 🧪 queue-position fill model (C-MM5) · ⛔ queue-reactive quoting | Partial |
| RK290 | [Random Forest Return Classification](random-forest-return-classification.md) | ⏳ as a sizing or gating model · ⛔ long-short stock selection | Yes |
| RK291 | [Gradient-Boosted Trees Return Prediction](gradient-boosted-trees-return-prediction.md) | ✅ as lot sizing (V13, V14) · ⛔ as a return-direction trade | Yes |
| RK293 | [News / Financial Sentiment NLP](news-financial-sentiment-nlp.md) | ⏳ as a risk input (market-level pessimism) · ⛔ as a stock-level news trade | Yes |
| RK294 | [Triple-Barrier Labeled ML Strategy](triple-barrier-labeled-ml-strategy.md) | 🧪 as labels for lot outcomes (C-ML1) | Yes |
| RK295 | [Conformal Prediction Uncertainty Wrapper (CP-MAPIE)](conformal-prediction-uncertainty-wrapper-cp-mapie.md) | 🧪 as uncertainty-aware lot sizing | Yes |
| RK296 | [Dynamic Copula-Vine Regularized Factor Allocation](dynamic-copula-vine-regularized-factor-allocation.md) | ⏳ for a multi-asset book (CVaR allocation) | Yes, as a backtest book |
| RK297 | [Fractional Hurst-Driven Adaptive Bandwidth Mean Reversion](fractional-hurst-driven-adaptive-bandwidth-mean-reversion.md) | 🧪 the Hurst diagnostic (C-MR4) · ⏳ as an adaptive band width | Yes |
| RK300 | [Fractional Differentiation Feature Pipeline](fractional-differentiation-feature-pipeline.md) | 🧪 as a feature transform (C-ML5) | Yes |
| RK306 | [Microprice / Queue-Imbalance Signal](microprice-queue-imbalance-signal.md) | 🧪 research code (C-MS2; L1 quotes only) · ⏳ as a fair-value check at a live trigger | Research code |
| RK311 | [FinBERT Sentiment-Driven Event Arbitrage](finbert-sentiment-driven-event-arbitrage.md) | ⏳ as a market-level input (RK293) · ⛔ as a stock-level event trade | Yes |
| RK314 | [Hawkes-Jump Diffusion Multivariate Event Detection](hawkes-jump-diffusion-multivariate-event-detection.md) | ⏳ as a daily stress gauge (jump intensity) · ⛔ at event frequency | Yes |
| RK317 | [Meta-Labeling Primary Signals](meta-labeling-primary-signals.md) | ✅ (V13: a model scales grid buys by the chance the lot reaches its target) | Yes |
| RK319 | [Vol-Harvesting Dynamic Asymmetric Grid](vol-harvesting-dynamic-asymmetric-grid.md) | ✅ this is volatility-ai's own design (V5, the champion) | Yes |
| RK322 | [Order-Book Imbalance Signal](order-book-imbalance-signal.md) | 🧪 research code (C-MS2) · ⛔ as a trade (needs depth and tick data) | Research code |
| RK328 | [Neural Rough Volatility Path Signature Factor Model](neural-rough-volatility-path-signature-factor-model.md) | ⏳ in principle (path-signature strategies have a framework) · ⛔ as a factor model here | Research code |
| RK346 | [SAC Continuous-Action Trading Agent](sac-continuous-action-trading-agent.md) | 🧪 research code (A1) · ❌ for now as a trader (A1) | Yes |
| RK347 | [DDPG / TD3 Continuous-Control Trader](ddpg-td3-continuous-control-trader.md) | 🧪 research code (A1) · ❌ for now as a trader (A1) | Yes |
| RK349 | [Time-Series Generative Adversarial Network (TimeGAN)](time-series-generative-adversarial-network-timegan.md) | ⏳ as a stress-test generator (RK200) · not a strategy | Yes, as a backtest book |
| RK363 | [TWAP Execution](twap-execution.md) | 🧪 the schedule is the zero-risk-aversion case of the Almgren-Chriss lead · ⛔ not needed | Research code |
| RK366 | [Implementation-Shortfall / Almgren–Chriss](implementation-shortfall-almgren-chriss.md) | 🧪 research code (the trajectory) · ⏳ as a measurement (shortfall of each fill, RK250) | Research code |
| RK372 | [PPO Reinforcement-Learning Trader](ppo-reinforcement-learning-trader.md) | 🧪 research code (A1) · ❌ for now as a trader (A1) | Yes |
| RK373 | [Generative Moment Matching Network (GMMN) Portfolio Simulator](generative-moment-matching-network-gmmn-portfolio-simulator.md) | ⏳ as a stress-test sampler · not a strategy | Yes, as a backtest book |
| RK395 | [Generative Score-Based Diffusion Macro Factor Synthesizer](generative-score-based-diffusion-macro-factor-synthesizer.md) | ⏳ as a stress-test generator (RK200) · not a strategy | Yes, as a backtest book |

### Concepts

| Concept | Verdict | Fit with this project |
|---|---|---|
| [Adaptive approach to regime-aware allocation](concepts/adaptive-approach-to-regime-aware-allocation.md) | In use | ✅ in use · the project already does this |
| [Adaptive approach to tail-risk hedging and allocation](concepts/adaptive-approach-to-tail-risk-hedging-and-allocation.md) | In use | ✅ in use · the project already does this |
| [Adaptive approach to leveraged-ETF exposure rebalancing](concepts/adaptive-approach-to-leveraged-etf-exposure-rebalancing.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Bayesian approach to regime-aware allocation](concepts/bayesian-approach-to-regime-aware-allocation.md) | Worth testing | ⏳ worth testing · a concrete test is below |
| [High-frequency approach to momentum/trend forecasting](concepts/high-frequency-approach-to-momentum-trend-forecasting.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Markov-state-based approach to regime-aware allocation](concepts/markov-state-based-approach-to-regime-aware-allocation.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Model for ETF rotation](concepts/model-for-etf-rotation.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Model for leveraged-ETF exposure rebalancing](concepts/model-for-leveraged-etf-exposure-rebalancing.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Model for momentum/trend forecasting](concepts/model-for-momentum-trend-forecasting.md) | Worth testing | ⏳ worth testing · a concrete test is below |
| [Multi-scale approach to ETF rotation](concepts/multi-scale-approach-to-etf-rotation.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Multi-scale approach to momentum/trend forecasting](concepts/multi-scale-approach-to-momentum-trend-forecasting.md) | Worth testing | ⏳ worth testing · a concrete test is below |
| [Multi-scale approach to sector allocation](concepts/multi-scale-approach-to-sector-allocation.md) | Worth testing | 🧪 worth testing · a concrete test is below |
| [Multi-scale approach to tail-risk hedging and allocation](concepts/multi-scale-approach-to-tail-risk-hedging-and-allocation.md) | Worth testing | ⏳ worth testing · a concrete test is below |
| [Adaptive approach to momentum/trend forecasting](concepts/adaptive-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | ⏳ as a long-or-cash overlay (as RK1) · ⛔ for stock members |
| [Bayesian approach to momentum/trend forecasting](concepts/bayesian-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | ⏳ via the trend-filter literature · no method-specific evidence |
| [Conformal-prediction-based approach to momentum/trend forecasting](concepts/conformal-prediction-based-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | 🧪 conformal sizing exists · ⏳ as an uncertainty wrapper |
| [Copula-based approach to factor risk-parity allocation](concepts/copula-based-approach-to-factor-risk-parity-allocation.md) | Researched (ranks 426–700) | ⏳ for a multi-ETF book (CVaR budgets) |
| [Fractional-order approach to momentum/trend forecasting](concepts/fractional-order-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | 🧪 the Hurst diagnostic exists (C-MR4) · ⛔ as a forecast |
| [Markov-state-based approach to momentum/trend forecasting](concepts/markov-state-based-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | 🧪 the regime models exist (C-R3) · ⏳ as a regime input |
| [Model for covariance estimation for portfolio risk](concepts/model-for-covariance-estimation-for-portfolio-risk.md) | Researched (ranks 426–700) | ⏳ for a multi-ETF book (use shrinkage) |
| [Model for regime-aware allocation](concepts/model-for-regime-aware-allocation.md) | Researched (ranks 426–700) | 🔬 this is the project's own regime work (V17, N5, N6, C-R3) |
| [Model for sector allocation](concepts/model-for-sector-allocation.md) | Researched (ranks 426–700) | 🧪 relative-strength rotation is built (X3) · unmeasured |
| [Model for tail-risk hedging and allocation](concepts/model-for-tail-risk-hedging-and-allocation.md) | Researched (ranks 426–700) | 🔬 the project's equivalent is the regime exit (V17, N5) |
| [Nonlinear approach to momentum/trend forecasting](concepts/nonlinear-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | ⏳ via the trend-filter literature · ⛔ for ML variants |
| [Recursive approach to tail-risk hedging and allocation](concepts/recursive-approach-to-tail-risk-hedging-and-allocation.md) | Researched (ranks 426–700) | ⏳ as an alternative exit trigger · test against N5 |
| [Robust approach to covariance estimation for portfolio risk](concepts/robust-approach-to-covariance-estimation-for-portfolio-risk.md) | Researched (ranks 426–700) | ⏳ for a multi-ETF book |
| [Robust approach to factor risk-parity allocation](concepts/robust-approach-to-factor-risk-parity-allocation.md) | Researched (ranks 426–700) | ⏳ for a multi-ETF book · no method-specific evidence |
| [Robust approach to momentum/trend forecasting](concepts/robust-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | ⏳ in principle · no method-specific evidence |
| [Stochastic-process-based approach to momentum/trend forecasting](concepts/stochastic-process-based-approach-to-momentum-trend-forecasting.md) | Researched (ranks 426–700) | ⏳ as a long-or-cash overlay (as RK1) · ⛔ for stock members |
