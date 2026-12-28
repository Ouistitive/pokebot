import csv
from datetime import datetime
from pathlib import Path

from poke_env import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer

from benchmark.evaluation_statistics import (
    calculate_mean_confidence_intervals,
    calculate_unbiased_sample_mean,
    calculate_unbiased_sample_variance,
    calculate_variance_confidence_intervals,
)
from players.heuristic.fine_tuning.evaluate import EvaluationResult, evaluate

CSV_FIELDS = [
    "timestamp",
    "agent_name",
    "opponent_name",
    "battle_format",
    "n_repetitions",
    "n_battles",
    "mean_win_rate_percent",
    "mean_ic",
    "total_time_sec",
    "time_per_battle_sec",
]


async def benchmark_agent(
    evaluated_player: Player,
    N_REPETITIONS: int,
    N_BATTLE: int,
    BATTLE_FORMAT: str,
    MAX_CONCURRENT_BATTLE: int,
):
    opponent_players: list[Player] = [
        RandomPlayer(
            battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE
        ),
        MaxBasePowerPlayer(
            battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE
        ),
        SimpleHeuristicsPlayer(
            battle_format=BATTLE_FORMAT, max_concurrent_battles=MAX_CONCURRENT_BATTLE
        ),
    ]

    csv_file = Path("results/benchmark.csv")
    file_exists = csv_file.exists()

    winrates: dict[str, list[float]] = {
        opponent.__class__.__name__: [] for opponent in opponent_players
    }
    total_times: dict[str, list[float]] = {
        opponent.__class__.__name__: [] for opponent in opponent_players
    }
    time_per_battles: dict[str, list[float]] = {
        opponent.__class__.__name__: [] for opponent in opponent_players
    }

    for _ in range(N_REPETITIONS):
        results = await evaluate(
            evaluated_player, opponent_players, N_BATTLE, BATTLE_FORMAT
        )
        _append_metrics_from_results(winrates, total_times, time_per_battles, results)

    with csv_file.open(mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)

        if not file_exists:
            writer.writeheader()
        else:
            writer.writerow({})

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        agent_name = evaluated_player.__class__.__name__

        for opponent_player in opponent_players:
            opponent_name = opponent_player.__class__.__name__
            winrates_against_opponent = winrates[opponent_name]
            mean = calculate_unbiased_sample_mean(winrates_against_opponent)
            variance = calculate_unbiased_sample_variance(winrates_against_opponent)
            mean_confidence_intervals = calculate_mean_confidence_intervals(
                winrates_against_opponent
            )
            variance_confidence_intervals = calculate_variance_confidence_intervals(
                winrates_against_opponent
            )

            print(f"[{agent_name} vs {opponent_name}]")
            print(f"Moyenne:  {mean} | IC de la moyenne: {mean_confidence_intervals}")
            print(
                f"Variance: {variance} | IC de la variance: {variance_confidence_intervals}"
            )

            writer.writerow(
                {
                    "timestamp": timestamp,
                    "agent_name": agent_name,
                    "opponent_name": opponent_name,
                    "battle_format": BATTLE_FORMAT,
                    "n_repetitions": N_REPETITIONS,
                    "n_battles": N_BATTLE,
                    "mean_win_rate_percent": round(mean, 2),
                    "mean_ic": f"[{mean_confidence_intervals[0]}, {mean_confidence_intervals[1]}]",
                    "total_time_sec": round(
                        calculate_unbiased_sample_mean(total_times[opponent_name]), 2
                    ),
                    "time_per_battle_sec": round(
                        calculate_unbiased_sample_mean(time_per_battles[opponent_name]),
                        4,
                    ),
                }
            )

            await opponent_player.ps_client.stop_listening()


def _append_metrics_from_results(
    winrates: dict[str, list[float]],
    total_times: dict[str, list[float]],
    time_per_battles: dict[str, list[float]],
    results: list[EvaluationResult],
):
    for result in results:
        winrates[result.opponent_name].append(result.win_rate_percent)
        total_times[result.opponent_name].append(result.total_time_sec)
        time_per_battles[result.opponent_name].append(result.time_per_battle_sec)

