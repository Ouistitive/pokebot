

import csv
from pathlib import Path

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer


from players.heuristic.fine_tuning.evaluate import evaluate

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
