

import asyncio
from pathlib import Path
import random

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from players.heuristic.fine_tuning.config import GeneticAlgorithmConfig
from players.heuristic.fine_tuning.genome import Genome, generate_base_genomes, generate_next_generation
from players.heuristic.fine_tuning.save import save_generation_history
from src.config.showdown_server import close_showdown_server, run_showdown_server
from src.players.heuristic.fine_tuning.evaluate import EvaluationResult, evaluate
from src.players.heuristic.heuristic import HeuristicPlayer
from src.players.heuristic.think.configs.scores_config import rebuild_config


def calculate_winrate(results: list[EvaluationResult]) -> float:
    OPPONENT_WEIGHTS: dict[str, int] = {
        RandomPlayer.__name__: 1,
        MaxBasePowerPlayer.__name__: 1,
        SimpleHeuristicsPlayer.__name__: 2,
    }
    
    weights = [OPPONENT_WEIGHTS.get(result.opponent_name, 1.0) for result in results]
    return sum(result.win_rate_percent * weight for result, weight in zip(results, weights)) / sum(weights)


async def fine_tune_scores(N_BATTLE: int, BATTLE_FORMAT: str, MAX_CONCURRENT_BATTLE: int):
    opponent_players: list[Player] = [
        RandomPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        MaxBasePowerPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        SimpleHeuristicsPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE)
    ]

    genomes = generate_base_genomes()
    best_winrate_each_generation: list[float] = []

    try:
        for i in range(GeneticAlgorithmConfig.max_generations):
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
            
            save_generation_history(
                output_dir=Path("out/runs/ga_gen9randombattle"),
                generation=i,
                ranked_winrate=ranked_winrate,
                ranked_genomes=ranked_genomes,
                best_winrate_history=best_winrate_each_generation,
            )
            
            print("ranked_winrate", ranked_winrate)
            print("best_winrate_each_generation", best_winrate_each_generation)
            genomes = generate_next_generation(ranked_genomes)
    finally:
        for opponent in opponent_players:
            await opponent.ps_client.stop_listening()


async def main():
    N_BATTLE = GeneticAlgorithmConfig.n_battle
    BATTLE_FORMAT = "gen9randombattle"
    MAX_CONCURRENT_BATTLE = GeneticAlgorithmConfig.max_concurrent_battle
    SEED = 12345
    random.seed(SEED)
    Player.DEFAULT_CHOICE_CHANCE = 0
    
    process = run_showdown_server()
        
    try:
        await fine_tune_scores(
            N_BATTLE, 
            BATTLE_FORMAT, 
            MAX_CONCURRENT_BATTLE
        )
    finally:
        close_showdown_server(process)


if __name__ == "__main__":
    asyncio.run(main())