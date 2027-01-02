import asyncio
import time
from dataclasses import dataclass
from datetime import datetime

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


async def _abort_unfinished(players, logger_fn=print) -> bool:
    """Forfait les combats en cours, retourne True si tout est propre."""
    for p in players:
        for tag, b in list(p.battles.items()):
            if not b.finished:
                logger_fn(
                    f"STUCK {p.__class__.__name__} {tag} turn={b.turn} "
                    f"won={b.won} lost={b.lost} "
                    f"active={b.active_pokemon} opp={b.opponent_active_pokemon} "
                    f"moves={b.available_moves} switches={b.available_switches} "
                    f"force_switch={b.force_switch}"
                )
                try:
                    await p.ps_client.send_message("/forfeit", room=tag)
                except Exception as exc:
                    logger_fn(f"forfeit failed {tag}: {exc!r}")

    # laisse le temps aux messages de fin d'arriver
    for _ in range(20):
        if all(b.finished for p in players for b in p.battles.values()):
            break
        await asyncio.sleep(0.5)

    clean = True
    for p in players:
        try:
            p.reset_battles()
        except Exception as exc:
            print(f"Reset failed for {p.__class__.__name__}: {exc!r}")
            clean = False
    return clean


async def evaluate(
    evaluated_player: Player,
    opponent_players: list[Player],
    N_BATTLE: int,
    BATTLE_FORMAT: str,
) -> list[EvaluationResult]:
    results: list[EvaluationResult] = []

    for opponent in opponent_players:
        agent_name = evaluated_player.__class__.__name__
        opponent_name = opponent.__class__.__name__
        won_snapshot = evaluated_player.n_won_battles
        finished_snapshot = evaluated_player.n_finished_battles
        start_time = time.time()

        try:
            await asyncio.wait_for(
                evaluated_player.battle_against(opponent, n_battles=N_BATTLE),
                timeout=90.0,
            )
            n_won = evaluated_player.n_won_battles - won_snapshot
            n_finished = N_BATTLE

        except TimeoutError:
            print(f"[{agent_name} vs {opponent_name}] Timeout")
            n_won = evaluated_player.n_won_battles - won_snapshot
            n_finished = evaluated_player.n_finished_battles - finished_snapshot

            clean = await _abort_unfinished((evaluated_player, opponent))
            if not clean:
                raise RuntimeError(
                    "Players left in a dirty state after timeout, recreate them"
                )

        elapsed_time = time.time() - start_time
        denom = max(1, n_finished)
        win_rate = (n_won / denom) * 100

        print(
            f"[{agent_name} vs {opponent_name}] Won: {n_won}/{denom} ({win_rate:.2f}%) in {elapsed_time:.2f}s"
        )

        results.append(
            EvaluationResult(
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                agent_name=agent_name,
                opponent_name=opponent_name,
                battle_format=BATTLE_FORMAT,
                n_battles=denom,
                n_won=n_won,
                win_rate_percent=round(win_rate, 2),
                total_time_sec=round(elapsed_time, 2),
                time_per_battle_sec=round(elapsed_time / denom, 4),
            )
        )

    return results
