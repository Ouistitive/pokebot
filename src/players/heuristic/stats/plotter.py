from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STAT_NAMES = ("min", "Q25", "median", "Q75", "P90", "max")

SECTION_ORDER = (
    "boost_move",
    "hazard_move",
    "heal_move",
    "offensive_move",
    "self_switch_move",
    "status_move",
    "switch",
)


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

    fig, ax = plt.subplots(figsize=(20, 6))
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


def plot_best_genomes(
    generations: list[dict], output_path: Path, displayed_generations: list[int] = []
):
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


def _ranked_values(entry: dict) -> np.ndarray:
    values = np.asarray(entry["ranked_winrate"], dtype=float)
    return np.sort(values)[::-1]


def _best_so_far(values) -> np.ndarray:
    return np.maximum.accumulate(np.asarray(values, dtype=float))


def _flatten_best_genome(entry: dict) -> dict[str, float]:
    genome: dict[str, float] = {}
    sections = entry["best_genome_dict"]
    ordered_sections = [section for section in SECTION_ORDER if section in sections]
    ordered_sections.extend(
        section for section in sections if section not in SECTION_ORDER
    )

    for section in ordered_sections:
        for name, value in sections[section].items():
            genome[f"{section}.{name}"] = value

    return genome


def plot_population_progress(history: list[dict], output_path: Path):
    if not history:
        return

    x = np.arange(len(history))
    generations = [entry["generation"] for entry in history]
    values = [_ranked_values(entry) for entry in history]

    best = np.array([value[0] for value in values])
    median = np.array([np.median(value) for value in values])
    q25 = np.array([np.percentile(value, 25) for value in values])
    q75 = np.array([np.percentile(value, 75) for value in values])
    low = np.array([value.min() for value in values])
    high = np.array([value.max() for value in values])
    cumulative_best = _best_so_far(best)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    ax_distribution, _ = axes[0]
    _, ax_diversity = axes[1]

    parts = ax_distribution.violinplot(
        values, positions=x, widths=0.85, showmedians=True
    )
    for body in parts["bodies"]:
        body.set_alpha(0.55)
    ax_distribution.plot(
        x, cumulative_best, color="tab:red", linewidth=2.5, label="best-so-far"
    )
    ax_distribution.plot(
        x,
        best,
        linestyle="none",
        marker="o",
        markersize=4,
        color="tab:orange",
        label="best of generation",
    )
    ax_distribution.set_title("Population distribution")
    ax_distribution.set_xlabel("Generation")
    ax_distribution.set_ylabel("Weighted winrate (%)")
    ax_distribution.set_xticks(x)
    ax_distribution.set_xticklabels(generations)
    ax_distribution.grid(True, alpha=0.3)
    ax_distribution.legend(fontsize=8)

    ax_diversity.fill_between(
        x, low, high, color="tab:purple", alpha=0.10, label="min-max"
    )
    ax_diversity.fill_between(
        x, q25, q75, color="tab:purple", alpha=0.30, label="Q25-Q75"
    )
    ax_diversity.plot(x, median, color="tab:purple", linewidth=2.0, label="median")
    ax_diversity.set_title("Population diversity")
    ax_diversity.set_xlabel("Generation")
    ax_diversity.set_ylabel("Weighted winrate (%)")
    ax_diversity.set_xticks(x)
    ax_diversity.set_xticklabels(generations)
    ax_diversity.grid(True, alpha=0.3)
    ax_diversity.legend(fontsize=8)

    fig.suptitle(
        "Genetic algorithm population and progress (weighted winrate)", fontsize=14
    )
    fig.tight_layout(rect=(0, 0, 1, 0.97))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Saved plot to {output_path}")


def plot_genome_evolution(history: list[dict], output_path: Path):
    if not history:
        return

    genomes = [_flatten_best_genome(entry) for entry in history]
    keys: list[str] = []
    seen: set[str] = set()
    for genome in genomes:
        for key in genome:
            if key not in seen:
                seen.add(key)
                keys.append(key)

    matrix = np.array(
        [[genome.get(key, np.nan) for genome in genomes] for key in keys], dtype=float
    )
    generations = [entry["generation"] for entry in history]
    x = np.arange(len(history))

    fig = plt.figure(figsize=(14, 12))
    grid = fig.add_gridspec(2, 1, height_ratios=[4.5, 1.3], hspace=0.08)
    ax_heatmap = fig.add_subplot(grid[0])
    ax_drift = fig.add_subplot(grid[1], sharex=ax_heatmap)

    image = ax_heatmap.imshow(
        matrix,
        aspect="auto",
        origin="upper",
        cmap="RdBu_r",
        vmin=-150,
        vmax=150,
        interpolation="nearest",
    )
    ax_heatmap.set_title("Best genome score evolution")
    ax_heatmap.set_yticks(np.arange(len(keys)))
    ax_heatmap.set_yticklabels(keys, fontsize=5)
    ax_heatmap.tick_params(axis="x", labelbottom=False)

    sections = [key.split(".", 1)[0] for key in keys]
    for index in range(1, len(sections)):
        if sections[index] != sections[index - 1]:
            ax_heatmap.axhline(index - 0.5, color="black", linewidth=0.8)

    colorbar = fig.colorbar(image, ax=ax_heatmap, fraction=0.025, pad=0.01)
    colorbar.set_label("Score value")

    drift = np.nanmean(np.abs(matrix[:, 1:] - matrix[:, :-1]), axis=0)
    ax_drift.bar(x[1:], drift, color="tab:gray", alpha=0.75, label="mean |Δ score|")
    ax_drift.axhline(0.0, color="black", linewidth=0.8)
    ax_drift.set_xlabel("Generation")
    ax_drift.set_ylabel("Mean |Δ score|", color="tab:gray")
    ax_drift.tick_params(axis="y", labelcolor="tab:gray")
    ax_drift.set_xticks(x)
    ax_drift.set_xticklabels(generations)
    ax_drift.grid(True, alpha=0.3, axis="y")

    best = np.array([_ranked_values(entry)[0] for entry in history])
    ax_best = ax_drift.twinx()
    ax_best.step(
        x,
        _best_so_far(best),
        where="post",
        color="tab:red",
        linewidth=2.0,
        label="best-so-far",
    )
    ax_best.set_ylabel("Best-so-far winrate (%)", color="tab:red")
    ax_best.tick_params(axis="y", labelcolor="tab:red")

    drift_handles, drift_labels = ax_drift.get_legend_handles_labels()
    best_handles, best_labels = ax_best.get_legend_handles_labels()
    ax_drift.legend(
        drift_handles + best_handles,
        drift_labels + best_labels,
        loc="upper right",
        fontsize=8,
    )

    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Saved plot to {output_path}")
