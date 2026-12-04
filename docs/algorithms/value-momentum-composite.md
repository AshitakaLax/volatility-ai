---
name: value-momentum-composite
title: Value-Momentum Composite
description: >-
  Rank stocks on a fixed 50/50 blend of a value score (book-to-price) and 12-1 momentum and
  hold the top group. Reach for it as a long-only stock-selection allocator for a separate
  book: value and momentum are each rewarded everywhere and negatively correlated, so the
  blend is steadier than either. That negative correlation is mostly a long/short property;
  it needs point-in-time fundamentals and a survivorship-free universe, neither of which the
  repository holds.
kind: algorithm
id: RK5
rank: 5
family: Equity factor / multi-factor
roles: [allocator]
inputs: [stock_universe, fundamentals, multi_asset_closes]
timeframe: monthly
asset_classes: [stock_universe, individual_stocks, index_etfs, futures, fx, bond_etfs, commodity_etfs]
project_fit: candidate
implemented: "yes"
strategy_ids: [book:value_momentum]
code: [research.strategies.allocator_library:value_momentum, research.strategies.portfolio_book:run_portfolio, tools/portfolio_book.py, research.catalog.factors:value_momentum_composite, research.catalog.factors:rank_z]
related: [RK6, RK48, RK65, RK7, X3, A5]
evidence: strong
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# Value-Momentum Composite

**Ledger ID RK5** · rank 5 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Rank stocks on a blend of a value score (cheapness) and a momentum score (trailing return)
and hold the best combined names. The case for blending is one of the strongest results in
the factor literature: value and momentum are each rewarded in every market and asset class
Asness, Moskowitz & Pedersen (2013) studied, and they are *negatively* correlated, so the
combination is far steadier than either. It needs a survivorship-free stock universe and
point-in-time book values; the repository has neither (the allocator takes a fundamentals
CSV the user would supply). It is built as the long-only `value_momentum` allocator in the
portfolio book (backtest only), unmeasured. Verdict: candidate, as a separate stock book
unrelated to the TQQQ grid; the key caveat is that the negative correlation is a long/short
property, and long-only value and momentum share market beta.

## The rule

### As published (Asness, Moskowitz & Pedersen 2013)

```
for each stock, monthly:
    value_z    = rank z-score of book/price
    momentum_z = rank z-score of the return over t-12..t-2
    score      = 0.5 value_z + 0.5 momentum_z           # weights fixed in advance
long the top group; the academic form also shorts the bottom group
```

The repository's allocator (`allocator_library.value_momentum`) averages the rank z-scores
of book-to-market (latest `book_equity` / `market_cap` published on or before the last
close) and 12-1 momentum, and holds the top 20% equal weight, long-only.

### Variants

| Variant | What changes | Source |
|---|---|---|
| Composite value | E/P, CF/P and B/P averaged | practitioner standard |
| Value and momentum everywhere | the same blend on country indices, bonds, currencies, commodities | AMP 2013 |
| Two-ETF book | a value ETF and a momentum ETF held 50/50 or by HRP | this repository's cheap route |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Stock universe with delistings | `stock_universe` | the cross-section (required) | membership as of each date | missing | ask the user (roadmap §5) |
| Book equity and market cap | `fundamentals` | the value score (required) | `date` = publication date | file only | `--data fundamentals=FILE` (ask the user for a source) |
| Daily closes of the universe | `multi_asset_closes` | momentum, returns | known after the close | present for ETFs only | — |

Without a stock universe the allocator can run on ETFs, but book-to-market of an ETF is not
the published value score. Not asked in this documentation pass; an evaluation would need
the user's answer on both missing inputs.

## How it influences the outcome

* **Channel:** cross-asset weights (`allocator`).
* **Return and drawdown:** long-only, it holds market beta plus the two tilts; the blend's
  steadiness depends on the legs' negative correlation, which is weaker long-only.
