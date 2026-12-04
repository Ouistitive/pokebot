
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STAT_NAMES = ("min", "Q25", "median", "Q75", "P90", "max")


def generation_stats(gen: list[float]) -> dict[str, float]:
    arr = np.asarray(gen, dtype=float)
    q25, med, q75, p90 = np.percentile(arr, [25, 50, 75, 90])
    return {
        "min": arr.min(),
        "Q25": q25,
        "median": med,
        "Q75": q75,
        "P90": p90,
        "max": arr.max(),
    }


def plot_generations(generations: list[list[float]], output_path: Path):
    stats = [generation_stats(gen) for gen in generations]
    x = np.arange(0, len(stats))

    fig, ax = plt.subplots(figsize=(10, 6))
    for name in STAT_NAMES:
        y = [generation_stat[name] for generation_stat in stats]
        ax.plot(x, y, marker="o", label=name)

    ax.set_xlabel("Generation")
    ax.set_ylabel("Winrate")
    ax.set_title("Winrate against SimpleHeuristicsPlayer")
    ax.set_xticks(x)
    ax.grid(True, alpha=0.3)
    ax.legend(title="Statistic")
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Saved plot to {output_path}")


def plot_best_genomes(generations: list[dict], output_path: Path, displayed_generations: list[int]=[]):
    genomes = []
    for generation in generations:
        if generation["generation"] in displayed_generations:
            best_genomes = {
                name: value
                for group in generation["best_genome_dict"].values()
                for name, value in group.items()
            }
            best_genomes["generation"] = generation["generation"]
            genomes.append(best_genomes)
    
    score_names = sorted({name for genome in genomes for name in genome})
    x = np.arange(len(score_names))

    fig, ax = plt.subplots(figsize=(18, 8))
    for genome in genomes:
        is_gen_0 = genome["generation"] == 0
        y = [genome.get(name, np.nan) for name in score_names]
        ax.plot(
            x,
            y,
            linewidth=2.0 if is_gen_0 else 1.0,
            alpha=1.0 if is_gen_0 else 0.8,
            zorder=5 if is_gen_0 else 2,
            label=f"gen {genome['generation']}",
        )

    ax.set_xlabel("Score")
    ax.set_ylabel("Value")
    ax.set_title("Best genome score")
    ax.set_xticks(x)
    ax.set_xticklabels(score_names, rotation=90, fontsize=6)
    ax.grid(True, alpha=0.3)
    ax.legend(title="Generation", fontsize=8, ncol=2, bbox_to_anchor=(1.01, 1))
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
