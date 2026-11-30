from dataclasses import dataclass


@dataclass(frozen=True)
class GeneticAlgorithmConfig:
    max_generations: int = 100
    total_genomes: int = 100
    base_delta: float = 50.0
    immigrants_part: int = 20

    mutation_delta: float = 20.0
    elitist_genomes: int = 15
    mutation_from_elits: int = 35
    mutation_from_others: int = 15
    crossover_from_elits: int = 25
    immigrants_genomes: int = 10

    n_battle: int = 500
    max_concurrent_battle: int = 10