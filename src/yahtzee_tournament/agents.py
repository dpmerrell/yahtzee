"""Starter agents for automated matches."""

from random import Random

from yahtzee.dice import dice_to_state
from yahtzee.game_player import OptimalPlayer

from .match import Action, Observation


class RandomLegalAgent:
    """Choose uniformly among the legal scoring and reroll actions."""

    def __init__(self, *, seed: int | None = None):
        self._rng = Random(seed)

    def choose_action(self, observation: Observation) -> Action:
        return self._rng.choice(observation.legal_actions)


class SolverAgent:
    """Use the existing single-player solver to maximize expected score."""

    def __init__(self):
        self._player = OptimalPlayer()
        self._game_state: tuple[bool, ...] | None = None

    def choose_action(self, observation: Observation) -> Action:
        game_state = tuple(score is not None for score in observation.scorecard.scores)
        if game_state != self._game_state:
            self._player.set_game_state(game_state)
            self._game_state = game_state

        dice_state = dice_to_state(observation.dice)
        self._player.set_turn_state((observation.roll_number, dice_state))
        return self._player.get_action()
