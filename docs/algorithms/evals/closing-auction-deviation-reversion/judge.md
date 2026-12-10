# Judge: Closing-Auction Deviation Reversion (D26)

**Verdict: harmful (suggested harmful, not moved), confidence low.**

The run passes the causality audit (120 cuts from 2016 to 2026 on every asset and form). The
adapter computes the pre-registered rule: a move of more than 0.3% (or 0.5%) from QQQ's 15:55
open to the close, on last-five-minute volume above twice its previous 20-session mean, with
up and down spikes kept separate. The numbers, however, cannot carry a verdict. The primary
raises its flag on 9 sessions in 10.9 years, form b on 2 and form a on 14. The exposure
therefore rounds to 1.00 everywhere, and each percentile reflects what a few sessions
returned. The halves contradict each other on most assets (RSP 2.5 then 96, SPY 1.0 then
94). Each flag also names a single session, and next-close execution holds it for the session
after that one, so the screen does not measure the session the rule acts on.

Why it stays harmful: the scorecard's arithmetic puts it there (skill -36.5, robust minimum
-89.5), and the rules do not allow an upward move past a validity concern. Read the tier as
"no measurable information," not as a demonstrated harm. The total effect on TQQQ and RSP is
nil (dCAGR -0.6pp and -0.2pp, Calmar unchanged on TQQQ).

What would change it: only a run that measures the session the rule names (next_open on bars
with opens) and has enough events to be judged. At about one spike a year that is unlikely
on a decade of minute data, so the candidate stays reference_only.
