import copy
import random

from players.heuristic.fine_tuning.config import GeneticAlgorithmConfig
from players.heuristic.think.configs.scores_config import (
    ScoresConfig,
    default_scores_config,
    rebuild_config,
)

Genome = list[tuple[str, str, float]]


def generate_base_genomes() -> list[Genome]:
    base_config = default_scores_config()
    genomes = [base_config.flatten_config()]

    n_immigrants = GeneticAlgorithmConfig.base_immigrant_count()
    n_mutated = GeneticAlgorithmConfig.total_genomes - 1 - n_immigrants

    for _ in range(n_mutated):
        config = copy.deepcopy(base_config)
        config.mutate_scores(delta=GeneticAlgorithmConfig.base_delta)
        genomes.append(config.flatten_config())

    genomes.extend(generate_immigrant_genomes(n_immigrants))

    return genomes


def generate_next_generation(previous_generation: list[Genome]) -> list[Genome]:
    counts = GeneticAlgorithmConfig.population_counts()
    elites = previous_generation[: counts["elite"]]
    others = previous_generation[counts["elite"] :]
    genomes: list[Genome] = list(elites)

    if elites:
        for _ in range(counts["mutation_elite"]):
            mutated = random.choice(elites)
            config = rebuild_config(mutated)
            config.mutate_scores(delta=GeneticAlgorithmConfig.mutation_delta)
            genomes.append(config.flatten_config())

    if others:
        for _ in range(counts["mutation_other"]):
            mutated = random.choice(others)
            config = rebuild_config(mutated)
            config.mutate_scores(delta=GeneticAlgorithmConfig.mutation_delta)
            genomes.append(config.flatten_config())

    crossover_pool = elites if len(elites) >= 2 else previous_generation
    for _ in range(counts["crossover"]):
        parent_1, parent_2 = random.sample(crossover_pool, 2)
        config_1 = rebuild_config(parent_1)
        config_2 = rebuild_config(parent_2)

        child_config = crossover_configs(config_1, config_2)
        child_config.mutate_scores(
            delta=GeneticAlgorithmConfig.crossover_mutation_delta
        )
        genomes.append(child_config.flatten_config())

    genomes.extend(generate_immigrant_genomes(counts["immigrant"]))
    return genomes


def generate_immigrant_genomes(nb: int) -> list[Genome]:
    genomes: list[Genome] = []

    for _ in range(nb):
        config = ScoresConfig()
        config.mutate_scores(min_val=-100.0, max_val=100.0, uniform=True)
        genomes.append(config.flatten_config())

    return genomes


def crossover_configs(config_a: ScoresConfig, config_b: ScoresConfig) -> ScoresConfig:
    child = ScoresConfig()

    for sec_a, sec_b, sec_child in zip(
        config_a._sections(), config_b._sections(), child._sections()
    ):
        chosen_sec = sec_a if random.random() < 0.5 else sec_b
        for attribute, value in vars(chosen_sec).items():
            setattr(sec_child, attribute, copy.deepcopy(value))

    return child
