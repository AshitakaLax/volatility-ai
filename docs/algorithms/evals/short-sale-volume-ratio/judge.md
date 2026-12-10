# Judge: Short-Sale Volume Ratio (D44)

**Verdict: moderate** (suggested moderate, not moved; confidence low; independent judge).

Causality passes on every asset and form, the adapter calls the registered rule (cash when QQQ
rose more than one standard deviation on a session whose FINRA short-volume ratio, or its 5-session
EMA, is above its trailing 85th percentile), and about nine one-session flags a year over 2017-2026
is enough to judge. Two timing questions stay open. FINRA posts the ratio the evening of the
session, after the close. Window starts in this harness come two sessions after the first valid
decision, and here the first decision is one session later than a ratio on its own session would
allow. That suggests the screen pairs QQQ's up day with the previous session's ratio, not the
same session's, unless the first FINRA file was simply missing. Next-close execution then puts
the cash on the second session after the flag, while the engine form acts on the session after.
The input also changes construction in August 2018.

Within those limits, the effect is timing and it is consistent. With 4% of sessions in cash, the
median asset sits at the 74.5th percentile of the exposure-matched null, 15 of 16 asset-halves
beat their null median, and no asset is harmed. The skill is concentrated where the signal comes
from: TQQQ (92nd percentile, 83.5 and 85 by half), QQQ (86th) and AAPL (96th). TQQQ gains 7.5
points of CAGR (+43.0% vs +35.5%) with a slightly smaller drawdown. RSP is at the 62nd percentile,
with no drawdown change, and the 2-session pause loses the broad-market assets entirely
(skill +4).

What would change it: confirming the session pairing. If the ratio and the up day turn out to come
from different sessions, re-run with them paired. If skill holds after that, and the engine study
(keyed to the next session) shows the effect on TQQQ, strong becomes reachable. If it fades, the
current numbers belong to a different rule and marginal would fit.
