"""Roll dice and score simultaneous rounds without interactive input."""

from dataclasses import dataclass
from random import Random
from typing import Protocol, Sequence

from yahtzee.dice import dice_to_state, state_to_dice, subtract_dice_states
from yahtzee.iterators import dice_substate_iter
from yahtzee.payoffs import PAYOFF_LS, compute_payoff

CATEGORIES = tuple(name for name, _ in PAYOFF_LS)

# An integer scores that category. A tuple counts dice to reroll by face (1–6).
type Reroll = tuple[int, int, int, int, int, int]
type Action = int | Reroll


@dataclass(frozen=True)
class Scorecard:
    """Scores ordered by CATEGORIES. None marks an unused category."""

    scores: tuple[int | None, ...]

    @property
    def total(self) -> int:
        return sum(score for score in self.scores if score is not None)


@dataclass(frozen=True)
class Observation:
    round_number: int
    roll_number: int
    dice: tuple[int, ...]
    scorecard: Scorecard
    legal_actions: tuple[Action, ...]


class Agent(Protocol):
    def choose_action(self, observation: Observation) -> Action: ...


@dataclass(frozen=True)
class MatchResult:
    """Final scorecards and winning seat indices in input order."""

    scorecards: tuple[Scorecard, ...]

    @property
    def winners(self) -> tuple[int, ...]:
        totals = tuple(card.total for card in self.scorecards)
        best = max(totals)
        return tuple(seat for seat, total in enumerate(totals) if total == best)


def play_match(agents: Sequence[Agent], *, seed: int | None = None) -> MatchResult:
    """Run one round per category, with an independent dice stream per seat."""
    agents = tuple(agents)
    if len(agents) < 2:
        raise ValueError("A match requires at least two agents.")

    match_rng = Random(seed)
    dice_rngs = tuple(Random(match_rng.getrandbits(128)) for _ in agents)
    scorecards = tuple(Scorecard((None,) * len(CATEGORIES)) for _ in agents)

    for round_number in range(1, len(CATEGORIES) + 1):
        scorecards = tuple(
            _play_turn(agent, card, rng, seat, round_number)
            for seat, (agent, card, rng) in enumerate(zip(agents, scorecards, dice_rngs))
        )

    return MatchResult(scorecards)


def _play_turn(
    agent: Agent, card: Scorecard, rng: Random, seat: int, round_number: int
) -> Scorecard:
    available = tuple(index for index, score in enumerate(card.scores) if score is None)
    dice = tuple(rng.randint(1, 6) for _ in range(5))

    for roll_number in range(1, 4):
        counts = dice_to_state(dice)
        legal_actions: tuple[Action, ...] = available
        if roll_number < 3:
            legal_actions += tuple(reroll for reroll in dice_substate_iter(counts) if any(reroll))
        observation = Observation(round_number, roll_number, dice, card, legal_actions)
        action = agent.choose_action(observation)

        if not _is_legal_action(action, legal_actions):
            raise ValueError(
                f"Illegal action from seat {seat} in round {round_number}, "
                f"roll {roll_number}: {action!r}"
            )
        if isinstance(action, int):
            score = int(compute_payoff(action, counts))
            return Scorecard(card.scores[:action] + (score,) + card.scores[action + 1:])

        kept = state_to_dice(subtract_dice_states(counts, action))
        dice = kept + tuple(rng.randint(1, 6) for _ in range(sum(action)))

    raise RuntimeError("The final roll must end with a score.")


def _is_legal_action(action: Action, legal_actions: tuple[Action, ...]) -> bool:
    if type(action) is int:
        return action in legal_actions
    if type(action) is tuple and all(type(count) is int for count in action):
        return action in legal_actions
    return False
