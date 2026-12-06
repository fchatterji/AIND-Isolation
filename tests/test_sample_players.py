import pytest

from isolation import Board
from sample_players import (
    GreedyPlayer,
    RandomPlayer,
    center_score,
    improved_score,
    null_score,
    open_move_score,
)
from tests.helpers import never_times_out


@pytest.fixture
def opened(board):
    board.apply_move((0, 0))  # p1 in the corner: 2 moves
    board.apply_move((3, 3))  # p2 in the centre: 8 moves
    return board


def test_open_and_improved_scores(opened, players):
    p1, p2 = players
    assert open_move_score(opened, p1) == 2.0
    assert open_move_score(opened, p2) == 8.0
    assert improved_score(opened, p1) == -6.0
    assert improved_score(opened, p2) == 6.0


def test_center_score(opened, players):
    p1, p2 = players
    assert center_score(opened, p1) == 3.5**2 + 3.5**2
    assert center_score(opened, p2) == 0.5**2 + 0.5**2


def test_null_score_mid_game(opened, players):
    assert null_score(opened, players[0]) == 0.0


@pytest.mark.parametrize("score_fn", [null_score, open_move_score, improved_score, center_score])
def test_scores_are_infinite_at_game_end(score_fn, players):
    p1, p2 = players
    board = Board(p1, p2, width=3, height=3)
    board.apply_move((1, 1))
    board.apply_move((0, 0))
    assert score_fn(board, p1) == float("-inf")
    assert score_fn(board, p2) == float("inf")


def test_greedy_player_maximizes_score():
    greedy = GreedyPlayer(score_fn=open_move_score)
    board = Board(greedy, RandomPlayer())
    board.apply_move((0, 0))
    board.apply_move((6, 6))
    move = greedy.get_move(board, never_times_out)
    best = max(open_move_score(board.forecast_move(m), greedy) for m in board.get_legal_moves())
    assert open_move_score(board.forecast_move(move), greedy) == best


def test_random_player_returns_legal_move():
    player = RandomPlayer()
    board = Board(player, RandomPlayer())
    assert player.get_move(board, never_times_out) in board.get_legal_moves()
