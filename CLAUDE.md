# AIND Isolation

Udacity AI Nanodegree project (2018): adversarial search agents (minimax, alpha-beta, iterative deepening) for knight-move Isolation. Pure Python 3.12, no runtime dependencies; uv, pytest, ruff.

## Commands
- Install: `uv sync`
- Run demo game: `uv run python sample_players.py`
- Tournament (several minutes): `uv run python tournament.py`
- Replay viewer: `uv run python -m http.server 8000`, then the user opens `http://localhost:8000/isoviz/display.html`. Never open a browser yourself.
- Test: `uv run pytest`
- Lint / format: `uv run ruff check .` and `uv run ruff format --check .` (apply with `uv run ruff format .`)

## Architecture
- `isolation/isolation.py`: `Board`. State is a flat list `_board_state` of `width*height` cells, indexed column-major (`row + col * height`), plus 3 trailing entries: initiative, player 2 location, player 1 location. `get_legal_moves()` returns knight moves in shuffled order. `forecast_move()` returns a copy. `play(time_limit)` runs the game loop and passes each player a `time_left()` callable in milliseconds. It returns `(winner, history, outcome)`, where outcome is `"timeout"`, `"forfeit"` or `"illegal move"`. `"illegal move"` is the normal ending: the loser had no legal moves.
- `game_agent.py`: `IsolationPlayer` base, `MinimaxPlayer` (`minimax` plus `min_value`/`max_value`) and `AlphaBetaPlayer` (`alphabeta` plus `min_value`/`max_value`, with iterative deepening in `get_move`). Every search node checks `self.time_left() < self.TIMER_THRESHOLD` and raises `SearchTimeout`. `get_move` catches it and returns the last completed result. Leaves are scored with `self.score(game, self)`.
- `sample_players.py`: baseline heuristics and players. `tournament.py`: round-robin evaluation of the `custom_score*` heuristics.
- `isoviz/`: static chessboard.js replay page (third-party, vendored as in the original).

## Conventions
- Keep the Udacity interfaces: function signatures in `game_agent.py`, `Board` and the heuristics must stay compatible (`score_fn(game, player) -> float`, `get_move(game, time_left) -> (row, col)`, `(-1, -1)` when there are no legal moves).
- Search helpers must check the timer at the top of each call.
- Tests must not depend on wall-clock timing. Use a fake `time_left` (see `tests/helpers.py`, and the call-counting budget in `tests/test_game_agent.py`). Legal-move order is random, so assert on sets or values, not on order.
- ruff (line length 100) with rules E, F, W, I, B, UP. Keep formatting changes in separate commits.

## Rules
- Keep the algorithms and the project's purpose. Don't rewrite the search or change the game rules.
- Leave `isoviz/` third-party files as they are. Keep the Udacity and chessboard.js license notices.
- Public repo: no secrets or personal data.
- Default branch is `master`. Commit on it and push. Never force-push.
