import pytest

import game_agent
from game_agent import AlphaBetaPlayer, MinimaxPlayer, SearchTimeout
from isolation import Board
from sample_players import RandomPlayer, improved_score, open_move_score
from tests.helpers import never_times_out

# 9x9 position from the Udacity Project Assistant test that the first
# minimax implementation failed ("Test functionality of MinimaxPlayer.minimax()",
# improved_score, depth 2). The only optimal move is (6, 1).
PA_BOARD_STATE = [
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0,
    0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1, 0, 0,
    1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 57, 34,
]  # fmt: skip

OPENINGS = [((2, 3), (0, 5)), ((3, 3), (4, 5)), ((0, 0), (6, 6))]


def pa_position(agent_cls):
    agent = agent_cls(search_depth=2, score_fn=improved_score)
    agent.time_left = never_times_out
    board = Board(agent, agent_cls(), width=9, height=9)
    board._board_state = list(PA_BOARD_STATE)
    return agent, board


def opening_position(agent, opponent, moves=OPENINGS[0]):
    board = Board(agent, opponent)
    for move in moves:
        board.apply_move(move)
    return board


def minimax_value(agent, board, move, depth):
    """Exact depth-limited minimax value of `move` for `agent` (no pruning)."""
    reference = MinimaxPlayer(score_fn=lambda game, _player: agent.score(game, agent))
    reference.time_left = never_times_out
    return reference.min_value(board.forecast_move(move), depth - 1)


def test_minimax_finds_optimal_move_from_project_assistant_case():
    agent, board = pa_position(MinimaxPlayer)
    for _ in range(10):  # legal moves are shuffled, the answer must not change
        assert agent.minimax(board, 2) == (6, 1)


def test_alphabeta_finds_optimal_move_from_project_assistant_case():
    agent, board = pa_position(AlphaBetaPlayer)
    for _ in range(10):
        assert agent.alphabeta(board, 2) == (6, 1)


@pytest.mark.parametrize("depth", [1, 2, 3])
@pytest.mark.parametrize("opening", OPENINGS)
def test_alphabeta_matches_minimax_value(depth, opening):
    mm = MinimaxPlayer(search_depth=depth, score_fn=improved_score)
    ab = AlphaBetaPlayer(search_depth=depth, score_fn=improved_score)
    mm.time_left = ab.time_left = never_times_out
    mm_board = opening_position(mm, RandomPlayer(), opening)
    ab_board = opening_position(ab, RandomPlayer(), opening)

    mm_move = mm.minimax(mm_board, depth)
    ab_move = ab.alphabeta(ab_board, depth)

    assert ab_move in ab_board.get_legal_moves()
    assert minimax_value(ab, ab_board, ab_move, depth) == minimax_value(
        mm, mm_board, mm_move, depth
    )


@pytest.mark.parametrize("agent_cls", [MinimaxPlayer, AlphaBetaPlayer])
def test_returns_legal_move_when_every_move_loses(agent_cls):
    agent = agent_cls(search_depth=2, score_fn=lambda game, player: float("-inf"))
    agent.time_left = never_times_out
    board = opening_position(agent, RandomPlayer())
    search = agent.minimax if agent_cls is MinimaxPlayer else agent.alphabeta
    assert search(board, 2) in board.get_legal_moves()


@pytest.mark.parametrize("agent_cls", [MinimaxPlayer, AlphaBetaPlayer])
def test_returns_no_move_when_none_available(agent_cls):
    agent = agent_cls()
    board = Board(agent, RandomPlayer(), width=3, height=3)
    board.apply_move((1, 1))
    board.apply_move((0, 0))
    calls = iter([float("inf")] * 5 + [0.0] * 1000)  # let ID stop after a few depths
    assert agent.get_move(board, lambda: next(calls)) == (-1, -1)


def test_minimax_raises_search_timeout():
    agent = MinimaxPlayer()
    agent.time_left = lambda: agent.TIMER_THRESHOLD - 1
    with pytest.raises(SearchTimeout):
        agent.minimax(opening_position(agent, RandomPlayer()), 3)


def test_alphabeta_raises_search_timeout():
    agent = AlphaBetaPlayer()
    agent.time_left = lambda: agent.TIMER_THRESHOLD - 1
    with pytest.raises(SearchTimeout):
        agent.alphabeta(opening_position(agent, RandomPlayer()), 3)


@pytest.mark.parametrize("agent_cls", [MinimaxPlayer, AlphaBetaPlayer])
def test_get_move_falls_back_to_legal_move_on_immediate_timeout(agent_cls):
    agent = agent_cls()
    board = opening_position(agent, RandomPlayer())
    assert agent.get_move(board, lambda: 0) in board.get_legal_moves()


def test_iterative_deepening_searches_increasing_depths():
    class RecordingAlphaBeta(AlphaBetaPlayer):
        def __init__(self):
            super().__init__(score_fn=open_move_score)
            self.depths = []

        def alphabeta(self, game, depth, alpha=float("-inf"), beta=float("inf")):
            self.depths.append(depth)
            if depth > 4:
                raise SearchTimeout()
            return super().alphabeta(game, depth, alpha, beta)

    agent = RecordingAlphaBeta()
    board = opening_position(agent, RandomPlayer())
    move = agent.get_move(board, never_times_out)
    assert agent.depths == [1, 2, 3, 4, 5]
    assert move in board.get_legal_moves()


def test_alphabeta_player_plays_full_game_with_legal_moves():
    # time_left() counts down per call instead of using the wall clock, so
    # iterative deepening is cut off deterministically, even on a busy machine.
    agent, opponent = AlphaBetaPlayer(score_fn=improved_score), RandomPlayer()
    board = opening_position(agent, opponent)
    while legal_moves := board.get_legal_moves():
        if board.active_player is agent:
            budget = iter(range(2000, -1, -1))
            move = agent.get_move(board.copy(), lambda budget=budget: next(budget, -1))
        else:
            move = opponent.get_move(board, never_times_out)
        assert move in legal_moves
        board.apply_move(move)
    assert board.is_winner(agent) or board.is_winner(opponent)


@pytest.mark.parametrize(
    "score_fn", [game_agent.custom_score, game_agent.custom_score_2, game_agent.custom_score_3]
)
def test_custom_scores_return_float(score_fn):
    agent = AlphaBetaPlayer()
    board = opening_position(agent, RandomPlayer())
    score = score_fn(board, agent)
    assert isinstance(score, float)
    assert score == len(board.get_legal_moves(agent))
