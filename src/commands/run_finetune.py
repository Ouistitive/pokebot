

import random

from poke_env import Player

from players.heuristic.fine_tuning.config import GeneticAlgorithmConfig
from players.heuristic.fine_tuning.score_fine_tune import fine_tune_scores


async def run_finetune():
    N_BATTLE = GeneticAlgorithmConfig.n_battle
    BATTLE_FORMAT = "gen9randombattle"
    MAX_CONCURRENT_BATTLE = GeneticAlgorithmConfig.max_concurrent_battle
    SEED = 12345
    random.seed(SEED)
    Player.DEFAULT_CHOICE_CHANCE = 0

    await fine_tune_scores(
        N_BATTLE, 
        BATTLE_FORMAT, 
        MAX_CONCURRENT_BATTLE
    )
