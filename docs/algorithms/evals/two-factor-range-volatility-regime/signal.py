"""
Screen adapter for Two-Factor Range-Based Volatility Regime (SV2F) (D35): the candidate's engine forms read as
an exposure decided at each close (research/strategies/market_state_screens.py,
on research/strategies/market_state_signals.py, the module the engine study
tools/probe_market_state_signals.py also runs). Pre-registration: README.md.
"""

from research.strategies.market_state_screens import exposure


def signal(bars, extras, form="p"):
    return exposure("D35", bars, extras, form)
