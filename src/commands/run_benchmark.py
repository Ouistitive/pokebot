import random

from poke_env import Player

from benchmark.benchmark import benchmark_agent
from players.heuristic.heuristic import HeuristicPlayer
from players.heuristic.think.configs.scores_config import default_scores_config


async def run_benchmark():
    N_REPETITIONS = 40
    N_BATTLE = 50
    BATTLE_FORMAT = "gen9randombattle"
    MAX_CONCURRENT_BATTLE = 15
    SEED = 12345
    random.seed(SEED)
    Player.DEFAULT_CHOICE_CHANCE = 0
    score_config = default_scores_config()

    await benchmark_agent(
        HeuristicPlayer(
            score_config,
            battle_format=BATTLE_FORMAT,
            max_concurrent_battles=MAX_CONCURRENT_BATTLE,
        ),
        N_REPETITIONS,
        N_BATTLE,
        BATTLE_FORMAT,
        MAX_CONCURRENT_BATTLE,
    )
