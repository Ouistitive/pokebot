

import asyncio
import random

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from src.config.showdown_server import close_showdown_server, run_showdown_server
from src.players.heuristic.fine_tuning.evaluate import evaluate
from src.players.heuristic.heuristic import HeuristicPlayer
from src.players.heuristic.think.configs.scores_config import ScoresConfig


async def fine_tune_scores(player: Player, N_BATTLE: int, BATTLE_FORMAT: str, MAX_CONCURRENT_BATTLE: int):
    opponent_players: list[Player] = [
        RandomPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        MaxBasePowerPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        SimpleHeuristicsPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE)
    ]
   
    await evaluate(player, opponent_players, N_BATTLE, BATTLE_FORMAT)

async def main():
    N_BATTLE = 200
    BATTLE_FORMAT = "gen9randombattle"
    MAX_CONCURRENT_BATTLE = 15
    SEED = 12345
    random.seed(SEED)
    Player.DEFAULT_CHOICE_CHANCE = 0
    score_config = ScoresConfig()
    score_config.set_default_config()
    
    process = run_showdown_server()
        
    await fine_tune_scores(
        HeuristicPlayer(score_config, battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        N_BATTLE, 
        BATTLE_FORMAT, 
        MAX_CONCURRENT_BATTLE
    )
    
    close_showdown_server(process)


if __name__ == "__main__":
    asyncio.run(main())