# Sources: where to look, how much each counts, how to verify

## Contents

1. The tiers
2. Verifying a citation (APIs)
3. Access and what you can read
4. What to avoid

## 1. The tiers

Search the higher tiers first. A lower-tier source is a lead to a higher-tier one, and the
brief's `evidence` grade comes from the best source actually read.

### Tier 1: replication and meta-research

These say whether a published edge survived someone else's test, which is what the
`evidence` field most needs.

| Source | What it holds | Use it for |
|---|---|---|
| Open Source Asset Pricing (Chen & Zimmermann, *Critical Finance Review* 2022; openassetpricing.com) | about 200 cross-sectional stock predictors re-built from their papers, with code and replication status | whether a stock-level signal replicates; most need `stock_universe` |
| JKP Global Factor Data (Jensen, Kelly & Pedersen, "Is There a Replication Crisis in Finance?", *Journal of Finance* 2023; jkpfactors.com) | 153 factors across 93 countries, one methodology | factor robustness across markets and periods |
| Hou, Xue & Zhang, "Replicating Anomalies" (*Review of Financial Studies* 2020) | 452 anomalies re-tested with NYSE breakpoints and value weights | whether a stock anomaly survives microcaps being down-weighted |
| McLean & Pontiff, "Does Academic Research Destroy Stock Return Predictability?" (*Journal of Finance* 2016) | returns of 97 predictors before and after publication | expecting a published edge to shrink after publication |
| Harvey, Liu & Zhu, "... and the Cross-Section of Expected Returns" (*Review of Financial Studies* 2016) | the multiple-testing hurdle (t above about 3) | discounting a lone significant result |
| Bailey & López de Prado, "The Deflated Sharpe Ratio" (*Journal of Portfolio Management* 2014) | correcting a Sharpe ratio for the number of trials | judging a backtest that picked its best variant |

Survey and review articles also belong here: they map a literature in one read and point
at its replications and critiques.

### Tier 2: peer-reviewed journals

- Finance: *Journal of Finance*, *Journal of Financial Economics*, *Review of Financial
  Studies*, *Journal of Financial and Quantitative Analysis*, *Review of Finance*,
  *Management Science*, *Review of Asset Pricing Studies*, *Journal of Financial Markets*
  (microstructure, intraday).
- Practitioner, peer-reviewed: *Journal of Portfolio Management*, *Financial Analysts
  Journal*, *Journal of Investing*, *Journal of Index Investing* (ETF and leveraged-ETF
  mechanics), *Journal of Financial Data Science* (machine learning), *Quantitative
  Finance*.

### Tier 3: working papers

- **SSRN** (Financial Economics Network): most finance papers appear here first.
- **arXiv** `q-fin`: `q-fin.TR` (trading and microstructure), `q-fin.PM` (portfolio
  management), `q-fin.ST` (statistical finance), `q-fin.RM` (risk management), `q-fin.CP`
  (computational). Unrefereed: read the method and the out-of-sample design carefully.
- **NBER** working papers.

A working paper by authors with a refereed record, with an out-of-sample test, counts as
`published` evidence. An unrefereed paper with only an in-sample backtest is `thin`.

### Tier 4: practitioner research (leads, rarely evidence)

| Source | Good for | Caution |
|---|---|---|
| Allocate Smartly | published tactical-allocation and rotation strategies, tracked on one net-of-cost basis | details are behind a subscription; the public summaries name the source papers |
| Quantpedia | an encyclopedia of strategies, each linked to its source papers; a screener by asset class and holding period | many pages are paywalled; follow the paper, not the page's backtest |
| Alpha Architect, CXO Advisory | reviews and re-tests of academic papers | a re-test is useful evidence only when its method is shown |
| AQR research library, Man Institute, Research Affiliates, Robeco | long-history studies by practitioners, often with data | written by managers who sell the strategies |
| Concretum Group and similar quant shops | intraday and ETF-level rules, often posted on SSRN | check costs and the fill assumption |

### Tier 5: code (implementations, not evidence)

GitHub repositories show how a rule is implemented, never whether it works. The three
lists already mined for the ledger (`je-suis-tm/quant-trading`,
`georgezouq/awesome-ai-in-finance`, `wangzhe3224/awesome-systematic-trading`, ledger §5-7)
need not be searched again.

## 2. Verifying a citation

Confirm every source before it goes in a brief. These public APIs need no key; send only
the algorithm's title, authors or concept terms.

```bash
# Crossref: title, authors, venue, DOI
curl -s "https://api.crossref.org/works?query.bibliographic=Market+Intraday+Momentum+Gao&rows=3" \
  | python3 -c "import json,sys; [print(i.get('DOI'), i.get('title'), i.get('container-title')) for i in json.load(sys.stdin)['message']['items']]"

# OpenAlex: search, then forward citations (works that cite it) -- the critique search
curl -s "https://api.openalex.org/works?search=market%20intraday%20momentum&per-page=3"
curl -s "https://api.openalex.org/works?filter=cites:W<openalex-id>&sort=cited_by_count:desc&per-page=25"

# Semantic Scholar: search and citations
curl -s "https://api.semanticscholar.org/graph/v1/paper/search?query=market+intraday+momentum&fields=title,year,venue,externalIds,citationCount&limit=5"
curl -s "https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>/citations?fields=title,year,venue&limit=50"

# arXiv
curl -s "http://export.arxiv.org/api/query?search_query=cat:q-fin.TR+AND+all:momentum&max_results=10"
```

A citation is verified when the title, authors and year agree across the record and the
paper's own page. If they disagree (a different year, a working-paper title), cite the
version you read and say so. A DOI is written only when a resolver or record returned it.

## 3. Access and what you can read

| Where | Usually readable |
|---|---|
| arXiv, NBER, author home pages | full text |
| SSRN | abstract page; the PDF download often needs a browser session |
| Journals | abstract; full text when the paper is open access |
| Google Scholar | often refuses automated fetches; use OpenAlex or Semantic Scholar for citations |

Record the level you reached in each reference: `[checked: full text]`, `[checked:
abstract]`, `[checked: summary]` (a publisher's or reviewer's summary), `[checked:
secondary]` (described in another paper you read), `[checked: cited only]` (you confirmed
it exists but read nothing of it).

## 4. What to avoid

- Indicator vendors, trading-course sites, forum posts and video: no method, no
  out-of-sample test, survivor stories.
- SEO listicles and machine-generated strategy lists. The ranked CSV this catalog imported
  (ledger §8C) is the example: thousands of generated names, citations unrelated to
  trading.
- A backtest screenshot without the rule, the period, the costs and the fill assumption.
