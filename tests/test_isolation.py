from isolation import Board
from sample_players import GreedyPlayer, RandomPlayer


def test_first_move_can_be_any_blank_square(board):
    assert len(board.get_legal_moves()) == 7 * 7
    assert board.get_player_location(board.active_player) is Board.NOT_MOVED


def test_apply_move_places_player_and_switches_turn(board, players):
    p1, p2 = players
    board.apply_move((2, 3))
    assert board.get_player_location(p1) == (2, 3)
    assert board.active_player is p2
    assert board.inactive_player is p1
    assert board.move_count == 1


def test_knight_moves_from_corner(board, players):
    p1, _ = players
    board.apply_move((0, 0))
    board.apply_move((6, 6))
    assert sorted(board.get_legal_moves(p1)) == [(1, 2), (2, 1)]


def test_visited_squares_are_blocked(board, players):
    p1, _ = players
    board.apply_move((0, 0))
    board.apply_move((2, 1))  # p2 sits on one of p1's knight targets
    assert board.get_legal_moves(p1) == [(1, 2)]
    board.apply_move((1, 2))
    assert not board.move_is_legal((0, 0))
    assert (0, 0) not in board.get_blank_spaces()


def test_forecast_move_does_not_mutate_board(board):
    board.apply_move((2, 3))
    board.apply_move((0, 5))
    before = board.to_string()
    new_board = board.forecast_move((1, 1))
    assert board.to_string() == before
    assert new_board.to_string() != before
    assert new_board.move_count == board.move_count + 1


def test_get_opponent(board, players):
    p1, p2 = players
    assert board.get_opponent(p1) is p2
    assert board.get_opponent(p2) is p1


def test_winner_loser_and_utility_when_trapped(players):
    p1, p2 = players
    board = Board(p1, p2, width=3, height=3)
    board.apply_move((1, 1))  # the centre of a 3x3 board has no knight moves
    board.apply_move((0, 0))
    assert board.is_loser(p1)
    assert board.is_winner(p2)
    assert board.utility(p1) == float("-inf")
    assert board.utility(p2) == float("inf")


def test_utility_is_zero_mid_game(board, players):
    board.apply_move((2, 3))
    board.apply_move((0, 5))
    assert board.utility(players[0]) == 0.0


def test_play_full_game_records_history():
    p1, p2 = RandomPlayer(), GreedyPlayer()
    board = Board(p1, p2)
    winner, history, outcome = board.play(time_limit=10_000)
    assert winner in (p1, p2)
    assert outcome == "illegal move"  # the loser ran out of legal moves
    assert len(history) == board.move_count
    assert board.is_winner(winner)
