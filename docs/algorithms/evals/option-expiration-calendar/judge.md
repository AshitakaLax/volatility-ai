# Judge: Option Expiration Calendar (D22)

**Verdict: harmful** (suggested harmful, not moved; confidence low). Independent judge, 2026-12-05, reading only this folder's artifacts and the two modules the adapter calls.

## Why

The tier stands as suggested, but on weak footing. The harness trades at the next close, so an exposure decided at a session's close takes effect over the following close-to-close interval; the windows begin on each asset's third bar, which confirms it. The adapter raises the primary's flag on the expiration day itself, so what was measured is cash on the second session after monthly expiration, not the session after as README.md says. Each form lands a session late in the same way. Since the calendar is known in advance, the adapter could have named the intended session exactly.

As measured, the primary is harmful (skill -48.5; TLT 6, RSP 12, IWM 15, TQQQ 29; only QQQ above the null). The run that does fall on the session after expiration, form a's, scores -9.5: no effect rather than a harmful one. A validity concern cannot move a tier up, so harmful stays, with low confidence. Either way, the screen finds no benefit from stepping aside around expiration on any asset.

## What would change it

A re-run with the cash days aligned to the sessions the forms name. If the session-after reading comes back near -10 again, the right tier is negligible.
