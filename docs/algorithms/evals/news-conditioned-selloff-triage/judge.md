# Judge: News-Conditioned Selloff Triage (D28)

**Verdict: negligible (suggested negligible, not moved), confidence low.**

Causality passes everywhere (120 cuts per asset and form). The rule is the pre-registered
one: a QQQ session falling more than 1.5 standard deviations of the previous 63 sessions,
split by whether it was an FOMC or mega-cap earnings day, with cash or a 1.25 lot on the next
decision. The run has a coverage problem the scorecard cannot see. The news-day input is one
of the derived series and exists only in the later years. The primary fires exactly 36 times
on every asset, whether the window starts in 1999 or 2010. Because the signal code fills
missing news days with 0, every earlier year counts as "no news". The primary is therefore
pinned to buy-and-hold for 5-17 years per asset while its null scatters the same 36 cash days
across the whole window, and the variant boosts every pre-coverage selloff as "quiet". The
primary is also a one-session flag measured a session late by next-close execution.

Why it stays negligible: none of those flaws hides an effect on the primary. Its median sits
at the 41st percentile, and in the second halves, where the input exists, it is near the
47th. Every form is negative, however. Holding cash for five sessions after a news-day
selloff scores -78, with six of eight assets at or below the 20th percentile and TQQQ down
7.1pp of CAGR. That is clear evidence against using these selloffs as a pause or cash
trigger. It is recorded as a robustness warning, not a move, because the primary decides the
tier.

What would change it: a re-run with the input set to NaN outside its coverage and with opens
(next_open). If the primary still sits at the null, negligible is final; if it falls to the
5-session variant's level, harmful.
