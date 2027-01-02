from pathlib import Path

from players.heuristic.stats.ga_simpleheuristics_stats import (
    stats_against_simple_heuristics_player,
)


def run_stats():
    stats_against_simple_heuristics_player(
        Path("src/players/heuristic/data/winrate_against_shplayer.txt")
    )
