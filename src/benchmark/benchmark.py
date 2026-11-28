

import asyncio
import csv
from datetime import datetime
from pathlib import Path
import random
import sys
import time


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from config.showdown_server import close_showdown_server, run_showdown_server
from players.heuristic.heuristic import HeuristicPlayer
from players.heuristic.think.configs.scores_config import ScoresConfig

from dataclasses import asdict

class EvalResult:
    timestamp: str
    agent_name: str
    opponent_name: str
    battle_format: str
    n_battles: int
    n_won: int
    win_rate_percent: float
    total_time_sec: float
    time_per_battle_sec: float
    config_hash: str = ""
    seed: int = 0


async def evaluate(evaluated_player: Player, opponent_players: list[Player], N_BATTLE: int, BATTLE_FORMAT: str) -> list[EvalResult]:
    results: list[EvalResult] = []
    
    for opponent in opponent_players:
        won_snapshot = evaluated_player.n_won_battles
        start_time = time.time()
        
        await evaluated_player.battle_against(opponent, n_battles=N_BATTLE)
        
        elapsed_time = time.time() - start_time
        n_won = evaluated_player.n_won_battles - won_snapshot
        win_rate = (n_won / N_BATTLE) * 100
        
        agent_name = evaluated_player.__class__.__name__
        opponent_name = opponent.__class__.__name__
        
        print(f"[{agent_name} vs {opponent_name}] Gagné: {n_won}/{N_BATTLE} ({win_rate}%) en {elapsed_time:.2f}s")
        
        results.append(EvalResult(
            timestamp=datetime.now().strftime("%Y-%m-%S %H:%M:%S"),
            agent_name=evaluated_player.__class__.__name__,
            opponent_name=opponent.__class__.__name__,
            battle_format=BATTLE_FORMAT,
            n_battles=N_BATTLE,
            n_won=n_won,
            win_rate_percent=round(win_rate, 2),
            total_time_sec=round(elapsed_time, 2),
            time_per_battle_sec=round(elapsed_time / N_BATTLE, 4),
        ))
    
        await opponent.ps_client.stop_listening()

        
    return results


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