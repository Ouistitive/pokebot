
from poke_env import SimpleHeuristicsPlayer

from players.heuristic.heuristic import HeuristicPlayer
from players.heuristic.think.configs.scores_config import read_scores_config_file


async def run_play():
    score_config = read_scores_config_file()
    
    a = HeuristicPlayer(score_config, battle_format="gen9randombattle", max_concurrent_battles=10)
    b = SimpleHeuristicsPlayer(battle_format="gen9randombattle", max_concurrent_battles=10)
    await a.battle_against(b, n_battles=1)
    print(f"Player `a` won {a.n_won_battles}/1")

    await a.ps_client.stop_listening()
    await b.ps_client.stop_listening()