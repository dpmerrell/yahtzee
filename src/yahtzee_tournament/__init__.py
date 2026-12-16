"""Automated matches using the existing Yahtzee scoring rules."""

from .agents import RandomLegalAgent, SolverAgent
from .match import (
    CATEGORIES,
    Action,
    Agent,
    MatchResult,
    Observation,
    Scorecard,
    play_match,
)

__all__ = [
    "CATEGORIES",
    "Action",
    "Agent",
    "MatchResult",
    "Observation",
    "RandomLegalAgent",
    "Scorecard",
    "SolverAgent",
    "play_match",
]
