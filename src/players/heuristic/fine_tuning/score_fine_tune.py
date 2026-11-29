

import asyncio
import random

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from players.heuristic.fine_tuning.genome import Genome, generate_base_genomes, generate_next_generation
from src.config.showdown_server import close_showdown_server, run_showdown_server
from src.players.heuristic.fine_tuning.evaluate import EvaluationResult, evaluate
from src.players.heuristic.heuristic import HeuristicPlayer
from src.players.heuristic.think.configs.scores_config import ScoresConfig, rebuild_config


def calculate_winrate(results: list[EvaluationResult]) -> float:
    total = 0.0
    divide = 1.0
    for r in results:
        add = r.win_rate_percent
        divide += 1.0
        if r.agent_name == SimpleHeuristicsPlayer.__class__.__name__:
            add *= 2.0
            divide += 1.0
        total += add
    return total / divide


async def fine_tune_scores(N_BATTLE: int, BATTLE_FORMAT: str, MAX_CONCURRENT_BATTLE: int):
    opponent_players: list[Player] = [
        RandomPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        MaxBasePowerPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        SimpleHeuristicsPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE)
    ]

    score_config = ScoresConfig()
    score_config.set_default_config()

    genomes = generate_base_genomes()
    best_winrate_each_generation: list[float] = []

    for i in range(100):
        win_rates = []
        print(f"-- GENERATION {i} --")

        for genome in genomes:
            score_config = rebuild_config(genome)
            player = HeuristicPlayer(score_config, battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE)

            results = await evaluate(player, opponent_players, N_BATTLE, BATTLE_FORMAT)
            await player.ps_client.stop_listening()

            win_rates.append((genome, calculate_winrate(results)))

        win_rates.sort(key=lambda item: item[1], reverse=True)
        ranked_winrate: list[float] = [winrate for _, winrate in win_rates]
        ranked_genomes: list[Genome] = [genome for genome, _ in win_rates]
        best_winrate_each_generation.append(ranked_winrate[0])
        
        print("ranked_winrate", ranked_winrate)
        print("best_winrate_each_generation", best_winrate_each_generation)
        genomes = generate_next_generation(ranked_genomes)


    for opponent in opponent_players:
        await opponent.ps_client.stop_listening()


async def main():
    N_BATTLE = 200
    BATTLE_FORMAT = "gen9randombattle"
    MAX_CONCURRENT_BATTLE = 30
    SEED = 12345
    random.seed(SEED)
    Player.DEFAULT_CHOICE_CHANCE = 0
    
    process = run_showdown_server()
        
    await fine_tune_scores(
        N_BATTLE, 
        BATTLE_FORMAT, 
        MAX_CONCURRENT_BATTLE
    )
    
    close_showdown_server(process)


if __name__ == "__main__":
    asyncio.run(main())