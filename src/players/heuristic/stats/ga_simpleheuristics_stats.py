import json
import re
from pathlib import Path

import numpy as np

from players.heuristic.stats.plotter import (
    generation_stats,
    plot_best_genomes,
    plot_generations,
    plot_genome_evolution,
    plot_population_progress,
)


def resume_generations(generations: list[list[float]]):
    for idx, gen in enumerate(generations, start=1):
        arr = np.asarray(gen, dtype=float)
        stats = generation_stats(gen)
        bas_10 = np.mean(arr < 10.0) * 100
        print(
            f"Generation {idx:02d} | min={stats['min']:5.1f}% | Q25={stats['Q25']:5.1f}% | "
            f"med={stats['median']:5.1f}% | Q75={stats['Q75']:5.1f}% | P90={stats['P90']:5.1f}% | "
            f"max={stats['max']:5.1f}% | <10%={bas_10:4.1f}%"
        )


def read_history(file_path: Path) -> list[dict]:
    with open(file_path) as file:
        return [json.loads(line) for line in file if line.strip()]


def read_against_shplayer(file_path: Path) -> list[list[float]]:
    generations: list[list[float]] = []

    with open(file_path) as file:
        content = file.read()
        blocks = re.split(r"\s*--\s*GENERATION\s+\d+\s*--\s*\n?", content)
        i = 0

        for block in blocks:
            generations.append([])
            block = block.split("\n")

            for line in block:
                match = re.search(r"\((\d+(?:\.\d+)?)%\)", line)
                percentage = float(match.group(1)) if match else None

                if percentage is not None:
                    generations[i].append(percentage)

            i += 1

    # Remove first list (it is empty) and remove last one (not complete)
    return generations[1:]


def stats_against_simple_heuristics_player(file_path: Path):
    generations = read_against_shplayer(file_path)
    sorted_gens = [sorted(gen, reverse=True) for gen in generations]

    resume_generations(sorted_gens)
    plot_generations(sorted_gens, file_path.with_suffix(".png"))

    history_path = file_path.with_name("history.jsonl")

    history = read_history(history_path)
    plot_population_progress(history, history_path.with_name("population_progress.png"))
    plot_genome_evolution(history, history_path.with_name("genome_evolution.png"))
    plot_best_genomes(
        history,
        history_path.with_suffix(".png"),
        displayed_generations=[
            0,
            len(history) - 4,
            len(history) - 3,
            len(history) - 2,
            len(history) - 1,
        ],
    )
