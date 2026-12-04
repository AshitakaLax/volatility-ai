---
name: finbert-sentiment-driven-event-arbitrage
title: FinBERT Sentiment-Driven Event Arbitrage
description: >-
  Score news, filings or call transcripts with FinBERT (a BERT model trained on financial text)
  and trade the price reaction. FinBERT beats dictionaries at classification, and LLM headline
  scores predict next-day returns out of sample, mostly in small stocks after bad news and
  decaying as such models spread. Stock-level event trades are out of character; built as a
  gate reading event scores (`rk311_event_sentiment`). Needs a licensed, exactly timestamped
  text archive, which the repository lacks.
kind: algorithm
id: RK311
rank: 311
family: NLP / event-driven
roles: [entry_gate, signal, forecaster]
inputs: [sentiment_text, event_calendar, ohlcv_daily]
timeframe: event
asset_classes: [individual_stocks, stock_universe, index_etfs, leveraged_etfs]
project_fit: reference_only
implemented: "yes"
strategy_ids: [rk311_event_sentiment]
code: [research.strategies.library_sizing:LibrarySizing, research.strategies.signal_library:EventSentimentGate, research.catalog.technical_ml:SentenceClassifier, research.catalog.technical_ml:event_sentiment_trades]
related: [RK293, RK45, V6]
evidence: published
influence_tier: unrated
influence_score: null
evaluated: null
doc_status: researched
updated: "2026-12-03"
---
# FinBERT Sentiment-Driven Event Arbitrage

**Ledger ID RK311** · rank 311 of 14,225 in the
[ranked algorithm list](../algorithm_ledger.md#8c-the-ranked-algorithm-list-csv-import) ·
researched 2026-10-27 · revised 2026-12-03

## At a glance

Score the sentiment of news, filings or call transcripts with FinBERT and trade the price reaction. FinBERT
is a better classifier than dictionaries (Huang, Wang & Yang 2023), and the return evidence comes from larger
language models: ChatGPT headline scores predict next-day returns out of sample, mostly in small stocks and
after bad news, with returns shrinking as LLM adoption rises (Lopez-Lira & Tang). It needs a licensed,
exactly timestamped text archive, not held. It is built as the grid gate `rk311_event_sentiment`
(`EventSentimentGate`, reading event scores from a CSV; `technical_ml.SentenceClassifier` scores sentences),
unmeasured. Verdict: reference only; FOMC and earnings dates already size the grid (V6) without reading the
text, and the tradable edge is small-stock and fast-decaying.

## The rule

```text
for each event (headline, filing, transcript) with time stamp tau: score = FinBERT(text) in [-1, 1]
trade the stock (or pause the index book) at the next bar after tau by the score's sign and size
gate here: pause grid buys for N sessions after an event scored below a threshold
```

### Variants

| Variant | What changes | Source |
|---|---|---|
| Market-level sentiment index | aggregate tone | RK293 |
| LLM scores | ChatGPT-class models | Lopez-Lira & Tang |
| Calendar-only events | no text | V6 |

## Input structures

| Input | Key | Needed for | Point-in-time rule | In this repository | How to obtain |
|---|---|---|---|---|---|
| Timestamped text / scores | `sentiment_text` | the signal (required) | publication time, and score time if later | file only | ask the user for a feed |
| Event dates | `event_calendar` | event alignment | known in advance | present (megacap earnings, FOMC) | — |
| Daily bars | `ohlcv_daily` | reactions | after the event | present | — |

## How it influences the outcome

* **Channel:** an event `forecaster` used as a gate or a stock-level `signal`.

## Ways to use it

| Use | How, here | Owner's rules | Status |
|---|---|---|---|
| Post-event gate | `strategy_id: rk311_event_sentiment`, `signal_params: "path=FILE"` | allowed | built, unmeasured |
| Stock event trades | `technical_ml.event_sentiment_trades` | allowed but out of character | research code |

## Asset compatibility

| Asset class | Works? | Basis | Notes |
|---|---|---|---|
| `individual_stocks`, `stock_universe` | next-day predictability, decaying | published (Lopez-Lira & Tang) | in scope; data missing |
| `index_etfs`, `leveraged_etfs` | through megacap events | mechanism | in scope |

## Evidence

### For

* **Araci (2019)**, arXiv 1908.10063: state-of-the-art on Financial PhraseBank and FiQA. (Abstract.)
* **Huang, Wang & Yang (2023)**, *CAR* 40(2): beats Loughran-McDonald and ML baselines on analyst-report
  sentences; others understate earnings-call informativeness by at least 18%. (Abstract.)
* **Lopez-Lira & Tang** (arXiv 2304.07619): LLM headline scores predict out-of-sample daily returns,
  stronger in small stocks and after bad news. (Abstract.)

### Against, and what it means here

* Exact timestamps and licensed archives; duplicates leak.
* Small-stock, fast-decaying edge.

### What this repository has measured

Nothing.

## Evaluation

Not evaluated; blocked on `sentiment_text` (not asked in this pass).

## Influence ranking

Unrated.

## Failure modes

1. **Timestamp leakage.**
2. **Decay** as LLMs spread.

## Related and equivalent algorithms

* [News / Financial Sentiment NLP](news-financial-sentiment-nlp.md) (RK293), [PEAD](post-earnings-announcement-drift-pead.md)
  (RK45).
* V6.

## Open questions

* None until a text feed exists.

## References

Full texts could not be opened from the research environment; each item says what was
checked. Not re-searched in the 2026-12-03 revision.

* Araci, D. (2019). "FinBERT: Financial Sentiment Analysis with Pre-trained Language Models."
  <https://arxiv.org/abs/1908.10063>. Abstract.
* Huang, A. H., Wang, H., Yang, Y. (2023). "FinBERT: A Large Language Model for Extracting Information from
  Financial Text." *Contemporary Accounting Research* 40(2), 806–841. Abstract.
* Lopez-Lira, A., Tang, Y. "Can ChatGPT Forecast Stock Price Movements?" <https://arxiv.org/abs/2304.07619>.
  Abstract.
