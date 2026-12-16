# Yahtzee solver

This project starts from the installed `yahtzee-solve` 0.0.1 package by David
Merrell. Its [upstream repository](https://github.com/dpmerrell/yahtzee) and
original license are credited in this project. The solver source and precomputed
game state values are in `src/yahtzee`.

## Install

Use Python 3.12. Create a virtual environment on the machine where you will
run the project. On a Linux cluster, load the site's Python 3.12 module first
if required.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install --no-build-isolation .
.venv/bin/play_yahtzee
```

On Windows, use `python -m venv .venv` with Python 3.12 on PATH and run the
corresponding commands using `.venv\Scripts\python.exe` and
`.venv\Scripts\play_yahtzee.exe`.

The solver uses `pkg_resources` to load its packaged data, so setuptools
81.0.0 is pinned for both building and running the package.

## Play an automated match

```python
from yahtzee_tournament import RandomLegalAgent, SolverAgent, play_match

result = play_match([RandomLegalAgent(seed=1), SolverAgent()], seed=42)
print([card.total for card in result.scorecards])
print(result.winners)  # Zero-based seat indices, including any ties.
```

The engine plays one round per scoring category. Each agent rolls five dice,
can reroll up to twice, and fills one unused category per round. To add an
agent, implement `choose_action(observation)` and return an entry from
`observation.legal_actions`. A scoring action is an index into `CATEGORIES`.
A reroll action is a tuple of six counts, one for each die face.