* **Turnover:** monthly; the value leg is slow, the momentum leg turns over more.
* **With the grid and the no-loss guard:** none; it is a separate book. The portfolio book
  routes every sale through the no-loss guard unless `--allow-loss` is passed.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Long-only stock basket | `python -m tools.portfolio_book --allocator value_momentum --data fundamentals=FILE --universe ...` | allowed; backtest only (roadmap §1) | built, unmeasured; blocked on data |
| Two-ETF value + momentum book | `python -m tools.rotation --mode hrp --universe <value ETF> <momentum ETF>` | allowed | runnable, unmeasured |
| Research on published factor returns | Ken French HML and UMD series | n/a | not done |
| Long/short composite | — | excluded: short leg | — |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `stock_universe` | yes | published (AMP 2013, US, UK, Europe, Japan) | in scope; data missing |
| `individual_stocks` | as members | published | in scope |
| `index_etfs` | yes, country indices | published (AMP 2013) | in scope |
| `futures`, `fx` | yes | published (AMP 2013) | out of scope |
| `bond_etfs`, `commodity_etfs` | partly | published for the underlying markets (AMP 2013); mechanism for ETFs | in scope |

## Evidence

### For

* **Asness, Moskowitz & Pedersen (2013)**, *Journal of Finance*: consistent value and
  momentum premia across eight markets and asset classes; the two are negatively correlated
  within and across asset classes; a three-factor global model captures common risk, partly
  funding liquidity. (Abstract.)
* Ken French's library and AQR publish the factor returns, so the combination can be studied
  without stock data. (The CSV's references.)

### Against, and what it means here

* **Both legs can be out of favour for years.** Value's 2017–2020 drawdown was about −55%,
  the largest since 1963 in one study and the worst since the 1920s in another (Arnott et al.
  2021; BlackRock). *For this project:* a long-only basket would have lagged QQQ badly over
  the warehouse window.
* **The negative correlation is a long/short property.** *For this project:* the long-only
  blend keeps most of the market's drawdown.
* **Point-in-time fundamentals are required**; restated data inflates the value leg.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated yet. Blocked on `stock_universe` and `fundamentals`: the core spread is single
assets, and an allocator over seven ETFs with book-to-market undefined is not this rule. When
the user supplies a universe and fundamentals, run `allocator` mode against equal weight.

## Influence ranking

Unrated.

## Failure modes

1. **Long value droughts** (2017–2020) that momentum does not offset in a long-only book.
2. **Momentum crashes** in panic rebounds (Daniel & Moskowitz 2016).
3. **Data bias:** survivorship and restated fundamentals overstate the backtest.

## Related and equivalent algorithms

* [12-1 Momentum](12-1-momentum-skip-month.md) (RK6) and
  [Book-to-Market Value](book-to-market-value.md) (RK48): the two legs.
* [Cross-Sectional Factor Momentum Rotation](cross-sectional-factor-momentum-rotation.md)
  (RK65): variant, rotating among factors.
* [Fama–French Five-Factor](fama-french-five-factor-model-portfolio.md) (RK9): the
  attribution model.
* X3, A5: the ETF route in `tools/rotation.py`.

## Open questions

* Does the blend's steadiness survive long-only on ETFs (a value ETF and a momentum ETF)?
* Which point-in-time fundamentals source would the owner accept?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Asness, C., Moskowitz, T., Pedersen, L. H. (2013). "Value and Momentum Everywhere."
  *Journal of Finance* 68(3), 929–985. Abstract.
* Arnott, R., Harvey, C. R., Kalesnik, V., Linnainmaa, J. (2021). "Reports of Value's Death
  May Be Greatly Exaggerated." *Financial Analysts Journal* 77(1). Summary (the −55%
  drawdown).
* BlackRock, "The Sleeping Giant: Value's Dormant not Dead". Summary.
* Daniel, K., Moskowitz, T. (2016). "Momentum Crashes." *Journal of Financial Economics*
  122(2), 221–247. Abstract.
* The CSV's own references: Ken French data library; AQR research.
