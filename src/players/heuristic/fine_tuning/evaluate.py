
import asyncio
from dataclasses import dataclass
from datetime import datetime
import time

from poke_env import Player


@dataclass
class EvaluationResult:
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


async def evaluate(evaluated_player: Player, opponent_players: list[Player], N_BATTLE: int, BATTLE_FORMAT: str) -> list[EvaluationResult]:
    results: list[EvaluationResult] = []
    
    for opponent in opponent_players:
        won_snapshot = evaluated_player.n_won_battles
        start_time = time.time()
        
        try:
            await asyncio.wait_for(
                evaluated_player.battle_against(opponent, n_battles=N_BATTLE),
                timeout=180.0,
            )
            
        except asyncio.TimeoutError:
            print(f"[{evaluated_player.__class__.__name__} vs {opponent.__class__.__name__}] Timeout après 180s, reset des combats")
            evaluated_player.reset_battles()
            opponent.reset_battles()
        
        elapsed_time = time.time() - start_time
        n_won = evaluated_player.n_won_battles - won_snapshot
        win_rate = (n_won / N_BATTLE) * 100
        
        agent_name = evaluated_player.__class__.__name__
        opponent_name = opponent.__class__.__name__
        
        print(f"[{agent_name} vs {opponent_name}] Won: {n_won}/{N_BATTLE} ({win_rate}%) in {elapsed_time:.2f}s")
        
        results.append(EvaluationResult(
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
    
    return results