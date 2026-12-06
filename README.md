# AIND Isolation

A game-playing agent for knight-move Isolation using minimax, alpha-beta pruning and iterative deepening, built for the Udacity Artificial Intelligence Nanodegree (2017-2018).

![Example game of isolation](viz.gif)

## Status
Done. Coursework from early 2018, revived in 2026 to run on Python 3.12 with uv, pytest, ruff and CI. Minimax, alpha-beta and iterative deepening are implemented; the three `custom_score*` heuristics were never developed beyond "count my legal moves".

## Quick start
Requires [uv](https://docs.astral.sh/uv/). uv installs the pinned Python (3.12) itself.

```powershell
uv sync
uv run python sample_players.py   # play one demo game (Random vs Greedy) and print the board
uv run pytest                     # run the tests
```

## Usage
Isolation is a two-player game on a 7x7 board. Players move like a knight in chess; every square a player has visited is blocked for the rest of the game. A player with no legal move loses, and each move has a time limit (150 ms by default).

- `game_agent.py`: the agents.
  - `MinimaxPlayer`: fixed-depth minimax search (default depth 3).
  - `AlphaBetaPlayer`: alpha-beta pruning with iterative deepening. It searches depth 1, 2, 3... until the move timer is about to run out, then returns the best move from the last search it finished.
  - `custom_score`, `custom_score_2`, `custom_score_3`: heuristics for the Student agents (all currently return the player's number of legal moves).
- `sample_players.py`: baseline players (`RandomPlayer`, `GreedyPlayer`, `HumanPlayer`) and heuristics (`null_score`, `open_move_score`, `improved_score`, `center_score`).
- `tournament.py`: round-robin tournament. Four alpha-beta agents (`AB_Improved` plus one per custom heuristic) each play 5 matches against 7 opponents. Every match is played from both sides from a random opening. It prints win rates and takes several minutes:

  ```powershell
  uv run python tournament.py
  ```

- Play against an agent in the terminal (`HumanPlayer` prompts for a move index):

  ```powershell
  uv run python -c "from isolation import Board; from sample_players import HumanPlayer; from game_agent import MinimaxPlayer; print(Board(HumanPlayer(), MinimaxPlayer()).play(time_limit=float('inf')))"
  ```

  The time limit is disabled so the human isn't timed out. Don't use `AlphaBetaPlayer` here: its iterative deepening only stops when the timer runs out, so with no time limit it never returns.
- Game replay viewer (`isoviz/`): serve the folder locally, then open `http://localhost:8000/isoviz/display.html` yourself and paste a move history (the list returned by `Board.play()`):

  ```powershell
  uv run python -m http.server 8000
  ```

## Project structure
```
game_agent.py        Minimax / alpha-beta agents and the custom heuristics
sample_players.py    Baseline players and heuristics, plus a demo game when run directly
tournament.py        Round-robin tournament against the baseline agents
isolation/           Board class: rules, legal moves, play loop (Udacity starter code)
isoviz/              Static replay viewer (chessboard.js, jQuery, JSON3)
tests/               pytest suite
viz.gif              Example game animation
```

## Development
```powershell
uv run pytest                                  # tests
uv run ruff check . ; uv run ruff format --check .   # lint and format check
uv run ruff format .                           # apply formatting
```

The tests cover:
- Board rules: knight moves, blocked squares, win/loss/utility, full games.
- The sample heuristics and players.
- The tournament round bookkeeping.
- The agents:
  - Minimax and alpha-beta find the optimal move on a Udacity grader case that the first minimax version failed.
  - Alpha-beta matches the minimax value at depths 1-3.
  - Both raise `SearchTimeout` when the timer runs out.
  - Iterative deepening searches increasing depths.
  - A legal move is returned in lost positions and on immediate timeout.

CI (`.github/workflows/ci.yml`) runs `uv sync --locked`, ruff and pytest on pushes and pull requests to `main`.

## Notes
- **What was broken when revived (2026):** the code still ran on Python 3, but:
  - `Board.utility`'s docstring caused a `SyntaxWarning` (invalid escape sequence) on Python 3.12+.
  - `minimax()`, `alphabeta()` and `get_move()` returned `(-1, -1)` in lost positions or when time ran out during the first search depth. The agent then forfeited the game even though it still had legal moves. They now fall back to the first legal move.
  - The only test was Udacity's template, which made no assertions.
- **Removed:** the Udacity Project Assistant submission config (`.udacity-pa/`, the `udacity submit` CLI no longer works), the unimplemented optional PvP stub `competition_agent.py`, and an old grader report JSON. The grader's failing board position became a regression test.
- **Timeouts:** the tournament measures wall-clock time. On a busy machine the OS can pause the process for 20 ms or more, longer than the agents' 10 ms safety margin (`TIMER_THRESHOLD`). Some games are then lost on "timeout". The tests don't depend on timing.
- The original assignment asked for `heuristic_analysis.pdf` and `research_review.pdf` reports. They were never written and are not in this repo.
- **License:** MIT (see `LICENSE`). The starter code (`isolation/`, `sample_players.py`, `tournament.py`, the agent templates and docstrings) is from [udacity/AIND-Isolation](https://github.com/udacity/AIND-Isolation), MIT-licensed, Copyright (c) 2017 Udacity, Inc. Its notice is kept in `LICENSE`. `isoviz/` bundles chessboard.js (MIT, Chris Oakman, see `isoviz/LICENSE.txt`), jQuery 1.10.1 and JSON3, each with its license header.
- The default branch is `main` (renamed from `master` in 2026).
