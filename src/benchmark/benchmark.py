

import asyncio
import csv
from pathlib import Path
import random

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from src.config.showdown_server import close_showdown_server, run_showdown_server

from src.players.heuristic.fine_tuning.evaluate import evaluate
from src.players.heuristic.heuristic import HeuristicPlayer
from src.players.heuristic.think.configs.scores_config import ScoresConfig

from dataclasses import asdict


async def benchmark_agent(player: Player, N_BATTLE: int, BATTLE_FORMAT: str, MAX_CONCURRENT_BATTLE: int):
    opponent_players: list[Player] = [
        RandomPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        MaxBasePowerPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        SimpleHeuristicsPlayer(battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE)
    ]
    
    csv_file = "results/benchmark.csv"
    file_exists = Path(csv_file).exists()
    
    with open(csv_file, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        CSV_FIELDS = [
                "timestamp", "agent_name", "opponent_name", "battle_format", 
                "n_battles", "n_won", "win_rate_percent", "total_time_sec", 
                "time_per_battle_sec"
            ]

        if not file_exists:
            writer.writerow(CSV_FIELDS)
        else:
            writer.writerow([])
            
        results = await evaluate(player, opponent_players, N_BATTLE, BATTLE_FORMAT)

        for opponent in opponent_players:
            await opponent.ps_client.stop_listening()
            
        csv_file = "results/benchmark.csv"
        file_exists = Path(csv_file).exists()
        
        with open(csv_file, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(CSV_FIELDS)
            for result in results:
                row = asdict(result)
                writer.writerow([row[field] for field in CSV_FIELDS])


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
        
    await benchmark_agent(
        HeuristicPlayer(score_config, battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE),
        N_BATTLE, 
        BATTLE_FORMAT, 
        MAX_CONCURRENT_BATTLE
    )
    
    close_showdown_server(process)


if __name__ == "__main__":
    asyncio.run(main())