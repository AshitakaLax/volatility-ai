# Judge: Dual Anchor: 52-Week and Historical High (D27)

**Verdict: moderate** (suggested strong, moved down one step; confidence medium). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

Moved down from strong to moderate. The scorecard clears every strong gate (skill +59, consistency 94%, robust min +40, corrections not worse), but breadth only at the edge, exactly 50%, with GLD as one of the four assets past the 80th percentile.

The main reason is the adapter. The harness lines each extra up with the asset's own sessions, which the windows show: form p's TQQQ window starts 252 TQQQ sessions after its first bar, while form b, which needs no warm-up, starts on its third. The historical high is a cumulative maximum, so on TQQQ, RSP, TLT, GLD and IWM the 'historical high' is QQQ's high since that asset's first bar, not QQQ's all-time high. TQQQ's row reads 2010-2015 QQQ as at its high (cash) where the stated rule would read recovery (1.25 lots). Mean exposure shows it: 0.92 on QQQ, SPY and AAPL, 0.60-0.69 on the late starters. The row the project cares most about measures a different rule.

The objective also argues for caution. Against buy-and-hold, the primary cuts no drawdown on the median asset and deepens SPY's and IWM's. Its 103 of 126 improved corrections are partly built in, since correction windows start at highs and the rule is in cash within 2% of the high. On TQQQ it beats the null (82nd percentile) but loses to buy-and-hold: Calmar 0.36 against 0.43, the same -82% drawdown, 6 points less CAGR. The 1.25 recovery lots fire 5-10% below the high, inside declines.

## What would change it

A re-run with the anchor on QQQ's full history for every asset. If breadth and the TQQQ row hold up there, strong is back in reach; if the late-start rows fall, moderate is generous. An engine study that drops the 1.25 recovery leg and still cuts TQQQ's drawdown would be the strongest support.
