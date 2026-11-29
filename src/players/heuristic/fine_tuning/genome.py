
import copy
import random

from players.heuristic.fine_tuning.config import GeneticAlgorithmConfig
from players.heuristic.think.configs.scores_config import ScoresConfig, rebuild_config

Genome = list[tuple[str, str, float]]


def generate_base_genomes() -> list[Genome]:
    base_config = ScoresConfig()
    base_config.set_default_config()
    genomes = [base_config.flatten_config()]
    
    total = GeneticAlgorithmConfig.total_genomes - GeneticAlgorithmConfig.immigrants_part - 1

    for _ in range(total):
        config = copy.deepcopy(base_config)
        config.mutate_scores(delta=50.0)
        genomes.append(config.flatten_config())
        
    genomes.extend(generate_immigrant_genomes(GeneticAlgorithmConfig.immigrants_part))

    return genomes


def generate_next_generation(previous_generation: list[Genome]) -> list[Genome]:
    elites = previous_generation[:GeneticAlgorithmConfig.elitist_genomes]
    others = previous_generation[GeneticAlgorithmConfig.elitist_genomes:]
    genomes: list[Genome] = list(elites)

    if elites:
        for _ in range(GeneticAlgorithmConfig.mutation_from_elits):
            mutated = random.choice(elites)
            config = rebuild_config(mutated)
            config.mutate_scores(delta=GeneticAlgorithmConfig.mutation_delta)
            genomes.append(config.flatten_config())

    if others:
        for _ in range(GeneticAlgorithmConfig.mutation_from_others):
            mutated = random.choice(others)
            config = rebuild_config(mutated)
            config.mutate_scores(delta=GeneticAlgorithmConfig.mutation_delta)
            genomes.append(config.flatten_config())

    crossover_pool = elites if len(elites) >= 2 else previous_generation
    for _ in range(GeneticAlgorithmConfig.crossover_from_elits):
        parent_1, parent_2 = random.sample(crossover_pool, 2)
        config_1 = rebuild_config(parent_1)
        config_2 = rebuild_config(parent_2)

        child_config = crossover_configs(config_1, config_2)
        child_config.mutate_scores(delta=10.0)
        genomes.append(child_config.flatten_config())

    genomes.extend(generate_immigrant_genomes(GeneticAlgorithmConfig.immigrants_genomes))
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
    
    for sec_a, sec_b, sec_child in zip(config_a._sections(), config_b._sections(), child._sections()):
        chosen_sec = sec_a if random.random() < 0.5 else sec_b
        for attribute, value in vars(chosen_sec).items():
            setattr(sec_child, attribute, copy.deepcopy(value))

    return child