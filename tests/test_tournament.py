import tournament
from sample_players import GreedyPlayer, RandomPlayer


def test_play_round_counts_every_game():
    cpu = tournament.Agent(RandomPlayer(), "Random")
    test_agents = [tournament.Agent(GreedyPlayer(), "Greedy")]
    wins = {cpu.player: 0, test_agents[0].player: 0}

    timeouts, forfeits = tournament.play_round(cpu, test_agents, wins, num_matches=2)

    assert sum(wins.values()) == 2 * 2  # each match is played from both sides
    assert timeouts == 0
    assert forfeits == 0
