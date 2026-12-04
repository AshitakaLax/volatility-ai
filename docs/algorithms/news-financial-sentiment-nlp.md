---
name: news-financial-sentiment-nlp
title: News / Financial Sentiment NLP
description: >-
  Turn news, filings or social text into sentiment scores and trade on them. The market-level
  finding (Tetlock) is that media pessimism predicts price pressure followed by reversal, noise
  rather than news, which matches the grid's premise that sentiment selloffs come back. Built as
  a grid gate reading a date-score CSV (`rk293_sentiment`); the San Francisco Fed's daily news
  sentiment index is already fetched. Stock-level news trading is a speed and licensing game.
kind: algorithm
id: RK293
rank: 293
family: NLP / sentiment
roles: [entry_gate, sizer, forecaster]
inputs: [sentiment_text, ohlcv_daily]
timeframe: daily
asset_classes: [index_etfs, leveraged_etfs, individual_stocks, stock_universe]
project_fit: candidate
implemented: "yes"
strategy_ids: [rk293_sentiment]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:SentimentGate, research.catalog.technical_ml:lexicon_score, research.catalog.technical_ml:pessimism_index, research.catalog.technical_ml:tetlock_positions]
related: [RK311, RK21]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# News / Financial Sentiment NLP

**Ledger ID RK293** · rank 293 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Turn news, filings or social text into sentiment scores and trade on them. The classic market-level finding
is Tetlock's (2007): high pessimism in a Wall Street Journal column predicted downward price pressure followed
by reversal, so media tone behaved like noise-trader sentiment rather than news about fundamentals. It needs a
timestamped text archive or a published sentiment index: the San Francisco Fed's daily News Sentiment Index is
in `data/external/frbsf_NEWS_SENTIMENT.csv` (market level; check its publication lag), while article-level text
is not held. It is built as the grid gate `rk293_sentiment` (`SentimentGate`, reading a `date,score` CSV),
unmeasured; Tetlock's pessimism index is research code. Verdict: candidate at the market level; the
pessimism-then-reversal pattern is the grid's premise, and the caveat is timestamp look-ahead in news archives.

## The rule

### As published (Tetlock 2007)

```text
score_i,t = model(text published before t)                 # dictionary (Loughran-McDonald) or FinBERT
market level: pessimism index -> expected short-term pressure, then reversal
gate here: pause (or allow) grid buys by the sentiment score's level / change
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Event-level sentiment | per-company news events | RK311 |
| Survey sentiment | Michigan consumer sentiment (UMCSENT) | `research/ml/sources.py` |
| Implied volatility as fear | VIX | RK21 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Sentiment scores | `sentiment_text` | the signal (required) | publication time (and score time if later) | partial: FRBSF daily index present; article text file only | `signal_params "path=FILE"` (ask the user for a feed) |
| Daily bars | `ohlcv_daily` | the book | after the close | present | — |

## How it influences the outcome

* **Channel:** buy permission (`entry_gate`) or size (`sizer`) from a sentiment `forecaster`.
* **With the grid:** buying into pessimism matches the reversal finding; pausing on pessimism would fight it.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Grid gate on a sentiment series | `strategy_id: rk293_sentiment`, `signal_params: "path=FILE"` | allowed | built, unmeasured |
| Pessimism index from text | `technical_ml.pessimism_index` | n/a | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `index_etfs` | market-level pressure and reversal | published (Tetlock 2007, DJIA) | in scope |
| `leveraged_etfs` | mechanism | in scope |
| `individual_stocks`, `stock_universe` | stock-level news | published elsewhere (speed game) | in scope; data missing |

## Evidence

### For

* **Tetlock (2007)**, *Journal of Finance* 62(3): media pessimism predicts downward pressure then reversion;
  extreme pessimism predicts high volume; no evidence of fundamental news content. (Abstract.)
* Later work on a century of NYT financial news concentrates the media-return link in recessions.
  (Summary.)

### Against, and what it means here

* Timestamps, duplicates, model drift and archive survivorship create look-ahead (the CSV's caveat).
* Licensed text; fast decay at the stock level.

### What this repository has measured

Nothing. The risk-governor study tested outside data as a buying pause (a consensus of five warnings), not
news sentiment.

## Evaluation

Not evaluated. The FRBSF index makes a market-level screen possible: `exposure` mode with decision from the
index's level (both directions pre-registered), lagged by its publication delay, on QQQ and TQQQ. Not run in
this pass.

## Influence ranking

Unrated.

## Failure modes

1. **Timestamp look-ahead.**
2. **Wrong sign:** pausing on pessimism removes the reversal buys.

## Related and equivalent algorithms

* [FinBERT Event Arbitrage](finbert-sentiment-driven-event-arbitrage.md) (RK311): event-level text.
* [VIX-Regime Exposure](vix-regime-conditional-equity-exposure.md) (RK21): fear from options.

## Open questions

* Does the FRBSF index's pessimism precede reversals in QQQ, as Tetlock's column did for the Dow?

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Tetlock, P. C. (2007). "Giving Content to Investor Sentiment: The Role of Media in the Stock Market."
  *Journal of Finance* 62(3), 1139–1168. Abstract.
* This repository: `research/ml/sources.py`, `data/external/frbsf_NEWS_SENTIMENT.csv` (Federal Reserve Bank of
  San Francisco Daily News Sentiment Index; not re-checked).
