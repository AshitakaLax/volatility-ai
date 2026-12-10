# Judge: Bond Variance Risk Premium Gate (D45)

**Verdict: decisive** (suggested decisive, not moved; confidence medium; independent judge).

**Why.** The screen is valid. The causality audit passes on all eight assets and three sets.
The adapter computes the README's proxy: (17 x MOVE/100)^2 minus TLT's 21-session realized
variance, cash while it is above its trailing 85th percentile, with the current session left
out of the threshold. Execution is next close, and at about 16 changes a year the rule makes
plenty of independent decisions. MOVE and TLT are strictly positive, so the harness's
extra-series defect, which dropped non-positive values, does not touch them. Every decisive
gate is met with margin: skill +94, breadth 75%, consistency 81%, worst set +76, positive
uplift and better corrections. The effect is timing, not exposure. At the same 0.83 exposure
the rule beats the null at the 96th-99.5th percentile on RSP, QQQ, SPY, IWM and AAPL, and on
each of them in both halves. All three pre-registered forms agree.

**For the project.** The rule cuts drawdown a lot for a little return: median max drawdown
19pp shallower, CAGR 0.85pp lower, 83 of 120 corrections improved. RSP's max drawdown goes
from -60% to -35% for 0.3pp of CAGR. TQQQ's goes from -82% to -65% for 2.4pp, with 13 of 15
corrections improved, including 2022 (-56% vs -80%). Confidence is medium, not high, for
four reasons:

- **TQQQ's first half.** In 2011-2018 TQQQ is below the null and below buy-and-hold on all
  three forms, so on the project's instrument the edge comes from 2019-2026.
- **Timing of the trade.** The cash episodes are short (about 5 sessions), and next-close
  execution trades each one a session after the engine form would act on it.
- **One data source.** MOVE comes from a single Yahoo file that no second source has checked.
- **A proxy.** The signal is the README's proxy, not a published bond variance premium.

**What would change it.** A second source showing that ^MOVE's stamps run later than the
session they carry would make it invalid until re-run. An engine study on TQQQ and RSP that
stayed inside its null would argue for strong at the next re-screen. A window extended
through another bull market that again found TQQQ below the null would do the same.
